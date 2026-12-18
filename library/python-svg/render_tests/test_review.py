import tempfile
import unittest
from pathlib import Path

from PIL import Image

from drawing import Drawing
from lantern import demo
from review import compare_crops, difference_bounds, render, render_crop


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.files = [Path(tmp.name) / f"{p}.svg" for p in ("early", "late")]
        for path, profile in zip(self.files, ("early", "late")):
            demo(profile).save(path)

    def test_wings_only(self):
        a, b = map(render, self.files)
        self.assertEqual(a.size, (640, 400))
        self.assertIsNotNone(difference_bounds(a, b))
        self.assertIsNone(difference_bounds(a, b, ignore=[(188, 87, 122, 60)]))
        bounds = (224, 103, 80, 44)
        sheet = compare_crops(self.files, bounds, scale=3)
        self.assertEqual(sheet.size, (480, 132))
        for i, path in enumerate(self.files):
            crop = render_crop(path, bounds, scale=3)
            self.assertEqual(
                crop.tobytes(), sheet.crop((i * 240, 0, i * 240 + 240, 132)).tobytes()
            )

    def test_edited_clip_in_parent_space(self):
        doc = Drawing(100, 60)
        layer = doc.layer("glass", translate=(20, 10))
        glass = layer.circle(20, 20, 7, fill="#cc9988")
        layer.clip(glass, "shade").rect(0, 0, 70, 40, fill="#ff0000")
        glass.set("r", "15")
        doc.save(self.files[0])
        frame = render(self.files[0])
        self.assertEqual(frame.getpixel((52, 30)), (255, 0, 0, 255))
        self.assertEqual(frame.getpixel((60, 30))[-1], 0)
        with self.assertRaises(ValueError):
            compare_crops(self.files, (0, 0, 10, 10))

    def test_color_and_alpha_differences(self):
        a = Image.new("RGBA", (10, 10), "red")
        b = a.copy()
        b.putpixel((0, 0), (0, 255, 0, 255))
        b.putpixel((9, 9), (255, 0, 0, 254))
        self.assertEqual(difference_bounds(a, b), (0, 0, 10, 10))
        self.assertEqual(difference_bounds(a, b, ignore=[(0, 0, 1, 1)]), (9, 9, 1, 1))
        self.assertEqual(difference_bounds(a, b, ignore=[(9, 9, 1, 1)]), (0, 0, 1, 1))

    def test_bad_bounds(self):
        for bounds in ((0, 0, 0, 1), (632, 0, 9, 3), (-1, 5, 1, 1), (0, 0, 1.2, 3)):
            with self.assertRaises(ValueError):
                render_crop(self.files[0], bounds)
        with self.assertRaises(ValueError):
            render(self.files[0], scale=0)
