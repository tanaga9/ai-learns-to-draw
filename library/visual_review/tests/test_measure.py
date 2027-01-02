import json
from math import sqrt
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from library.visual_review.measure import measure, region, section


def row(*levels):
    return Image.frombytes("L", (len(levels), 1), bytes(levels))


class MeasureTests(unittest.TestCase):
    def test_masked_region_keeps_gray_out_of_hue(self):
        frame = Image.new("RGB", (6, 1))
        frame.putdata([(0, 0, 0), (255, 0, 0), (0, 255, 0), (0, 0, 255),
                       (128, 128, 128), (255, 255, 255)])
        data = region(frame, (1, 0, 6, 1), mask=row(255, 255, 255, 255, 255, 0))
        self.assertEqual(data["pixels"], 4)
        self.assertEqual(data["achromatic"], 1)
        self.assertEqual(data["hue_bins"], [1, 0, 0, 0] * 3)
        self.assertEqual(data["luma"], dict(mean=95.75, p10=29, p50=76, p90=150))
        self.assertEqual(data["saturation"]["mean"], 191.25)

    def test_hue_boundaries_and_red_wrap(self):
        # An even span permits exact half-sector boundaries in integer RGB.
        boundaries = [(254, 0, 0), (254, 127, 0), (254, 254, 0), (127, 254, 0),
                      (0, 254, 0), (0, 254, 127), (0, 254, 254), (0, 127, 254),
                      (0, 0, 254), (127, 0, 254), (254, 0, 254), (254, 0, 127)]
        for index, rgb in enumerate(boundaries):
            with self.subTest(rgb=rgb):
                self.assertEqual(region(Image.new("RGB", (1, 1), rgb))["hue_bins"].index(1), index)
        for rgb, index in [((255, 0, 1), 11), ((255, 254, 0), 1), ((255, 255, 0), 2),
                           ((254, 255, 0), 2), ((0, 255, 255), 6), ((255, 0, 255), 10)]:
            with self.subTest(rgb=rgb):
                self.assertEqual(region(Image.new("RGB", (1, 1), rgb))["hue_bins"].index(1), index)

    def test_ramp_and_relative_width(self):
        frame = row(0, 0, 50, 100, 150, 200, 150, 100, 50, 0, 0)
        data = section(frame, (0, 0, 10, 0), threshold=50, flank=2, reference=14)
        band = data["band"]
        self.assertEqual((band["first"], band["last"], band["peak"]), (2, 8, 5))
        self.assertEqual(band["width_px"], 7)
        self.assertEqual(band["relative_width"], 0.5)
        self.assertEqual(band["before"], band["after"])
        self.assertEqual(band["after"]["contrast"], 200)
        self.assertAlmostEqual(band["after"]["transition_px"], 3.2)
        self.assertEqual(data["hue"], [None] * 11)

    def test_each_edge_uses_its_own_peak(self):
        for left, right in [(255, 255), (254, 255), (255, 254)]:
            frame = row(0, left, 100, right, 0)
            band = section(frame, (0, 0, 4, 0), focus=2, threshold=80, flank=1)["band"]
            self.assertTrue(band["multiple_peaks"])
            self.assertEqual(band["width_px"], 3)
            for side, peak, contrast in [("before", 1, left), ("after", 3, right)]:
                self.assertEqual(band[side]["peak"], peak)
                self.assertEqual(band[side]["contrast"], contrast)
                self.assertAlmostEqual(band[side]["transition_px"], 0.8)

    def test_flat_steps_and_asymmetric_edges_in_both_directions(self):
        frame = row(0, 50, 50, 100, 150, 200, 200, 0)
        for line, slow, fast in [((0, 0, 7, 0), "before", "after"),
                                 ((7, 0, 0, 0), "after", "before")]:
            band = section(frame, line, threshold=50, flank=1)["band"]
            self.assertFalse(band["multiple_peaks"])
            self.assertAlmostEqual(band[slow]["transition_px"], 4.2)
            self.assertAlmostEqual(band[fast]["transition_px"], 0.8)

    def test_diagonal_color_section(self):
        frame = Image.new("RGB", (5, 5), "yellow")
        frame.putpixel((2, 2), (250, 250, 250))
        frame.putpixel((1, 1), (40, 40, 40))
        data = section(frame, (4, 4, 0, 0), channel="min_rgb", threshold=180, flank=1)
        self.assertEqual(data["points"][3], (1, 1))
        self.assertEqual(data["signal"], [0, 0, 250, 40, 0])
        self.assertAlmostEqual(data["band"]["width_px"], sqrt(2))
        self.assertEqual(data["band"]["before"]["saturation"], 255)
        self.assertEqual(data["band"]["after"]["luma"], 40)
        self.assertEqual(data["band"]["after"]["contrast"], 210)

    def test_dark_stroke_and_single_step(self):
        frame = row(255, 255, 0, 0, 255, 255)
        data = section(frame, (0, 0, 5, 0), channel="darkness", threshold=125, flank=2)
        self.assertEqual(data["band"]["width_px"], 2)
        self.assertEqual(data["band"]["before"]["luma"], 255)
        self.assertAlmostEqual(data["band"]["after"]["transition_px"], 0.8)
        edge = section(frame, (0, 0, 3, 0), channel="darkness", threshold=125, flank=2)
        self.assertIsNone(edge["band"]["width_px"])
        self.assertAlmostEqual(edge["band"]["before"]["transition_px"], 0.8)

    def test_fixed_focus_and_missing_or_truncated_measurements(self):
        first = row(0, 200, 200, 0, 150, 0)
        second = row(0, 0, 0, 0, 255, 0)
        args = dict(line=(0, 0, 5, 0), threshold=100)
        data = measure(second, against=first, **args)
        self.assertEqual(data["baseline"]["section"]["focus"], 1)
        self.assertIsNone(data["candidate"]["section"]["band"])
        self.assertIsNone(data["delta"]["width_px"])
        band = section(first, focus=4, **args)["band"]
        self.assertEqual(band["width_px"], 1)
        self.assertIsNone(band["after"])
        band = section(first, (1, 0, 5, 0), threshold=100)["band"]
        self.assertTrue(band["clipped"])
        self.assertIsNone(band["width_px"])

    def test_invalid_selection(self):
        frame = row(0, 200, 0)
        for options in (dict(mask=row(0, 0, 0)), dict(mask=row(255, 50, 0)),
                        dict(mask=row(0, 255)), dict(box=(0, 0, 4, 1)),
                        dict(against=row(0, 255)), dict(line=(0, 0, 2, 0)), dict(focus=1)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                measure(frame, **options)
        for options in (dict(threshold=-1), dict(focus=3), dict(reference=float("inf")),
                        dict(line=(0, 0, 0, 0)), dict(line=(3, 0, 0, 0)), dict(flank=0)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                section(frame, **(dict(line=(0, 0, 2, 0), threshold=100) | options))
        with self.assertRaises(ValueError):
            region(Image.new("RGBA", frame.size))
        with self.assertRaises(ValueError):
            region(Image.new("I;16", frame.size, 4096))
        frame.info["transparency"] = 200
        with self.assertRaises(ValueError):
            region(frame)

    def test_cli_compares_region_and_line_at_once(self):
        with TemporaryDirectory() as folder:
            a, b = Path(folder) / "a.png", Path(folder) / "b.png"
            row(0, 0, 180, 0, 0).save(a)
            row(0, 120, 180, 120, 0).save(b)
            output = subprocess.check_output([
                sys.executable, "-B", "-m", "library.visual_review.measure", str(b),
                "--against", str(a), "--line", "0", "0", "4", "0", "--threshold", "120",
                "--box", "0", "0", "5", "1"])
            self.assertEqual(json.loads(output)["delta"],
                             dict(width_px=2, signal=[0, 120, 0, 120, 0],
                                  luma_mean=48, saturation_mean=0))
