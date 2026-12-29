from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from library.compositing import still
from . import extract, save


class CutoutTests(unittest.TestCase):
    def setUp(self):
        self.source = Image.new("RGB", (10, 9), "black")
        self.source.paste("white", (1, 1, 9, 8))
        self.source.paste("black", (4, 3, 6, 6))
        self.matte = Image.new("L", self.source.size, 255)
        self.matte.paste(0, (0, 0, 1, 9))

    def test_keep_soft_alpha_and_source(self):
        self.matte.putpixel((3, 4), 40)
        result = extract(self.source, self.matte)
        self.assertEqual(result.getchannel("A").tobytes(), self.matte.tobytes())
        self.assertEqual(result.convert("RGB").tobytes(), self.source.tobytes())
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "trial"
            save(folder, result, self.matte)
            self.assertEqual(still(folder / "alpha.png").tobytes(), self.matte.tobytes())
            self.assertEqual(still(folder / "check.png").size, (20, 9))

    def test_edge_colour_and_optional_gaps(self):
        self.matte.putpixel((1, 1), 128)
        self.source.putpixel((1, 1), (128, 70, 0))
        first = extract(self.source, self.matte, ground=(0, 0, 0), tolerance=2)
        self.assertEqual(first.getpixel((1, 1)), (255, 139, 0, 128))
        self.assertEqual(first.getpixel((9, 8))[3], 0)
        self.assertEqual(first.getpixel((5, 4))[3], 255)
        reopened = extract(self.source, self.matte, ground=(0, 0, 0), min_gap=6)
        self.assertEqual(reopened.getpixel((5, 4))[3], 0)
        self.assertEqual(reopened.getpixel((3, 4)), (255, 255, 255, 255))

    def test_invalid_inputs(self):
        for mask in (self.source, self.matte.resize((1, 2))):
            with self.assertRaises(ValueError):
                extract(self.source, mask)
        with self.assertRaises(ValueError):
            extract(self.source, self.matte, tolerance=8)
        with self.assertRaises(ValueError):
            extract(Image.new("RGBA", self.source.size), self.matte)
