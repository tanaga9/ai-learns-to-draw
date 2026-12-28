"""Project gallery checks with synthetic stills."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

from library.visual_review.gallery import gallery
from library.visual_review.tests.test_candidates import check_browser


class GalleryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root / "studies/example"
        self.project.mkdir(parents=True)
        for key, colour in zip("GABCDE", ["white", "blue", "red", "green", "black", "yellow"]):
            Image.new("RGB", (200, 300), colour).save(self.project / f"{key}.png")
        self.items = [dict(id=k, image=k+".png", guide="G.png", seed=i, prompt="tree, sun")
                      for i, k in enumerate("ABCDE")]
        self.items[2].update(parent="A", prompt="tree, moon </script>", negative_prompt="rain")
        self.group = dict(stage=1, items=self.items[:2])
        self.manifest = dict(language="ja", sets=[self.group])
        self.page = self.project / "comparisons/cleanup-gallery.html"

    def build(self, choices=None):
        (self.project / "cleanup-gallery.json").write_text(json.dumps(self.manifest))
        return gallery(self.root, self.project, choices=choices)

    def data(self):
        html = self.page.read_text(encoding="utf-8")
        self.assertNotIn("moon </script>", html)
        self.assertNotIn(str(self.root), html)
        return json.loads(html.split('id="data">')[1].split("</script>")[0])["sets"]

    def test_extend_preserves_checked_marks_and_rejects_stale_choices(self):
        revision = self.build()["sets"][0]["revision"]
        reply = dict(revision=revision, pair=["B", "A"], favorite=["A"], hold=["B"], skip=[])
        self.assertEqual(self.build(reply)["choices"], reply)
        first = self.data()[0]
        self.group["items"].append(self.items[2])
        self.manifest["sets"].append(dict(stage=2, items=self.items[3:]))
        self.build()
        current, other = self.data()
        self.assertEqual(current["scope"], first["scope"])
        self.assertEqual(current["saved"], first["saved"])
        self.assertEqual(current["choices"], dict(reply, revision=current["revision"]))
        self.assertEqual(current["rows"][2]["parent"], "A")
        self.assertIsNone(other["choices"])
        with self.assertRaisesRegex(ValueError, "revision"):
            self.build(reply)
        with self.assertRaisesRegex(ValueError, "IDs"):
            self.build(dict(reply, revision=current["revision"], skip=["D"]))

    def test_preserve_gallery_on_bad_update(self):
        self.build()
        before = self.page.read_bytes()
        for change in [dict(parent="D"), dict(id="A"), dict(image="../C.png"),
                       dict(guide="B.png"), dict(image="B.png")]:
            self.group["items"] = self.items[:2] + [dict(self.items[2], **change)]
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.build()
        self.group["items"] = self.items[:2]
        self.items[0]["prompt"] = "changed"
        with self.assertRaisesRegex(ValueError, "changed"):
            self.build()
        self.assertEqual(self.page.read_bytes(), before)

    def test_protect_destination(self):
        self.page.parent.mkdir()
        self.page.write_text("another file")
        with self.assertRaisesRegex(ValueError, "overwrite"):
            self.build()

    def test_failed_publication_preserves_both_files(self):
        replace = Path.replace
        state = self.page.with_name("cleanup-gallery-state.json")

        def fail_page(path, destination):
            if destination == self.page:
                raise OSError("Cannot publish HTML")
            return replace(path, destination)

        with patch.object(Path, "replace", fail_page), self.assertRaisesRegex(OSError, "publish HTML"):
            self.build()
        self.assertFalse(state.exists())
        self.assertFalse(self.page.exists())

        revision = self.build()["sets"][0]["revision"]
        self.build(dict(revision=revision, pair=["A", "B"], favorite=["B"], hold=[], skip=[]))
        before = state.read_bytes(), self.page.read_bytes()
        self.group["items"].append(self.items[2])
        with patch.object(Path, "replace", fail_page), self.assertRaisesRegex(OSError, "publish HTML"):
            self.build()
        self.assertEqual((state.read_bytes(), self.page.read_bytes()), before)
        self.group["items"].pop()
        self.assertEqual(self.build()["sets"][0]["revision"], revision)

    def test_each_explicit_save_starts_a_fresh_draft(self):
        revision = self.build()["sets"][0]["revision"]
        reply = dict(revision=revision, pair=["A", "B"], favorite=["A"], hold=[], skip=[])
        self.build(reply)
        first = self.data()[0]["saved"]
        self.build()
        self.assertEqual(self.data()[0]["saved"], first)
        self.build(reply)
        self.assertNotEqual(self.data()[0]["saved"], first)

    @unittest.skipUnless(os.environ.get("CHROME_BIN"), "Set CHROME_BIN to run the browser check")
    def test_resaving_favorite_does_not_restore_old_skip(self):
        revision = self.build()["sets"][0]["revision"]
        reply = dict(revision=revision, pair=["A", "B"], favorite=["A"], hold=[], skip=[])
        self.build(reply)
        check_browser(self, self.page, """
        tag("A","skip");
        if(JSON.parse(localStorage.getItem(storageKey)).marks[0][1]==="skip")
          document.body.dataset.test="passed";
        """)
        self.build(dict(reply, favorite=[], skip=["A"]))
        self.build(reply)
        check_browser(self, self.page, """
        $("share").click();
        const result=JSON.parse($("result").value);
        if(result.favorite.join()==="A" && !result.skip.length)document.body.dataset.test="passed";
        """)

    @unittest.skipUnless(os.environ.get("CHROME_BIN"), "Set CHROME_BIN to run the browser check")
    def test_gallery_ui(self):
        revision = self.build()["sets"][0]["revision"]
        self.build(dict(revision=revision, pair=["B", "A"], favorite=["B"], hold=[], skip=[]))
        self.group["items"].append(self.items[2])
        self.build()
        script = """
        window.addEventListener("load", () => {
          if(!document.body.classList.contains("overview"))throw Error("Overview");
          const slots=[...document.querySelectorAll(".assign")];
          if(slots[0].offsetTop!==slots[2].offsetTop)throw Error("Misaligned assignments");
          if(marks.get("B")!=="favorite" || marks.has("C"))throw Error("Carryover");
          $("query").value="MOON";
          $("query").dispatchEvent(new Event("input"));
          const shown=$("grid").querySelectorAll(".card:not([hidden])");
          if(shown.length!==1)throw Error("Filter");
          shown[0].querySelector(".thumb").click();
          document.querySelectorAll(".parent")[1].click();
          if(pair.join()!=="A,C" || views[0].clientWidth===0)throw Error("Pair");
          $("prompts").click();
          if(!$("diff").open || !$("texts").querySelector("mark").textContent.includes("sun") ||
             !$("texts").textContent.includes("rain"))throw Error("Diff");
          $("dismiss").click();
          $("share").click();
          if(JSON.parse($("result").value).pair.join()==="A,C" && !$("result").value.includes("moon"))
            document.body.dataset.test="passed";
        });
        """
        check_browser(self, self.page, script)
