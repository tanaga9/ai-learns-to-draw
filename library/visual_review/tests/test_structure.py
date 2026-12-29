"""The approved layout, each independent structure and its review stay bound."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, PngImagePlugin

from library.project_state import RecordRequest, StateError, record, status
from library.project_state.production_log import sync
from library.visual_review.structure import change_rules, compare, digest, prepare, verify
from library.visual_review.tests.test_candidates import check_browser


class StructureTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name).resolve()
        (root / "visual-brief.md").write_text("A supported figure")
        (root / "saved.blend").write_bytes(b"saved fixture")
        for file, shade in [("render", "#345678"), ("line", "#666666"), ("colour", "#445566")]:
            Image.new("RGB", (80, 60), shade).save(root / (file + ".png"))
        def asset(name, **inputs):
            return dict(path=name, revision=1, sha256=digest(root / name), operation="test",
                        frame=dict(width=80, height=60), inputs=inputs, settings={}, tool_version="1")
        goal = dict(scope="global", effect="Pose", check="Support?", reopen_if="Change",
                    revision=1, references={}, parts=[])
        manifest = dict(version=1, revision=1, production=dict(use_3d=True, render="view", open_questions=[]),
                        goals={"direction": goal, "layout-approval": dict(goal, parts=["view"]),
                               "structure": dict(goal, parts=["line"])},
                        artifacts=dict(view=asset("render.png", source=1), source=asset("saved.blend"),
                                       line=asset("line.png", view=1)),
                        references={}, attempts={}, decisions=[])
        (root / "project-state.json").write_text(json.dumps(manifest))
        for key in ("direction", "layout-approval"):
            info = status(root, key)
            record(root, RecordRequest(request_id=key, goal=key, expected_revision=info["revision"],
                                       evidence=info["parts"], decision="keep", reviewer="human",
                                       expected_approval_digest=info["approval_digest"],
                                       observation="Agreed", reason="Test fixture"))
        self.mapping = root / "mapping.json"
        self.rules = [{"kind": "fixed", "cue": "Keep grip", "detail": "</script>"},
                      {"kind": "adapt", "cue": "Fit sleeve", "stage": "colour"}]
        self.mapping.write_text(json.dumps({"details": {"</script>": [10, 12, 30, 20]},
                                            "changes": self.rules}))
        def export(cmd, check):
            dest = Path(cmd[-1])
            data = dict(view=dict(camera="main", frame=1), size=[80, 60], links=[["A", "B"]],
                        points={k: dict(xy=[x, 30], state="unchecked") for k,x in (("A",40),("B",60))})
            (dest / "projection.json").write_text(json.dumps(data))
            Image.new("RGB", (80,60), "white").save(dest / "render.png")
        with patch("library.visual_review.structure.subprocess.run", side_effect=export):
            self.packet = prepare(root, "source", "mapping.json", "packet", "blender")
        self.receipt = dict(stage="structure", observation="Arm rests on the support", decision="keep",
                            changes=self.rules[:1], checks=["pass"],
                            packet=digest(self.packet / "packet.json"), drawing=digest(root / "line.png"))
        self.review = root / "review.json"
        self.review.write_text(json.dumps(self.receipt))
        self.decide("agent", "keep")

    def decide(self, reviewer, decision, goal="structure"):
        info = status(self.root, goal)
        record(self.root, RecordRequest(request_id=f"test-{info['revision']}", goal=goal,
                                        expected_revision=info["revision"], evidence=info["parts"],
                                        decision=decision, reviewer=reviewer,
                                        observation="Support checked", reason="Test fixture"))

    def colour(self):
        return compare(self.root, "packet", "colour.png", "two.html", "colour",
                       "line.png", "review.json")

    def test_current_structure_decision_overrides_local_keep(self):
        self.decide("human", "reject")
        self.decide("agent", "keep")
        with self.assertRaisesRegex(StateError, "reject"):
            verify(self.root, "packet", "line.png", "review.json")
        with self.assertRaisesRegex(StateError, "reject"):
            self.colour()
        self.assertFalse((self.root / "two.html").exists())
        self.assertTrue(compare(self.root, "packet", "line.png", "audit.html", "audit").exists())
        self.decide("human", "keep")
        self.assertTrue(self.colour().exists())

    def test_changes_follow_the_stage_and_block_unresolved_checks(self):
        spec = json.loads(self.mapping.read_text())
        self.assertEqual(change_rules(spec, "audit"), self.rules)
        self.assertEqual(change_rules(spec, "colour"), self.rules)
        self.assertEqual(change_rules({}, "structure"), [])
        for invalid in ({"kind": "other", "cue": "test"}, dict(self.rules[0], detail="unknown")):
            with self.assertRaisesRegex(ValueError, "change rule"):
                change_rules({"changes": [invalid]}, "structure")
        for update in (dict(checks=[]), dict(checks=["issue"]), dict(changes=self.rules[1:])):
            self.review.write_text(json.dumps(dict(self.receipt, **update)))
            with self.assertRaisesRegex(ValueError, "change rule"):
                self.colour()

    def test_log_collects_comparison_and_review_only_when_enabled(self):
        report = sync(self.root, enable=True)
        self.assertNotIn("two.html", report.read_text())
        self.colour()
        self.assertIn("two.html", report.read_text())
        self.assertIn("review.json", report.read_text())

    def test_sync_recovers_comparison_after_failed_hook(self):
        report = sync(self.root, enable=True)
        (self.root / "unrelated.html").write_text("<title>Notes</title>")
        with patch("library.project_state.production_log.sync", side_effect=OSError), patch("sys.stderr"):
            compare(self.root, "packet", "line.png", "scratch/review.html", "audit")
        self.assertNotIn("scratch/review.html", report.read_text())
        sync(self.root)
        self.assertIn("scratch/review.html", report.read_text())
        self.assertIn("audit comparison", report.read_text())
        self.assertNotIn("unrelated.html", report.read_text())
        before = report.with_name("assets.csv").read_bytes()
        sync(self.root)
        self.assertEqual(report.with_name("assets.csv").read_bytes(), before)

    def test_sync_recovers_a_pre_marker_comparison(self):
        report = sync(self.root, enable=True)
        with patch("library.visual_review.structure.after_write"):
            page = compare(self.root, "packet", "line.png", "old.html", "structure")
        page.write_text(page.read_text().replace('<meta name="structure-review" content="structure">', ''))
        sync(self.root)
        self.assertIn("old.html", report.read_text())
        self.assertIn("structure comparison", report.read_text())

    def test_previous_viewport_packet_requires_new_export(self):
        index = self.packet / "packet.json"
        data = json.loads(index.read_text())
        data["version"] = 1
        index.write_text(json.dumps(data))
        self.review.write_text(json.dumps(dict(self.receipt, packet=digest(index))))
        with self.assertRaisesRegex(ValueError, "render-time geometry"):
            self.colour()

    def test_stale_evidence_and_blocked_attempt(self):
        manifest = self.root / "project-state.json"
        data = json.loads(manifest.read_text())
        data["attempts"]["pending"] = dict(goal="structure", backend="example",
                                            guide="line", guide_revision=1, state="unknown")
        data["revision"] += 1
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(StateError, "blocked"):
            self.colour()
        data["attempts"]["pending"]["state"] = "failed"
        data["artifacts"]["line"]["revision"] += 1
        data["revision"] += 1
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(StateError, "needs_review"):
            self.colour()

    def test_current_part_and_review_required(self):
        manifest = self.root / "project-state.json"
        data = json.loads(manifest.read_text())
        data["goals"]["structure_a"] = data["goals"]["structure"]
        data["revision"] += 1
        manifest.write_text(json.dumps(data))
        with self.assertRaisesRegex(StateError, "needs_review"):
            self.colour()
        self.decide("agent", "keep", "structure_a")
        (self.root / "copy.png").write_bytes((self.root / "line.png").read_bytes())
        with self.assertRaisesRegex(StateError, "registered"):
            verify(self.root, "packet", "copy.png", "review.json")
        self.assertTrue(self.colour().is_file())

    def test_colour_requires_different_visible_pixels(self):
        with Image.open(self.root / "line.png") as original:
            meta = PngImagePlugin.PngInfo()
            meta.add_text("description", "Different encoding")
            for mode in ("RGB", "RGBA", "P"):
                with self.subTest(mode=mode):
                    target = self.root / "colour.png"
                    original.convert(mode, palette=Image.Palette.ADAPTIVE).save(
                        target, compress_level=0, pnginfo=meta)
                    self.assertNotEqual(digest(target), self.receipt["drawing"])
                    with self.assertRaisesRegex(ValueError, "separate colour"):
                        self.colour()
                    self.assertFalse((self.root / "two.html").exists())

    def test_exact_image_and_contact_crop(self):
        with Image.open(self.packet / "detail-1.png") as crop:
            self.assertEqual(crop.size, (60, 40))
            self.assertEqual(crop.getpixel((0,0)), (52,86,120))
        page = compare(self.root, "packet", "line.png", "one.html", "structure")
        self.assertNotIn('"</script>"', page.read_text())
        self.assertNotIn(str(self.root), page.read_text())
        self.assertIn("data:image/png;base64,", page.read_text())
        with self.assertRaises(FileExistsError):
            compare(self.root, "packet", "line.png", "one.html", "structure")
        with self.assertRaisesRegex(ValueError, "fresh"):
            prepare(self.root, "source", "mapping.json", "packet", "blender")

    def test_colour_depends_on_exact_review(self):
        for key, value in (("decision","revise"), ("packet","old"), ("stage","audit"),
                           ("drawing","other"), ("observation"," ")):
            self.review.write_text(json.dumps(dict(self.receipt, **{key:value})))
            with self.assertRaisesRegex(ValueError, "exact structure"):
                self.colour()
        self.review.write_text(json.dumps(self.receipt))
        self.assertTrue(self.colour().is_file())
        Image.new("RGB", (80,60), "white").save(self.root/"line.png")
        with self.assertRaisesRegex(ValueError, "exact structure"):
            verify(self.root, "packet", "line.png", "review.json")

    def test_stale_changed_and_invalid_inputs(self):
        with self.assertRaisesRegex(ValueError, "owning project"):
            compare(self.root, "packet", "line.png", "../escape.html", "audit")
        self.mapping.write_text('{"details":{"hand":[70,0,15,10]}}')
        with self.assertRaisesRegex(ValueError, "outside"):
            prepare(self.root, "source", "mapping.json", "next", "blender")
        with self.assertRaisesRegex(ValueError, "saved scene"):
            prepare(self.root, "other", "mapping.json", "next", "blender")
        Image.new("RGB", (40,30)).save(self.root / "colour.png")
        with self.assertRaisesRegex(ValueError, "original pixel"):
            compare(self.root, "packet", "colour.png", "bad.html", "audit")
        (self.packet/"mapping.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "Changed guide"):
            verify(self.root, "packet", "line.png", "review.json")
        (self.root/"saved.blend").write_bytes(b"edited")
        with self.assertRaises(StateError):
            compare(self.root, "packet", "line.png", "stale.html", "structure")

    @unittest.skipUnless(os.environ.get("CHROME_BIN"), "set CHROME_BIN to exercise the viewer")
    def test_difference_is_computed_before_resizing(self):
        page = compare(self.root, "packet", "line.png", "stripes.html", "structure")
        check_browser(self, page, """
loaded.then(()=>{
  const canvas=$('right')
  canvas.style.width='400px';canvas.style.height='300px'
  for(const key of ['approved','drawing']){
    const src=document.createElement('canvas');src.width=W;src.height=H
    const ctx=src.getContext('2d')
    for(let x=0;x<W;x++){
      ctx.fillStyle=(x%2===(key==='approved'?0:1))?'black':'white'
      ctx.fillRect(x,0,1,H)
    }
    frames[key]=src
  }
  $('display').value='Difference'
  const read=s=>{
    cx=W/2;cy=H/2;scale=s/devicePixelRatio;draw()
    return canvas.getContext('2d').getImageData(canvas.width/2,canvas.height/2,1,1).data[0]
  }
  if(read(1)!==255 || read(.5)!==255) throw Error('inverse stripes cancelled')
  $('overlay').click()
  if(read(.5)!==255) throw Error('overlay')
  $('guide').add(new Option('same','same'));frames.same=frames.drawing
  $('guide').value='same'
  if(read(.5)!==0) throw Error('stale difference after reference change')
  document.body.dataset.test='passed'
})
""")

    @unittest.skipUnless(os.environ.get("CHROME_BIN"), "set CHROME_BIN to exercise the viewer")
    def test_viewer(self):
        # Use real subprocesses for the browser, after the fixture exporter.
        page = compare(self.root, "packet", "line.png", "test.html", "structure")
        check_browser(self, page, """
loaded.then(()=>{
  if(!ready) throw Error('images missing')
  if(checks.length!==1 || $('scope').hidden) throw Error('rules')
  $('decision').value='keep';$('notes').value='Test observation';$('save').click()
  if(!$('status').value.includes('Resolve')) throw Error('unchecked keep')
  checks[0].value='pass';checks[0].onchange()
  if(report().checks[0]!=='pass' || report().changes[0].cue!=='Keep grip') throw Error('receipt')
  $('rules').querySelector('button').click()
  if(cx!==25 || cy!==22) throw Error('rule detail')
  $('fit').click()
  sample(40,30)
  if(!$('sample').textContent.includes('52 86 120') || !$('sample').textContent.includes('102 102 102')) throw Error('sample')
  $('display').value='Difference';draw()
  const c=$('right'), pixel=c.getContext('2d').getImageData(c.width/2,c.height/2,1,1).data
  if(pixel[0]!==50 || pixel[1]!==16 || pixel[2]!==18) throw Error('difference')
  $('bones').click()
  $('overlay').click()
  $('alpha').value=77
  $('display').value='Edges'
  $('regions').lastChild.click()
  if(cx!==25 || cy!==22 || !$('ref').hidden || !$('guide').disabled) throw Error('view')
  $('fit').click()
  $('joint').value='A'
  const r=rect()
  const e={clientX:r.left+r.width/2 + 3*scale,clientY:r.top+r.height/2 + 4*scale}
  $('right').setPointerCapture=()=>{}
  $('right').onpointerdown(e); $('right').onpointerup(e)
  if(Math.abs(report().marks[0].distance-5)>0.01) throw Error('delta')
  $('clear').click(); $('pair').click()
  $('display').value='Grayscale';draw()
  if(report().marks.length || $('ref').hidden || $('guide').disabled) throw Error('reset')
  document.body.dataset.test='passed'
})
""")
