import json
from pathlib import Path
import shutil
import tempfile
import unittest

from library.project_state import RecordRequest, StateError, gate, record, status
from library.workflow.progress import snapshot


class ProgressTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "project"
        shutil.copytree(Path(__file__).resolve().parents[1] / "project_state/example", self.root)
        self.manifest = self.root / "project-state.json"
        data = json.loads(self.manifest.read_text())
        goal = data["goals"].pop("shoulder-contact")
        data["goals"].update(rough_a=goal, rough_b=goal, direction_extra=goal)
        self.manifest.write_text(json.dumps(data))
        self.request = json.loads((self.root / "request.json").read_text())

    def reviews(self):
        before = self.manifest.read_bytes()
        result = snapshot(self.root, {"rough", "direction"})
        self.assertEqual(before, self.manifest.read_bytes())
        self.assertNotIn("scene.svg", json.dumps(result))
        return result["records"]

    def decide(self, role, decision, rev):
        record(self.root, RecordRequest(**(self.request | dict(
            request_id=f"test-{rev}", expected_revision=rev, goal="rough_a",
            reviewer=role, decision=decision, question=None))))

    def test_only_current_reviews_of_matching_instances(self):
        self.decide("agent", "revise", 1)
        self.decide("human", "keep", 2)
        a, b = self.reviews()
        self.assertEqual(a["reviews"], {"agent": "revise", "human": "keep"})
        self.assertEqual(b["state"], "needs_review")
        (self.root / "scene.svg").write_text("modified")
        a, b = self.reviews()
        self.assertEqual(a["state"], "needs_evidence")
        self.assertEqual(a["reviews"], {})

    def test_rejection_and_automation_are_distinct(self):
        self.decide("human", "reject", 1)
        self.decide("automated", "keep", 2)
        a, b = self.reviews()
        self.assertTrue(a["rejection"])
        self.assertEqual(a["reviews"], {"human": "reject", "automated": "keep"})
        self.assertFalse(b["rejection"])

    def test_exploration_receipt_never_appears_as_production_approval(self):
        brief = self.root / "visual-brief.md"
        brief.write_text("Explore two camera angles.")
        data = json.loads(self.manifest.read_text())
        data["goals"]["direction"] = data["goals"]["rough_a"]
        data["production"] = dict(use_3d=True, exploration_only=True, open_questions=[])
        self.manifest.write_text(json.dumps(data))

        def approve(revision):
            digest = status(self.root, "direction")["approval_digest"]
            record(self.root, RecordRequest(**(self.request | dict(
                request_id=f"approval-{revision}", expected_revision=revision,
                expected_approval_digest=digest, goal="direction", reviewer="human",
                decision="keep", question=None))))

        approve(1)
        with self.assertRaisesRegex(StateError, "exploration_only"):
            gate(self.root, "direction")
        preview = snapshot(self.root, {"direction"})
        self.assertEqual(preview["approval_scope"], "exploration")
        self.assertEqual(preview["records"], [])
        self.assertEqual(preview["other_reviews"][0]["reviews"], {"human": "keep"})

        data = json.loads(self.manifest.read_text())
        data["revision"] += 1
        data["production"]["exploration_only"] = False
        brief.write_text("Produce the chosen composition.")
        self.manifest.write_text(json.dumps(data))
        pending = snapshot(self.root, {"direction"})
        self.assertEqual(pending["records"][0]["reviews"], {})
        approve(3)
        gate(self.root, "direction")
        full = snapshot(self.root, {"direction"})
        self.assertEqual(full["approval_scope"], "production")
        self.assertEqual(full["other_reviews"], [])
        self.assertEqual(full["records"][0]["reviews"], {"human": "keep"})

    def test_unregistered_direction_review_is_separate(self):
        data = json.loads(self.manifest.read_text())
        data["goals"]["direction"] = data["goals"]["rough_a"]
        self.manifest.write_text(json.dumps(data))
        preview = snapshot(self.root, {"direction"})
        self.assertEqual(preview["approval_scope"], "unregistered")
        self.assertEqual(preview["records"], [])
        self.assertEqual(preview["other_reviews"][0]["id"], "direction")
