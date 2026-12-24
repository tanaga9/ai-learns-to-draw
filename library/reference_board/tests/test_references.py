import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

from library.project_state import StateError
from library.reference_board import references


EXAMPLE = Path(__file__).resolve().parents[2] / "project_state" / "example"
GOAL = "shoulder-contact"


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(EXAMPLE, self.root, dirs_exist_ok=True)
        self.path = self.root / "project-state.json"
        self.data = json.loads(self.path.read_bytes())
        self.grip = self.data["references"]["grip"]
        self.grip["feature"].append("目元")
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.data))

    def query(self, use="contact", destination="local", **options):
        return references(self.root, GOAL, use, destination, **options)

    def test_filter_and_rank_before_limit(self):
        refs = self.data["references"]
        refs["aaa"] = dict(self.grip, crop=None)
        refs["clothing"] = dict(self.grip, permitted=["clothing"])
        refs["excluded"] = dict(self.grip, excluded=["contact"])
        self.save()
        rows = self.query(feature=["目元"], angle=["ＦＲＯＮＴ"], limit=2)["results"]
        self.assertEqual([row["id"] for row in rows], ["grip", "aaa"])
        self.assertIn("linked_to_goal", rows[0]["match"])
        self.assertEqual(rows[0]["frame"], {"width": 320, "height": 180})
        self.assertEqual(self.query(feature=["目"])["results"], [])
        self.assertFalse((self.root / "scratch").exists())

    def test_public_excludes_private_sources_and_derivatives(self):
        refs = self.data["references"]
        refs["private"] = dict(self.grip, sharing="local")
        refs["derived"] = dict(self.grip, source="scene")
        refs["door"] = dict(self.grip, source="doorway", crop=None)
        self.save()
        query = self.query(destination="public", sheet=True)
        self.assertEqual([row["id"] for row in query["results"]], ["door"])
        self.assertEqual(query["sheet_sharing"], "public")
        self.assertEqual(self.query(sheet=True)["sheet_sharing"], "local")

    def test_stale_missing_and_modified_sources_are_skipped(self):
        self.data["artifacts"]["pair"]["revision"] = 2
        self.save()
        self.assertEqual(self.query(sheet=True)["results"], [])
        self.grip["source_revision"] = 2
        self.save()
        path = self.root / "pair.svg"
        path.unlink()
        self.assertEqual(self.query()["results"], [])
        path.write_text("unregistered bytes")
        self.assertEqual(self.query()["results"], [])
        self.assertFalse((self.root / "scratch").exists())

    def test_exclusion_does_not_block_other_references(self):
        self.grip["excluded"].append("contact")
        self.data["references"]["door"] = dict(self.grip, excluded=[], source="doorway")
        self.save()
        self.assertEqual([row["id"] for row in self.query()["results"]], ["door"])

    def test_feedback_is_local_metadata_and_does_not_change_use(self):
        self.grip.update(reviewer="human", feedback="The crop was selected for contact.")
        self.save()
        row = self.query()["results"][0]
        self.assertEqual(row["recorded_feedback"]["reviewer"], "human")
        self.assertNotIn("recorded_feedback", self.query(destination="public")["results"][0])
        self.assertEqual(self.query(use="anatomy")["results"], [])

    def test_cli_writes_optional_sheet_only(self):
        before = self.path.read_bytes()
        process = subprocess.run(
            [sys.executable, "-B", "-m", "library.project_state", "references",
             str(self.root), GOAL, "contact", "--destination", "local",
             "--feature", "shoulder", "--sheet"],
            capture_output=True, text=True, check=True,
        )
        result = json.loads(process.stdout)
        self.assertEqual(result["external_requests"], 0)
        self.assertEqual(result["results"][0]["id"], "grip")
        with Image.open(self.root / result["sheet"]) as sheet:
            self.assertGreater(sheet.width, 320)
            self.assertEqual(sheet.format, "PNG")
        self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_query(self):
        with self.assertRaisesRegex(StateError, "invalid_limit"):
            self.query(limit=0)
        with self.assertRaisesRegex(StateError, "invalid_destination"):
            self.query(destination="other")
        with self.assertRaisesRegex(StateError, "unknown_goal"):
            references(self.root, "unknown", "contact", "local")
