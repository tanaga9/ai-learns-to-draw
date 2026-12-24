import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

from library.project_state import StateError
from library.visual_review import inspect
from library.visual_review.demo import prepare


class InspectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        prepare(self.root)

    def test_matched_views_and_outside_change(self):
        manifest = self.root / "project-state.json"
        original = manifest.read_bytes()
        result = inspect(self.root, "candidate", 1, against=("scene", 1),
                         element="sleeve", mirror=True, grayscale=True, redline=True)
        self.assertEqual(result["panels"][0]["artifact"], "scene")
        self.assertTrue(result["outside_change_checked"])
        self.assertGreater(result["outside_change_bounds"][0], 220)
        self.assertEqual(set(result["views"]), {"whole", "detail", "context", "mirror",
                                                "grayscale", "redline"})
        with Image.open(self.root / result["views"]["detail"]) as detail:
            width, height = result["bounds"][2:]
            self.assertEqual(detail.size, (width * 4, height * 2))
            half = detail.width // 2
            self.assertNotEqual(detail.crop((0, 0, half, detail.height)).tobytes(),
                                detail.crop((half, 0, detail.width, detail.height)).tobytes())
        self.assertEqual(manifest.read_bytes(), original)

    def test_cli_explicit_bounds(self):
        result = subprocess.run(
            [sys.executable, "-m", "library.project_state", "inspect", str(self.root),
             "scene", "1", "--against", "scene", "1", "--bounds", "0", "0", "20", "20"],
            check=True, capture_output=True, text=True,
        )
        info = json.loads(result.stdout)
        self.assertEqual(info["context_bounds"], [0, 0, 44, 44])
        self.assertIsNone(info["outside_change_bounds"])
        self.assertEqual(info["external_requests"], 0)

    def test_rejects_stale_and_bad_crops_without_output(self):
        with self.assertRaisesRegex(StateError, "unknown_revision"):
            inspect(self.root, "scene", 2)
        with self.assertRaisesRegex(StateError, "inspection_failed"):
            inspect(self.root, "scene", 1, bounds=(319, 0, 2, 2))
        with self.assertRaisesRegex(StateError, "inspection_failed"):
            inspect(self.root, "scene", 1, element="missing")
        (self.root / "pair.svg").write_text("changed")
        with self.assertRaisesRegex(StateError, "unverified_artifact"):
            inspect(self.root, "scene", 1)
        self.assertFalse((self.root / "scratch").exists())

    def test_inherits_local_sharing(self):
        path = self.root / "project-state.json"
        state = json.loads(path.read_bytes())
        state["artifacts"]["pair"]["sharing"] = "local"
        path.write_text(json.dumps(state))
        result = inspect(self.root, "scene", 1)
        self.assertEqual(result["sharing"], "local")
        self.assertFalse(result["outside_change_checked"])
        self.assertEqual(set(result["views"]), {"whole"})

    def test_whole_view_uses_native_pixel_budget(self):
        frame = (3000, 2200)
        source = self.root / "large.png"
        Image.new("RGB", frame, "white").save(source)
        manifest = self.root / "project-state.json"
        state = json.loads(manifest.read_bytes())
        state["artifacts"]["large"] = dict(
            state["artifacts"]["pair"], path=source.name,
            sha256=sha256(source.read_bytes()).hexdigest(),
            frame=dict(width=frame[0], height=frame[1]),
        )
        manifest.write_text(json.dumps(state))

        result = inspect(self.root, "large", 1)
        self.assertEqual(set(result["views"]), {"whole"})
        self.assertIsNone(result["detail_scale"])
        with Image.open(self.root / result["views"]["whole"]) as image:
            self.assertEqual(image.size, frame)
        with self.assertRaisesRegex(StateError, "smaller crop scale"):
            inspect(self.root, "large", 1, bounds=(0, 0, 16, 16))

    def test_raster_difference_ignores_hidden_rgb_but_preserves_alpha(self):
        path = self.root / "project-state.json"
        state = json.loads(path.read_bytes())
        for name, pixel in (("early", (255, 0, 0, 0)), ("late", (0, 0, 255, 0))):
            image = Image.new("RGBA", (4, 4), (189, 189, 189, 255))
            image.putpixel((0, 0), pixel)
            if name == "late":
                image.putpixel((3, 3), (189, 189, 189, 128))
            target = self.root / f"{name}.png"
            image.save(target)
            state["artifacts"][name] = dict(state["artifacts"]["pair"], path=target.name,
                                            sha256=sha256(target.read_bytes()).hexdigest(),
                                            frame={"width": 4, "height": 4})
        path.write_text(json.dumps(state))
        result = inspect(self.root, "late", 1, against=("early", 1), bounds=(1, 1, 1, 1))
        self.assertEqual(result["outside_change_bounds"], (3, 3, 1, 1))
