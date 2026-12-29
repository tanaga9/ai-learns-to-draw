"""Local inventory, decisions and opt-in logging hooks."""
import csv
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from library.project_state import RecordRequest, record, status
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
