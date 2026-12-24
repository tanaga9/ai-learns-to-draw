import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError

from library.project_state import Project, RecordRequest, StateError, load, plan, record, status


EXAMPLE = Path(__file__).resolve().parents[1] / "example"
GOAL = "shoulder-contact"


class StateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "test project"
        shutil.copytree(EXAMPLE, self.root)
        self.manifest = self.root / "project-state.json"
        self.data = json.loads(self.manifest.read_text())
        self.request = json.loads((self.root / "request.json").read_text())

    def save(self):
        self.manifest.write_text(json.dumps(self.data))

    def submit(self, **changes):
        return record(self.root, RecordRequest(**(self.request | changes)))

    def cli(self, *args, data=None, fails=False):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "library.project_state", *args],
            input=data, capture_output=True, text=True, cwd=EXAMPLE.parents[2],
        )
        self.assertEqual(result.returncode, 2 if fails else 0, result.stderr)
        self.assertEqual(result.stdout if fails else result.stderr, "")
        return json.loads(result.stderr if fails else result.stdout)

    def test_fresh_process_and_retry_after_lost_response(self):
        before = self.cli("status", self.root, GOAL)
        self.assertEqual(before["state"], "needs_review")
        self.assertEqual(before["artifacts"]["scene"]["path"], "scene.svg")
        first = self.cli("record", self.root, data=json.dumps(self.request))
        after = self.cli("status", self.root, GOAL)
        self.assertEqual(after["revision"], 2)
        self.assertEqual(after["state"], "uncertain")
        self.assertEqual(after["last_decision"], first)
        self.assertEqual(first["request"]["question"], self.request["question"])
        self.submit(request_id="later", expected_revision=2, decision="keep", question=None)
        self.assertEqual(self.cli("record", self.root, data=json.dumps(self.request)), first)
        self.assertEqual(len(load(self.root).decisions), 2)

    def test_status_and_plan_do_not_write(self):
        def tree():
            return {p: p.stat().st_mtime_ns for p in self.root.rglob("*")}
        before = tree()
        self.assertEqual(status(self.root, GOAL)["issues"], {})
        result = self.cli("plan", self.root, "pair", "1")
        self.assertEqual(result["rebuild"], ["scene"])
        self.assertEqual(result["recheck"], [GOAL, "whole-scene"])
        self.assertEqual(result["unaffected"], ["doorway"])
        self.assertEqual(result["external_requests"], 0)
        self.assertEqual(tree(), before)

    def test_transitive_rebuild_and_context_only_recheck(self):
        self.data["artifacts"]["pair"]["inputs"] = {"doorway": 1}
        self.data["artifacts"]["scene"]["inputs"] = {"pair": 1}
        self.save()
        self.assertEqual(plan(self.root, "doorway", 1)["rebuild"], ["pair", "scene"])
        self.data["artifacts"]["doorway"]["revision"] = 2
        self.save()
        info = status(self.root, GOAL)
        self.assertEqual(info["issues"], {"pair": "stale", "scene": "stale"})
        self.assertEqual(info["state"], "needs_evidence")

    def test_changes_reopen_an_earlier_decision(self):
        self.submit(decision="keep", question=None)
        self.data = json.loads(self.manifest.read_text())
        self.data["revision"] += 1
        self.data["artifacts"]["scene"]["revision"] += 1
        self.save()
        after = status(self.root, GOAL)
        self.assertEqual(after["state"], "needs_review")
        self.assertEqual(after["changed"], ["scene"])
        self.assertEqual(after["last_decision"]["artifacts"]["scene"], 1)

    def test_missing_and_modified_input(self):
        door = self.root / "doorway.svg"
        door.unlink()
        info = status(self.root, GOAL)
        self.assertEqual(info["issues"], {"doorway": "missing", "scene": "stale"})
        door.write_text("different")
        self.assertEqual(status(self.root, GOAL)["issues"]["doorway"], "modified")
        with self.assertRaisesRegex(StateError, "unverified_artifact"):
            self.submit()

    def test_status_limits_reads_to_relevant_inputs(self):
        (self.root / "pair.svg").unlink()
        self.assertEqual(status(self.root, "doorway-pose")["issues"], {})

    def test_uses_and_propagation(self):
        ref = self.data["references"]["grip"]
        ref["sharing"] = "local"
        self.save()
        info = status(self.root, "whole-scene")
        self.assertEqual(info["artifacts"]["scene"]["sharing"], "local")
        self.assertEqual(info["artifacts"]["doorway"]["sharing"], "public")
        ref["excluded"].append("contact")
        self.save()
        with self.assertRaisesRegex(StateError, "use_denied"):
            status(self.root, GOAL)
        with self.assertRaisesRegex(StateError, "use_denied"):
            self.submit()

    def test_old_private_input_stays_local_until_rebuilt(self):
        assets = self.data["artifacts"]
        assets["doorway"]["sharing"] = "local"
        self.save()
        self.assertEqual(status(self.root, GOAL)["artifacts"]["scene"]["sharing"], "local")

        assets["doorway"].update(revision=2, sharing="public")
        self.save()
        info = status(self.root, GOAL)
        self.assertEqual(info["issues"], {"scene": "stale"})
        self.assertEqual(info["artifacts"]["scene"]["sharing"], "local")
        self.assertEqual(info["artifacts"]["doorway"]["sharing"], "public")
        self.assertEqual(info["artifacts"]["pair"]["sharing"], "public")

        assets["scene"]["inputs"]["doorway"] = 2
        assets["scene"]["revision"] += 1
        self.save()
        info = status(self.root, GOAL)
        self.assertEqual(info["issues"], {})
        self.assertEqual(info["artifacts"]["scene"]["sharing"], "public")

    def test_unverified_files_restrict_descendants_and_references(self):
        self.data["artifacts"]["pair"]["inputs"] = {"doorway": 1}
        self.data["artifacts"]["scene"]["inputs"] = {"pair": 1}
        self.data["artifacts"]["doorway"]["revision"] = 2
        self.save()
        info = status(self.root, GOAL)
        for name in ("pair", "scene"):
            self.assertEqual(info["artifacts"][name]["sharing"], "local")
        self.assertEqual(info["references"]["grip"]["sharing"], "local")
        (self.root / "doorway.svg").write_text("unexpected contents")
        info = status(self.root, GOAL)
        self.assertEqual(info["artifacts"]["doorway"]["sharing"], "local")

    def test_old_crop_does_not_block_unrelated_goals_after_resize(self):
        pair = self.data["artifacts"]["pair"]
        pair["revision"] = 2
        pair["frame"]["width"] = 120  # Old crop ends at x = 147.
        self.data["artifacts"]["scene"]["inputs"]["pair"] = 2
        self.data["artifacts"]["scene"]["revision"] = 2
        self.save()
        info = status(self.root, GOAL)
        self.assertEqual(info["state"], "needs_evidence")
        self.assertEqual(info["issues"], {"pair": "reference_changed"})
        self.assertIsNone(info["references"]["grip"]["crop"])
        self.assertEqual(info["references"]["grip"]["sharing"], "local")
        self.assertEqual(info["references"]["grip"]["source_revision"], 1)
        self.assertEqual(load(self.root).references["grip"].crop.width, 44)
        with self.assertRaisesRegex(StateError, "unverified_artifact"):
            self.submit()
        self.assertEqual(status(self.root, "doorway-pose")["issues"], {})
        self.submit(goal="doorway-pose", evidence=["doorway"])

        self.data = json.loads(self.manifest.read_text())
        self.data["references"]["grip"]["source_revision"] = 2
        self.save()
        with self.assertRaisesRegex(StateError, "Crop exceeds"):
            load(self.root)
        self.data["references"]["grip"]["crop"]["width"] = 17
        self.save()
        info = status(self.root, GOAL)
        self.assertEqual(info["references"]["grip"]["crop"]["width"], 17)
        self.assertEqual(info["state"], "needs_review")
        self.assertEqual(info["issues"], {})

    def test_future_reference_revision_still_fails_validation(self):
        self.data["references"]["grip"]["source_revision"] = 2
        self.save()
        with self.assertRaisesRegex(StateError, "Unknown artifact revision"):
            load(self.root)

    def test_human_rejection_survives_other_reviews(self):
        rejection = self.submit(reviewer="human", decision="reject", question=None,
                                reason="The hand misses the shoulder.")
        for revision, reviewer in enumerate(("automated", "agent"), start=2):
            latest = self.submit(request_id=reviewer, expected_revision=revision,
                                 reviewer=reviewer, decision="keep", question=None)
            info = self.cli("status", self.root, GOAL)
            self.assertEqual(info["state"], "reject")
            self.assertEqual(info["next"], "revisit-choice")
            self.assertEqual(info["last_decision"], latest)
            self.assertEqual(info["unresolved_human_rejection"], rejection)
            self.assertEqual(info["current_decisions"][reviewer], latest)
        self.assertEqual(set(info["current_decisions"]), {"human", "automated", "agent"})
        self.submit(request_id="unsure", expected_revision=4, reviewer="human")
        self.assertEqual(status(self.root, GOAL)["unresolved_human_rejection"], rejection)
        self.submit(request_id="accepted", expected_revision=5, reviewer="human",
                    decision="keep", question=None)
        info = status(self.root, GOAL)
        self.assertEqual(info["state"], "keep")
        self.assertIsNone(info["unresolved_human_rejection"])

    def test_rejection_is_specific_to_goal_and_snapshot(self):
        self.submit(reviewer="human", decision="reject", question=None)
        self.assertEqual(status(self.root, "whole-scene")["state"], "needs_review")
        self.data = json.loads(self.manifest.read_text())
        self.data["revision"] += 1
        self.data["artifacts"]["scene"]["revision"] += 1
        self.save()
        info = status(self.root, GOAL)
        self.assertEqual(info["state"], "needs_review")
        self.assertIsNone(info["unresolved_human_rejection"])
        self.assertEqual(info["current_decisions"], {})
        self.assertEqual(info["last_decision"]["request"]["decision"], "reject")

    def test_automated_pass_alone_does_not_settle_visual_review(self):
        self.submit(reviewer="automated", decision="keep", question=None)
        self.assertEqual(status(self.root, GOAL)["state"], "needs_review")

    def test_blocked_and_missing_evidence_take_priority_without_hiding_rejection(self):
        rejection = self.submit(reviewer="human", decision="reject", question=None)
        (self.root / "pair.svg").unlink()
        info = status(self.root, GOAL)
        self.assertEqual(info["state"], "needs_evidence")
        self.assertEqual(info["unresolved_human_rejection"], rejection)
        self.data = json.loads(self.manifest.read_text())
        self.data["revision"] += 1
        self.data["attempts"]["pending"] = dict(
            goal=GOAL, backend="simulated", guide="pair", guide_revision=1, state="unknown")
        self.save()
        info = status(self.root, GOAL)
        self.assertEqual(info["state"], "blocked")
        self.assertEqual(info["next"], "reconcile-attempt")
        self.assertEqual(info["unresolved_human_rejection"], rejection)

    def test_source_revision_limits_evidence(self):
        self.data["artifacts"]["pair"]["revision"] += 1
        self.save()
        self.assertEqual(status(self.root, GOAL)["issues"]["pair"], "reference_changed")

    def test_failed_validation_never_overwrites(self):
        before = self.manifest.read_bytes()
        for change in ({"expected_revision": True}, {"expected_revision": 0},
                       {"evidence": []}, {"evidence": ["scene", "scene"]},
                       {"question": " "}, {"unknown": 1}, {"decision": "approved"}):
            with self.subTest(change=change), self.assertRaises(ValidationError):
                self.submit(**change)
        with self.assertRaisesRegex(StateError, "invalid_evidence"):
            self.submit(goal="doorway-pose", evidence=["pair"])
        self.assertEqual(before, self.manifest.read_bytes())

    def test_bad_manifests(self):
        for key, args in [
            ("pair", {"inputs": {"scene": 1}}),
            ("pair", {"inputs": {"missing": 1}}),
            ("pair", {"inputs": {"doorway": 2}}),
            ("pair", {"revision": False}),
            ("pair", {"path": "../outside"}),
            ("pair", {"path": "/outside"}),
            ("pair", {"path": "C:/outside"}),
            ("pair", {"path": "scene.svg"}),
            ("scene", {"sha256": "wrong"}),
        ]:
            data = json.loads(self.manifest.read_text())
            data["artifacts"][key].update(args)
            with self.subTest(args=args), self.assertRaises(ValidationError):
                Project.model_validate(data)
        self.data["references"]["grip"]["crop"]["x"] = 277
        self.save()
        with self.assertRaisesRegex(StateError, "Crop exceeds"):
            load(self.root)

    def test_manifest_version_is_an_integer(self):
        for value in (True, 1.0, "1", 0, 2):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                Project.model_validate(self.data | {"version": value})

    def test_goal_only_revision_and_independent_notes(self):
        self.submit(decision="keep", question=None)
        self.submit(request_id="second", expected_revision=2, goal="doorway-pose",
                    evidence=["doorway"])
        self.assertEqual(status(self.root, GOAL)["state"], "keep")
        self.data = json.loads(self.manifest.read_text())
        self.data["revision"] += 1
        self.data["goals"][GOAL]["revision"] += 1
        self.save()
        self.assertEqual(status(self.root, GOAL)["state"], "needs_review")
        self.assertEqual(status(self.root, "doorway-pose")["state"], "uncertain")

    def test_symlinks(self):
        path = self.root / "pair.svg"
        outside = path.rename(self.root.parent / "outside.svg")
        path.symlink_to(outside)
        with self.assertRaisesRegex(StateError, "unsafe_path"):
            status(self.root, GOAL)
        manifest = self.manifest.rename(self.root.parent / "other.json")
        self.manifest.symlink_to(manifest)
        with self.assertRaisesRegex(StateError, "unsafe_path"):
            self.submit()

    def test_conflicts(self):
        self.submit()
        original = self.manifest.read_bytes()
        with self.assertRaisesRegex(StateError, "request_conflict"):
            self.submit(reason="Different choice")
        with self.assertRaisesRegex(StateError, "stale_revision"):
            self.submit(request_id="different")
        with self.assertRaisesRegex(StateError, "stale_revision"):
            plan(self.root, "pair", 2)
        self.assertEqual(self.manifest.read_bytes(), original)

    def test_interrupted_replace(self):
        original = self.manifest.read_bytes()
        with patch("library.project_state.state.os.replace", side_effect=OSError("interrupted")):
            with self.assertRaisesRegex(StateError, "write_failed"):
                self.submit()
        self.assertEqual(self.manifest.read_bytes(), original)
        self.assertEqual(load(self.root).revision, 1)
        self.assertFalse(list(self.root.glob(".state-*")))
        self.assertEqual(self.submit()["revision"], 2)

    def test_concurrent_writers(self):
        def submit(i):
            try:
                return self.submit(request_id=f"decision-{i}")["revision"]
            except StateError as exc:
                return exc.code
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(submit, [1, 2]))
        self.assertCountEqual(results, [2, "stale_revision"])
        self.assertEqual(len(load(self.root).decisions), 1)

    def test_unreconciled_attempt(self):
        for state in ("submitted", "unknown"):
            self.data["attempts"]["case-1"] = dict(
                goal=GOAL, backend="simulated", guide="pair", guide_revision=1, state=state)
            self.save()
            info = self.cli("status", self.root, GOAL)
            self.assertEqual(info["blocked"], ["case-1"])
            self.assertEqual(info["external_requests"], 0)
            self.assertEqual(info["next"], "reconcile-attempt")
            with self.assertRaisesRegex(StateError, "blocked_attempt"):
                self.submit()

    def test_structured_errors(self):
        for args, data, code in [
            (("record", self.root), '{"goal":"a","goal":"b"}', "invalid_json"),
            (("record", self.root), "{}", "invalid_request"),
            (("status", self.root, "other"), None, "unknown_goal"),
            (("plan", self.root, "other", "1"), None, "unknown_artifact"),
            (("plan", self.root), None, "usage"),
        ]:
            error = self.cli(*args, data=data, fails=True)
            self.assertEqual(error["error"], code)
            self.assertTrue(error["recovery"])

    def test_schema(self):
        for name in ("manifest", "status", "plan", "record", "decision"):
            schema = self.cli("schema", name)
            self.assertEqual(schema["type"], "object")
            self.assertFalse(schema["additionalProperties"])
