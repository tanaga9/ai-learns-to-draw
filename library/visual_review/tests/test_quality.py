"""Offline verdicts, reversibility and exact FinishPanel replay."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from library.project_state import RecordRequest, StateError, gate, record, status
from library.visual_review.demo import prepare
from library.visual_review.quality import Review, assess, template, trial_selection


def finding(verdict="pass"):
    return dict(verdict=verdict, evidence="The turn reads clearly at delivery size.")


def difference(effect="better", protected="pass"):
    return dict(effect=effect, evidence="The edge reads more clearly.", protected=finding(protected))


class QualityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        prepare(self.root)
        self.manifest = self.root / "project-state.json"
        self.project = json.loads(self.manifest.read_text())
        self.assets = self.project["artifacts"]
        self.data = self.ratings()

    def save(self):
        self.manifest.write_text(json.dumps(self.project))

    def ratings(self, original="scene", candidate="candidate"):
        data = template(self.root, candidate, original)
        for key in ("candidate", "original"):
            if key not in data:
                continue
            data[key].update(picture=finding(), brief=finding(), structure=finding(),
                             editability=None, style=finding(), musts={"grip": finding()})
        if original:
            data.update(whole=difference(), changes={"sleeve": difference()})
        return data

    def check(self, data=None):
        return assess(self.root, Review(**(self.data if data is None else data)))

    def test_quality_and_fidelity_do_not_cancel_and_preference_cannot_pass(self):
        candidate = self.data["candidate"]
        candidate["brief"] = finding("fail")
        report = assess(self.root, Review(candidate=candidate, user_preference="My favourite"))
        self.assertEqual(report["blockers"], {"brief": "fail"})
        self.assertFalse(report["approval"])
        self.assertEqual(report["next_step"], "revisit")
        candidate.update(brief=finding(), picture=finding("fail"), structure=finding("uncertain"))
        self.assertEqual(self.check()["regressions"], ["picture", "structure"])

    def test_must_blocks_an_otherwise_passing_candidate(self):
        self.assertEqual(self.check()["next_step"], "consider")
        for outcome in ("uncertain", "fail"):
            self.data["candidate"]["musts"]["grip"] = finding(outcome)
            self.assertEqual(self.check()["blockers"], {"must.grip": outcome})
            self.assertEqual(self.check()["next_step"], "restore")
        self.data["original"]["style"] = finding("fail")
        self.assertEqual(self.check()["next_step"], "revisit")

    def test_composite_questions_do_not_grant_approval(self):
        data = template(self.root, "candidate", "scene", composite=True)
        checks = data["candidate"]["musts"]
        self.assertEqual(set(checks), {"lead-preservation", "anatomy", "lighting", "contact",
                                      "depth", "focus", "edges", "reversibility"})
        self.assertEqual(checks, data["original"]["musts"])
        self.assertTrue(all(v["verdict"] == "uncertain" for v in checks.values()))
        for side in ("original", "candidate"):
            self.data[side]["musts"] = {key: finding() for key in checks}
        self.data["candidate"]["musts"]["anatomy"] = finding("fail")
        self.assertEqual(self.check()["blockers"], {"must.anatomy": "fail"})

    def test_failures_in_whole_or_protected_feature(self):
        for outcome, advice in [("same", "restore"), ("worse", "restore"), ("uncertain", "compare")]:
            self.data["whole"] = difference(outcome)
            self.assertEqual(self.check()["next_step"], advice)
        self.data["whole"] = difference()
        self.data["changes"]["sleeve"] = difference(protected="fail")
        self.assertEqual(self.check()["parts"]["sleeve"], "restore")
        self.data["changes"]["sleeve"] = difference(protected="uncertain")
        self.assertEqual(self.check()["next_step"], "compare")

    def test_no_missing_evidence_changed_rubric_or_missing_whole(self):
        for change in [dict(whole=None), dict(changes={}), dict(approval=True),
                       dict(candidate=dict(self.data["candidate"], musts={})),
                       dict(candidate=dict(self.data["candidate"], style=None)),
                       dict(candidate=dict(self.data["candidate"], musts={"pose": finding()})),
                       dict(candidate=dict(self.data["candidate"], picture=dict(verdict="pass", evidence="  ")))]:
            with self.assertRaises(ValueError):
                Review(**(self.data | change))

    def test_rejects_unrelated_frames_and_unpinned_source(self):
        self.assets["candidate"]["frame"]["width"] += 1
        self.save()
        with self.assertRaisesRegex(ValueError, "matching frames"):
            self.check()
        self.assets["candidate"]["frame"]["width"] -= 1
        self.assets["candidate"]["inputs"] = {}
        self.save()
        with self.assertRaisesRegex(ValueError, "Pin the original"):
            self.check()

    def test_stale_review_or_modified_dependency(self):
        self.data["original"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "digest"):
            self.check()
        self.data = self.ratings()
        self.data["candidate"]["revision"] += 1
        with self.assertRaisesRegex(StateError, "unknown_revision"):
            self.check()
        self.data = self.ratings()
        (self.root / "doorway.svg").write_text("replaced")
        with self.assertRaisesRegex(StateError, "unverified_artifact"):
            self.check()

    def test_early_redraw_needs_its_live_gate(self):
        self.assets["scene"]["operation"] = "early-txt2img"
        self.save()
        with self.assertRaisesRegex(StateError, "missing_brief"):
            self.check()

    def decide(self, goal, reviewer="human", decision="keep", early=None):
        info = status(self.root, goal)
        record(self.root, RecordRequest(
            request_id=f"r{info['revision']}", expected_revision=info["revision"],
            expected_approval_digest=info["approval_digest"], goal=goal, reviewer=reviewer,
            decision=decision, evidence=info["parts"], early=early,
            observation="The hand is visible.", reason="Checked the grip."))
        self.project = json.loads(self.manifest.read_text())
        self.assets = self.project["artifacts"]

    def early_round(self):
        (self.root / "visual-brief.md").write_text("Two friends in the doorway.")
        goals = self.project["goals"]
        goals["direction"] = goals.pop("doorway-pose")
        self.project["production"] = dict(use_3d=False, early_txt2img=True, open_questions=[])
        self.save()
        self.decide("direction")
        scope = gate(self.root, "early-txt2img")["approvals"]
        self.assets["scene"].update(operation="early-txt2img", inputs={}, settings={"approvals": scope})
        self.project["goals"]["early-txt2img"] = self.project["goals"].pop("whole-scene")
        self.project["revision"] += 1
        self.save()

    def select(self, change="Edit the sleeve", preserve="Keep the grip"):
        for reviewer in ("agent", "human"):
            self.decide("early-txt2img", reviewer, early=dict(route="redraw", change=change, preserve=preserve))

    def test_single_original_before_selection_and_derivative_after_revocation(self):
        self.early_round()
        self.data = self.ratings(None, "scene")
        self.assertEqual(self.check()["next_step"], "consider")
        self.select()
        self.data = self.ratings(None)
        self.assertEqual(self.check()["next_step"], "consider")
        self.decide("early-txt2img", decision="revise")
        with self.assertRaisesRegex(StateError, "approval_required"):
            self.check()
        with self.assertRaisesRegex(StateError, "approval_required"):
            template(self.root, "candidate")

    def test_comparison_requires_selected_original_or_its_descendant(self):
        self.early_round()
        self.select()
        self.assets["pair"]["inputs"] = {"scene": 1}
        self.assets["candidate"]["inputs"] = {"pair": 1, "doorway": 1}
        self.save()
        for source in ("scene", "pair"):
            self.data = self.ratings(source)
            self.assertEqual(self.check()["next_step"], "consider")
        self.data["original"].update(artifact="doorway", sha256=self.assets["doorway"]["sha256"])
        with self.assertRaisesRegex(ValueError, "selected 00a"):
            self.check()
        with self.assertRaisesRegex(ValueError, "selected 00a"):
            template(self.root, "candidate", "doorway")

    def test_renewed_redraw_scope_requires_fresh_evidence(self):
        self.early_round()
        self.select()
        reviews = [self.ratings(), self.ratings(None)]
        for change, preserve in [("Edit the sleeve", "Keep the grip"), ("Repair the grip", "Keep the sleeve")]:
            self.select(change, preserve)
            for data in reviews:
                with self.assertRaisesRegex(ValueError, "approval"):
                    self.check(data)
            reviews = [self.ratings(), self.ratings(None)]
            for data in reviews:
                self.assertEqual(self.check(data)["next_step"], "consider")

    def test_second_early_input_blocks_single_and_comparison_reviews(self):
        self.early_round()
        self.select()
        reviews = [self.ratings(), self.ratings(None)]
        self.assets["pair"]["operation"] = "early-txt2img"
        self.assets["candidate"]["inputs"]["pair"] = 1
        self.save()
        for data in reviews:
            with self.assertRaisesRegex(ValueError, "selected 00a"):
                self.check(data)

    def test_missing_or_altered_redraw_receipt(self):
        self.early_round()
        self.select()
        self.data = self.ratings()
        self.assertEqual(self.data["redraw"], gate(self.root, "early-redraw")["approvals"])
        self.data["redraw"]["use"]["preserve"] = "Keep the light"
        with self.assertRaisesRegex(ValueError, "approval"):
            self.check()
        del self.data["redraw"]
        with self.assertRaisesRegex(ValueError, "approval"):
            self.check()

    def test_cli_read_only_and_template_not_a_verdict(self):
        before = self.manifest.read_bytes()
        def run(*args, data=None):
            return subprocess.run([sys.executable, "-B", "-m", "library.visual_review.quality",
                                   str(self.root), *args], input=json.dumps(data), text=True, capture_output=True)
        sample = run("--template", "candidate", "--against", "scene")
        self.assertEqual(sample.returncode, 0, sample.stderr)
        self.assertNotEqual(run(data=json.loads(sample.stdout)).returncode, 0)
        result = run(data=self.data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["next_step"], "consider")
        self.assertEqual(self.manifest.read_bytes(), before)

    def test_replay_only_improved_controls(self):
        self.check_replay("sleeve", "light")

    def test_replay_svg_control_ids(self):
        self.check_replay("cuff.right", "_glow")

    def test_control_ids_remain_distinct_from_artifact_ids(self):
        for key in ("3light", "cuff right", "cuff/right", ""):
            with self.assertRaises(ValueError):
                Review(**(self.data | dict(changes={key: difference()})))
        self.data["candidate"]["artifact"] = "cuff.right"
        with self.assertRaises(ValueError):
            Review(**self.data)

    def check_replay(self, part, slider):
        svg_tools = Path(__file__).resolve().parents[2] / "python-svg"
        with patch.object(sys, "path", [str(svg_tools), *sys.path]):
            from drawing.finish import FinishPanel

        master = self.root / "master.svg"
        master.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 180">'
                          '<g id="cuff"><circle cx="15" cy="15" r="9"/></g>'
                          '<g id="glow"><rect width="18" height="20" fill="pink"/></g></svg>')
        panel = FinishPanel(master, "Compare")
        panel.part(part, "Sleeve", {"Base": None, "Edit": "cuff"}, initial="Base")
        panel.slider(slider, "Light", values=[0, 50, 100], initial=0, unit="%",
                     targets={("glow", "opacity"): lambda v: v / 100})
        base, proposal = panel.selection(), panel.selection(**{part: "Edit", slider: 50})
        for key, selection in [("scene", base), ("candidate", proposal)]:
            raw = panel.render(selection).encode()
            (self.root / self.assets[key]["path"]).write_bytes(raw)
            self.assets[key]["sha256"] = sha256(raw).hexdigest()
        self.save()
        self.data = self.ratings()
        self.data["changes"] = {part: difference("worse"), slider: difference()}
        self.data["whole"] = difference("worse")
        review = Review(**self.data)
        mixed = trial_selection(self.root, review, panel, base, proposal)
        self.assertEqual(mixed, panel.selection(**{part: "Base", slider: 50}))
        self.assertEqual(base, panel.selection())
        self.assertEqual(proposal, panel.selection(**{part: "Edit", slider: 50}))
        with self.assertRaisesRegex(ValueError, "reviewed SVG"):
            trial_selection(self.root, review, panel, base, panel.selection(**{slider: 100}))
        with self.assertRaisesRegex(ValueError, "revision"):
            trial_selection(self.root, review, panel, base, dict(proposal, revision="old"))
        self.data["changes"]["unknown"] = difference()
        with self.assertRaisesRegex(ValueError, "changed controls"):
            trial_selection(self.root, Review(**self.data), panel, base, proposal)
