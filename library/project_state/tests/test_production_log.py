"""Local inventory, decisions and opt-in logging hooks."""
import csv
from contextlib import redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from library.project_state import RecordRequest, StateError, record, status
from library.project_state.production_log import sync


class ProductionLogTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "project"
        shutil.copytree(Path(__file__).resolve().parents[1] / "example", self.root)
        self.report = self.root / "production-log" / "timeline.md"
        self.csv = self.report.with_name("assets.csv")
        self.request = RecordRequest(**json.loads((self.root / "request.json").read_text()))

    def rows(self):
        with self.csv.open(newline="") as stream:
            return list(csv.DictReader(stream))

    def git(self, *args):
        # Keep a caller's repository and index out of the temporary project.
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        return subprocess.check_output(["git", *args], cwd=self.root, env=env, text=True)

    def test_log_stays_local_in_a_standalone_git_project(self):
        self.git("init", "-q")
        sync(self.root, enable=True)
        guard = self.report.with_name(".gitignore")
        self.assertEqual(guard.read_text(), "*\n")
        guard.unlink()  # Simulate a log created before the per-folder rule.
        sync(self.root)
        self.git("add", "-A")
        tracked = self.git("ls-files").splitlines()
        self.assertIn("project-state.json", tracked)
        self.assertFalse(any(path.startswith("production-log/") for path in tracked))
        guard.write_text("# Local rules\n*\n")
        sync(self.root)
        self.assertEqual(guard.read_text(), "# Local rules\n*\n")

    def test_repository_ignores_nested_logs_even_without_a_local_rule(self):
        repo = Path(__file__).resolve().parents[3]
        shutil.copyfile(repo / ".gitignore", self.root / ".gitignore")
        self.git("init", "-q")
        paths = ["studies/example/production-log/timeline.md",
                 "artworks/example/production-log/assets.csv", "production-log/.enabled"]
        ignored = self.git("check-ignore", "--", *paths)
        self.assertEqual(ignored.splitlines(), paths)

    def test_repair_incomplete_ignore_rules_once(self):
        self.git("init", "-q")
        sync(self.root, enable=True)
        guard = self.report.with_name(".gitignore")
        for rules in (b"", b"# local\r\n*.bak", b"*\n!timeline.md\n!assets.csv\n"):
            with self.subTest(rules=rules):
                guard.write_bytes(rules)
                sync(self.root)
                repaired = guard.read_bytes()
                self.assertTrue(repaired.startswith(rules))
                self.git("add", "-A")
                self.assertEqual(self.git("ls-files", "--", "production-log"), "")
                sync(self.root)
                self.assertEqual(guard.read_bytes(), repaired)

    def test_reject_redirected_ignore_file(self):
        sync(self.root, enable=True)
        guard = self.report.with_name(".gitignore")
        external = self.root.parent / "other"
        external.write_text("preserve")
        guard.unlink()
        guard.symlink_to(external)
        with self.assertRaisesRegex(ValueError, "gitignore"):
            sync(self.root)
        self.assertEqual(external.read_text(), "preserve")
        self.assertTrue(guard.is_symlink())

    def test_tracked_log_pauses_refresh_but_preserves_decision_and_index(self):
        self.git("init", "-q")
        (self.root / ".gitignore").write_text("production-log/\n")
        sync(self.root, enable=True)
        self.git("add", "-f", "production-log/timeline.md")
        before = self.report.read_bytes(), self.csv.read_bytes(), self.git("ls-files", "-s")
        (self.root / "new.svg").write_text("<svg/>")
        warning = StringIO()
        with redirect_stderr(warning):
            receipt = record(self.root, self.request)
        self.assertIn("tracked", warning.getvalue())
        self.assertEqual(receipt["revision"], 2)
        with self.assertRaisesRegex(ValueError, "tracked"):
            sync(self.root)
        self.assertEqual(before, (self.report.read_bytes(), self.csv.read_bytes(),
                                  self.git("ls-files", "-s")))

    def test_failed_git_check_keeps_logging_off(self):
        self.git("init", "-q")
        with patch("library.project_state.production_log.subprocess.check_output",
                   side_effect=FileNotFoundError):
            with self.assertRaisesRegex(ValueError, "verify Git"):
                sync(self.root, enable=True)
        self.assertFalse(self.report.with_name(".enabled").exists())
        self.assertFalse(self.csv.exists())
        self.assertFalse(self.report.exists())
        sync(self.root, enable=True)
        self.assertTrue(self.report.exists())

    def test_invalid_include_does_not_enable_logging(self):
        with self.assertRaisesRegex(ValueError, "regular project files"):
            sync(self.root, enable=True, files=[("missing.json", "supplement")])
        self.assertFalse(self.report.parent.exists())
        record(self.root, self.request)
        self.assertFalse(self.report.exists())
        sync(self.root, enable=True)
        self.assertIn(self.request.reason, self.report.read_text())

    def test_wrong_project_does_not_modify_existing_ignore_rules(self):
        self.report.parent.mkdir()
        guard = self.report.with_name(".gitignore")
        guard.write_text("*.bak\n")
        (self.root / "project-state.json").unlink()
        with self.assertRaises(StateError):
            sync(self.root, enable=True)
        self.assertEqual(guard.read_text(), "*.bak\n")
        self.assertFalse(self.report.with_name(".enabled").exists())

    def test_failed_initial_write_stays_disabled_and_can_retry(self):
        real_replace = os.replace

        def fail_report(source, target):
            if target == self.report:
                raise OSError("write failed")
            return real_replace(source, target)

        with patch("os.replace", side_effect=fail_report):
            with self.assertRaises(OSError):
                sync(self.root, enable=True)
        self.assertTrue(self.csv.is_file())
        self.assertFalse(self.report.with_name(".enabled").exists())
        record(self.root, self.request)
        self.assertFalse(self.report.exists())
        sync(self.root, enable=True)
        self.assertTrue(self.report.with_name(".enabled").is_file())

    def test_opt_in_backfill_and_idempotent_replay(self):
        decision = record(self.root, self.request)
        self.assertFalse(self.report.exists())
        sync(self.root, enable=True)
        before = self.csv.read_bytes(), self.report.read_bytes()
        self.assertIn("uncertain", self.report.read_text())
        self.assertEqual(record(self.root, self.request), decision)
        self.assertEqual(before, (self.csv.read_bytes(), self.report.read_bytes()))
        self.assertNotIn(str(self.root), self.report.read_text())
        self.assertTrue(all(row["publication"] == "local only" for row in self.rows()))

    def test_records_refresh_both_files_and_preserve_old_hashes(self):
        sync(self.root, enable=True)
        source = self.root / "doorway.svg"
        (self.root / "new.svg").write_text("<svg/>")
        record(self.root, self.request)
        self.assertIn("new.svg", self.report.read_text())
        source.write_text("<svg/>")
        sync(self.root)
        history = [row for row in self.rows() if row["path"] == source.name]
        self.assertEqual([r["status"] for r in history], ["registered", "changed"])
        self.assertNotEqual(history[0]["sha256"], history[1]["sha256"])
        self.assertFalse(history[1]["operation"])
        self.assertIn(self.request.reason, self.report.read_text())
        self.assertEqual(status(self.root, self.request.goal)["revision"], 2)

    def test_no_external_files_or_symlinks(self):
        external = self.root.parent / "other.svg"
        external.write_text("outside")
        (self.root / "link.svg").symlink_to(external)
        scratch = self.root / "scratch"
        scratch.mkdir()
        (scratch / "guide.svg").write_text("<svg/>")
        sync(self.root, enable=True)
        self.assertFalse(any(r["path"] in ("link.svg", "scratch/guide.svg") for r in self.rows()))
        with self.assertRaises(ValueError):
            sync(self.root, files=[(external, "external")])
        sync(self.root, files=[("scratch/guide.svg", "guide")])
        self.assertIn("scratch/guide.svg", self.report.read_text())

    def test_failed_refresh_does_not_undo_a_decision(self):
        sync(self.root, enable=True)
        with patch("library.project_state.production_log.sync", side_effect=OSError), \
                patch("sys.stderr") as stderr:
            receipt = record(self.root, self.request)
            stderr.write.assert_called()
        self.assertEqual(record(self.root, self.request), receipt)
        self.assertIn("uncertain", self.report.read_text())

    def test_inaccessible_marker_preserves_success_and_replay(self):
        sync(self.root, enable=True)
        marker = self.report.with_name(".enabled")
        real_stat = Path.stat

        def denied(path, *args, **kwargs):
            if path == marker:
                raise PermissionError("test")
            return real_stat(path, *args, **kwargs)

        with patch.object(Path, "stat", denied), patch("sys.stderr") as stderr:
            receipt = record(self.root, self.request)
            stderr.write.assert_called()
        self.assertEqual(receipt, record(self.root, self.request))
        self.assertEqual(receipt["revision"], 2)
        self.assertIn("uncertain", self.report.read_text())

    def test_history_retained_without_obsolete_or_redirected_links(self):
        scratch = self.root / "scratch"
        scratch.mkdir()
        extra = scratch / "prior.json"
        extra.write_text("{}")
        sync(self.root, enable=True, files=[(extra, "supplement")])
        record(self.root, self.request)
        old = self.root / "pair.svg"
        moved = self.root / "renamed.svg"
        old.rename(moved)
        old.symlink_to(self.root.parent / "outside.svg")
        (self.root / "scene.svg").unlink()
        sync(self.root)
        report = self.report.read_text()
        self.assertNotIn("](../pair.svg)", report)
        self.assertNotIn("](../scene.svg)", report)
        self.assertIn("](../renamed.svg)", report)
        self.assertIn("](../scratch/prior.json)", report)
        self.assertTrue({"pair.svg", "scene.svg"} <= {r["path"] for r in self.rows()})

    def test_csv_path_escaping_is_reversible_and_idempotent(self):
        for name in ("-test.svg", "'-test.svg", "=x.svg", "@y.svg", "+z.svg"):
            (self.root / name).write_text(name)
        sync(self.root, enable=True)
        paths = [r["path"] for r in self.rows()]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertTrue(all(not path.startswith(("-", "+", "=", "@")) for path in paths))
        self.assertIn("](../-test.svg)", self.report.read_text())
        self.assertIn("](../%27-test.svg)", self.report.read_text())
        before = self.csv.read_bytes(), self.report.read_bytes()
        sync(self.root)
        self.assertEqual((self.csv.read_bytes(), self.report.read_bytes()), before)
