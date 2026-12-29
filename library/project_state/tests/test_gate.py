"""Approval is specific to the brief, chosen concept and selected camera render."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from library.mannequin import approval
from library.project_state import RecordRequest, StateError, gate, record, status


class GateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name).resolve()
        self.root = self.repo / "private/artworks/sample"
        shutil.copytree(Path(__file__).resolve().parents[1] / "example", self.root)
        self.manifest = self.root / "project-state.json"
        self.brief = self.root / "visual-brief.md"
        self.brief.write_text("Two friends, front view, morning light.")
        self.data = json.loads(self.manifest.read_text())
        self.data["production"] = dict(use_3d=True, open_questions=[])
        self.data["goals"] = {"direction": self.data["goals"]["doorway-pose"],
                              "layout-approval": self.data["goals"]["whole-scene"]}
        self.save()

    def save(self):
        self.manifest.write_text(json.dumps(self.data))

    def decide(self, goal="direction", **changes):
        rev = self.data["revision"]
        values = dict(request_id=f"r{rev}", expected_revision=rev, goal=goal, reviewer="human",
                      decision="keep", evidence=self.data["goals"][goal]["parts"],
                      observation="Accepted this version.", reason="Agreed scope.")
        if "production" in self.data:
            values["expected_approval_digest"] = status(self.root, goal)["approval_digest"]
        record(self.root, RecordRequest(**(values | changes)))
        self.data = json.loads(self.manifest.read_text())

    def early_round(self):
        self.data["production"].update(use_3d=False, early_txt2img=True)
        self.save()
        self.decide()
        scope = gate(self.root, "early-txt2img")["approvals"]
        for name in ("a", "b"):
            path = self.root / f"{name}.png"
            path.write_bytes(name.encode())
            self.data["artifacts"][name] = dict(
                revision=1, path=path.name, inputs={}, operation="early-txt2img",
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(), settings={"approvals": scope},
                tool_version="test", frame={"width": 640, "height": 480})
        self.data["goals"]["early-txt2img"] = dict(
            revision=1, scope="global", effect="A complete image", parts=["a", "b"],
            check="Can the selected image serve this use?", reopen_if="New round")
        self.data["revision"] += 1
        self.save()

    def choose(self, role="human", candidate="a", **options):
        self.decide("early-txt2img", reviewer=role, evidence=[candidate],
                    **({"early": {"route": "deliver"}} | options))

    def test_early_requires_distinct_permission_and_no_required_layout(self):
        self.data["production"]["use_3d"] = False
        self.save()
        self.decide()
        gate(self.root, "comparison")
        with self.assertRaisesRegex(StateError, "wrong_route"):
            gate(self.root, "early-txt2img")
        self.data["production"]["early_txt2img"] = True
        self.save()
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-txt2img")
        self.data["production"]["use_3d"] = True
        self.save()
        self.decide()
        with self.assertRaisesRegex(StateError, "wrong_route"):
            gate(self.root, "early-txt2img")
        gate(self.root, "layout")

    def test_early_original_requires_review_then_exact_human_decision(self):
        self.early_round()
        with self.assertRaisesRegex(StateError, "review_required"):
            self.choose()
        self.choose("agent")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-delivery")
        with self.assertRaisesRegex(StateError, "review_required"):
            self.choose(candidate="b")
        for changes in (dict(early=None), dict(question="Open?"), dict(early={"route": "redraw"})):
            with self.assertRaises(ValueError):
                self.choose(**changes)
        self.choose()
        result = gate(self.root, "early-delivery")["approvals"]
        self.assertEqual(result["candidate"], "a")
        self.assertEqual(result["sha256"], self.data["artifacts"]["a"]["sha256"])
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-redraw")
        self.choose("agent")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-delivery")
        self.choose()
        (self.root / "a.png").write_bytes(b"replacement")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-delivery")

    def test_early_redraw_is_scoped_and_never_final_approval(self):
        self.early_round()
        redraw = dict(route="redraw", change="Repair the grip", preserve="Keep the gaze")
        self.choose("agent", early=redraw)
        with self.assertRaisesRegex(StateError, "review_required"):
            self.choose(early=dict(redraw, change="Change the pose"))
        self.choose(early=redraw)
        self.assertEqual(gate(self.root, "early-redraw")["approvals"]["use"], redraw)
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-delivery")
        self.decide("early-txt2img", decision="revise")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-redraw")
        gate(self.root, "direction")

    def test_early_history_distinguishes_source_from_delivery(self):
        from library.project_state import load
        from library.project_state.production_log import timeline
        from library.workflow.progress import snapshot

        self.early_round()
        for use in [dict(route="redraw", change="Hand", preserve="Gaze"), dict(route="deliver")]:
            self.choose("agent", early=use)
            self.choose(early=use)
            progress = snapshot(self.root, {"early-txt2img"})
            row, = progress["records"]
            self.assertEqual(row["reviews"]["human"], "keep for " + use["route"] + " (a)")
        history = timeline(load(self.root), [], set())
        for note in ("**00a**　redraw", "**Change**　Hand", "**Preserve**　Gaze", "**00a**　deliver"):
            self.assertIn(note, history)
        self.assertEqual(gate(self.root, "early-delivery")["approvals"]["candidate"], "a")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-redraw")

    def test_early_comparison_and_superseded_original_cannot_be_selected(self):
        self.early_round()
        self.data["artifacts"]["b"]["operation"] = "text-only-study"
        self.save()
        with self.assertRaisesRegex(StateError, "invalid_candidate"):
            self.choose("agent", "b")
        self.choose("agent")
        self.choose()
        self.decide()
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-delivery")
        with self.assertRaisesRegex(StateError, "invalid_candidate"):
            self.choose("agent")

    def test_early_stale_digest_and_unresolved_submissions(self):
        self.early_round()
        self.choose("agent")
        shown = status(self.root, "early-txt2img")["approval_digest"]
        self.data["artifacts"]["a"]["frame"]["width"] += 1
        self.save()
        with self.assertRaisesRegex(StateError, "stale_approval"):
            self.choose(expected_approval_digest=shown)
        self.data["attempts"] = {"pending": dict(goal="early-txt2img", backend="demo", state="unknown")}
        for state in ("submitted", "unknown"):
            self.data["attempts"]["pending"]["state"] = state
            self.save()
            for stage in ("early-txt2img", "early-redraw", "early-delivery"):
                with self.assertRaisesRegex(StateError, "blocked_attempt"):
                    gate(self.root, stage)

    def test_first_text_attempt_has_no_guide_or_result(self):
        self.data["production"].update(use_3d=False, early_txt2img=True)
        self.data.update(artifacts={}, references={}, goals={"direction": dict(
            self.data["goals"]["direction"], parts=[], scope="global")})
        self.save()
        self.decide()
        key = "early-txt2img"
        self.data["goals"][key] = dict(self.data["goals"]["direction"])
        attempt = dict(goal=key, backend="demo", state="unknown")
        self.data["attempts"] = {"first": attempt}
        self.save()
        self.assertEqual(status(self.root, key)["blocked"], ["first"])
        with self.assertRaisesRegex(StateError, "blocked_attempt"):
            gate(self.root, key)
        attempt["state"] = "failed"
        self.save()
        gate(self.root, key)
        for changes in (dict(goal="direction"), dict(guide="fake", guide_revision=1)):
            self.data["attempts"]["first"] = dict(attempt, **changes)
            self.save()
            with self.assertRaisesRegex(StateError, "invalid_manifest"):
                gate(self.root, key)

    def test_early_choice_closes_generation_until_renewed_direction(self):
        self.early_round()
        key = "early-txt2img"
        before = gate(self.root, key)
        self.choose("agent")
        self.choose()
        gate(self.root, "early-delivery")
        with self.assertRaisesRegex(StateError, "generation_closed"):
            gate(self.root, key)
        self.decide(key, decision="revise")
        self.data["goals"][key]["revision"] += 1
        self.save()
        with self.assertRaisesRegex(StateError, "generation_closed"):
            gate(self.root, key)
        gate(self.root, "rough")
        self.decide(reason="User explicitly requested another round.")
        self.assertNotEqual(gate(self.root, key), before)
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "early-delivery")

    def test_early_progress_rechecks_direction_and_review_order(self):
        from library.workflow.progress import snapshot

        self.early_round()
        key = "early-txt2img"
        self.choose("agent")
        self.choose()
        self.choose("agent")
        row, = snapshot(self.root, {key})["records"]
        self.assertNotIn("human", row["reviews"])
        self.assertEqual(row["state"], "needs_review")
        self.choose()
        self.data["goals"]["direction"]["revision"] += 1
        self.save()
        row, = snapshot(self.root, {key})["records"]
        self.assertEqual(row["reviews"], {})
        self.assertNotEqual(row["state"], "keep")
        self.assertEqual(status(self.root, key)["last_decision"]["request"]["reviewer"], "human")
        self.data["goals"]["direction"]["revision"] -= 1
        self.save()
        (self.root / "doorway.svg").write_text("changed")
        self.assertEqual(snapshot(self.root, {key})["records"][0]["reviews"], {})

    def test_unresolved_early_receipt_blocks_review_and_handoff(self):
        self.early_round()
        key = "early-txt2img"
        self.choose("agent")
        folder = self.root / ".early-txt2img"
        folder.mkdir()
        (folder / "pending").write_text("trial")
        self.assertEqual(status(self.root, key)["state"], "blocked")
        with self.assertRaisesRegex(StateError, "blocked_attempt"):
            self.choose()
        for stage in (key, "early-redraw", "early-delivery"):
            with self.assertRaisesRegex(StateError, "blocked_attempt"):
                gate(self.root, stage)

    def test_cli_requires_opt_in_and_human_approval(self):
        del self.data["production"]
        self.save()
        with self.assertRaisesRegex(StateError, "missing_brief"):
            gate(self.root, "layout")
        self.decide()
        self.data["production"] = dict(use_3d=True, open_questions=[])
        self.save()
        self.decide(reviewer="agent")
        self.decide(reviewer="automated")
        self.assertEqual(status(self.root, "direction")["state"], "keep")
        args = [sys.executable, "-B", "-m", "library.project_state", "gate", self.root, "layout"]
        result = subprocess.run(args, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stderr)["error"], "approval_required")
        self.decide()
        self.assertEqual(json.loads(subprocess.check_output(args)), gate(self.root, "layout"))

    def test_written_direction_without_images(self):
        self.data["production"]["use_3d"] = False
        self.data["goals"].pop("layout-approval")
        self.data["goals"]["direction"]["parts"] = []
        self.data.update(artifacts={}, references={})
        self.save()
        self.decide()
        for stage in ("rough", "cleanup", "comparison"):
            self.assertEqual(gate(self.root, stage)["approvals"]["direction"], 2)
        for stage in ("layout", "preview"):
            with self.assertRaisesRegex(StateError, "wrong_route"):
                gate(self.root, stage)
        self.brief.unlink()
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "rough")

    def test_open_or_changed_brief(self):
        self.data["production"]["open_questions"] = ["Which lighting?"]
        self.save()
        shown = status(self.root, "direction")["approval_digest"]
        with self.assertRaisesRegex(StateError, "open_questions"):
            self.decide()
        self.data["production"]["open_questions"] = []
        self.data["revision"] += 1
        self.save()
        self.decide(expected_approval_digest=shown)
        gate(self.root, "direction")
        self.brief.write_text("Two friends, front view, evening light.")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "layout")
        self.decide()
        self.data["goals"]["direction"]["effect"] = "Different camera"
        self.save()
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "layout")

    def test_reviewed_brief_cannot_change_before_recording(self):
        shown = status(self.root, "direction")["approval_digest"]
        self.brief.write_text("Different scene, same manifest revision.")
        with self.assertRaisesRegex(StateError, "stale_approval"):
            self.decide(expected_approval_digest=shown)
        with self.assertRaisesRegex(StateError, "stale_approval"):
            self.decide(expected_approval_digest=None)
        self.assertEqual(status(self.root, "direction")["revision"], 1)

    def test_restoring_old_brief_does_not_override_later_human_decision(self):
        original = self.brief.read_text()
        self.decide()
        self.brief.write_text("A different scene.")
        self.decide(decision="revise")
        self.brief.write_text(original)
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "layout")
        self.decide()
        gate(self.root, "layout")

    def test_limited_exploration_cannot_authorize_production(self):
        self.data["production"]["exploration_only"] = True
        self.save()
        self.decide()
        gate(self.root, "layout")
        for stage in ("concepts", "direction", "rough", "preview", "cleanup", "comparison"):
            with self.assertRaisesRegex(StateError, "exploration_only"):
                gate(self.root, stage)
        with self.assertRaisesRegex(StateError, "wrong_route"):
            self.decide("layout-approval")
        self.data["production"]["exploration_only"] = False
        self.save()
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "direction")

    def test_concept_studies_then_selected_design(self):
        self.data["production"].update(use_3d=False, exploration_only=True)
        self.save()
        self.decide(reviewer="agent")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "concepts")
        self.decide()
        args = [sys.executable, "-B", "-m", "library.project_state", "gate", self.root, "concepts"]
        self.assertEqual(json.loads(subprocess.check_output(args)), gate(self.root, "concepts"))
        for stage in ("direction", "layout", "rough", "preview", "cleanup", "comparison"):
            with self.assertRaisesRegex(StateError, "exploration_only"):
                gate(self.root, stage)

        self.data["production"].update(exploration_only=False, concept="doorway")
        self.data["goals"]["direction"]["parts"].append("pair")
        self.data["goals"]["direction"]["revision"] += 1
        self.data["revision"] += 1
        self.save()
        with self.assertRaisesRegex(StateError, "wrong_route"):
            gate(self.root, "concepts")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "rough")
        with self.assertRaisesRegex(StateError, "concept_required"):
            self.decide(evidence=["pair"])
        self.decide(evidence=["doorway"])
        self.assertEqual(gate(self.root, "cleanup")["approvals"]["concept"], "doorway")
        shown = status(self.root, "direction")["approval_digest"]
        self.data["production"]["concept"] = "pair"
        self.save()
        with self.assertRaisesRegex(StateError, "stale_approval"):
            self.decide(expected_approval_digest=shown)
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "rough")
        self.decide(evidence=["pair"])
        (self.root / "pair.svg").write_text("changed")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "cleanup")

    def test_concept_requires_production_direction_evidence(self):
        self.data["production"].update(concept="pair")
        self.save()
        with self.assertRaisesRegex(StateError, "invalid_manifest"):
            gate(self.root, "direction")
        self.data["production"].update(concept="doorway", exploration_only=True)
        self.save()
        with self.assertRaisesRegex(StateError, "invalid_manifest"):
            gate(self.root, "layout")
        self.data["production"].update(exploration_only=False, render="scene")
        self.save()
        self.decide()
        gate(self.root, "layout")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "rough")
        self.decide("layout-approval")
        gate(self.root, "rough")

    def test_resume_checks_saved_concept_citation(self):
        self.data["production"].update(use_3d=False, concept="doorway")
        self.data["goals"]["direction"]["parts"].append("pair")
        self.save()
        self.decide()
        gate(self.root, "rough")
        self.data["decisions"][-1]["request"]["evidence"] = ["pair"]
        self.save()
        with self.assertRaisesRegex(StateError, "concept_required"):
            gate(self.root, "rough")

    def test_existing_brief_digest_without_concept(self):
        self.data.update(production=dict(use_3d=False, open_questions=[]), references={}, artifacts={},
                         goals={"direction": dict(revision=1, scope="global", parts=[],
                                                  effect="A", check="B", reopen_if="C")})
        self.brief.write_text("A")
        self.save()
        # Frozen digest from the pre-concept v1 manifest.
        self.decide(expected_approval_digest="9c62a1f5ed7f06d037ad3bdde623e2170df348f66d66f1787f2d9cad6ebc16e7")
        gate(self.root, "direction")

    def test_render_and_direction_are_separate(self):
        with self.assertRaisesRegex(StateError, "approval_required"):
            self.decide("layout-approval")
        self.decide()
        self.assertIn("direction", gate(self.root, "layout")["approvals"])
        self.assertIn("direction", gate(self.root, "comparison")["approvals"])
        for stage in ("rough", "preview", "cleanup"):
            with self.assertRaisesRegex(StateError, "approval_required"):
                gate(self.root, stage)
        self.data["production"]["render"] = "scene"
        self.save()
        with self.assertRaisesRegex(StateError, "render_required"):
            self.decide("layout-approval", evidence=["pair"])
        self.decide("layout-approval")
        for stage in ("rough", "preview", "cleanup"):
            self.assertEqual(gate(self.root, stage)["approvals"]["layout"], 3)
        self.decide(decision="revise")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "layout")
        self.decide()
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "rough")

    def test_changed_image_or_unknown_submission_blocks(self):
        self.decide()
        self.data["production"]["render"] = "scene"
        self.save()
        self.decide("layout-approval")
        self.data["attempts"]["pending"] = dict(goal="layout-approval", backend="test",
                                                guide="scene", guide_revision=1, state="unknown")
        self.save()
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "cleanup")
        self.data["attempts"].clear()
        self.save()
        (self.root / "scene.svg").write_text("changed")
        with self.assertRaisesRegex(StateError, "approval_required"):
            gate(self.root, "rough")
        gate(self.root, "layout")

    def test_scene_builder_checks_project_before_build(self):
        with patch.object(approval, "REPO", self.repo), patch.object(subprocess, "run") as run:
            approval.require_layout_approval(self.repo / "scratch/demo")
            run.assert_not_called()
            run.side_effect = subprocess.CalledProcessError(2, "gate")
            for output in (self.root, self.root / "scratch/draft", self.repo / "artworks/new/view"):
                with self.assertRaises(subprocess.CalledProcessError):
                    approval.require_layout_approval(output)
                self.assertEqual(run.call_args.args[0][-3:],
                                 ["gate", str(self.root if output.is_relative_to(self.root)
                                              else self.repo / "artworks/new"), "layout"])
                self.assertTrue(run.call_args.kwargs["check"])
