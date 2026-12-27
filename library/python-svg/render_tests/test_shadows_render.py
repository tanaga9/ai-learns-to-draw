"""Check the receiver clip and the editable demo at matched scale."""
from pathlib import Path
import tempfile
import unittest

from PIL import ImageChops

from drawing import Drawing
from drawing.shadows import Shadows
from review import render
from shadow_demo import controls, demo


class RenderShadows(unittest.TestCase):
    def test_soft_contact_stays_inside_receiver(self):
        doc = Drawing(100, 80)
        floor = doc.rect(0, 40, 100, 40, fill="#ffffff")
        shadows = Shadows(doc, floor, "test", ink="#000000")
        shadows.soft("contact", 50, 44, 30, 16)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "clip.svg"
            self.assertEqual(doc.save(path), [])
            result = render(path)
            self.assertEqual(result.getpixel((50, 38))[3], 0)
            self.assertLess(result.getpixel((50, 44))[0], result.getpixel((70, 44))[0])
            self.assertEqual(result.getpixel((90, 44))[0], 255)

    def test_sliders_change_only_the_last_panel(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.svg"
            self.assertEqual(demo().save(path), [])
            panel = controls(path)
            original = render(path).convert("RGB")
            for key in ("form", "cast", "contact", "ao"):
                for value in (0, 100):
                    path.write_text(panel.render(panel.selection(**{key: value})))
                    delta = ImageChops.difference(original, render(path).convert("RGB"))
                    box = delta.getbbox()
                    self.assertIsNotNone(box, (key, value))
                    self.assertGreaterEqual(box[0], 640)
