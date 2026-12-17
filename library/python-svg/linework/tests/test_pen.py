import unittest

import numpy as np
from linework.pen import fit_and_ink, ink
from svgpathtools import CubicBezier, parse_path


class PenTests(unittest.TestCase):
    def test_open_strands(self):
        g, r = fit_and_ink("M0 40 C60 -70 120 150 200 40")
        self.assertEqual(r["output"], "cubic")
        self.assertEqual(g.get("fill"), "none")
        self.assertGreater(len(g), 1)
        for item in g:
            p = parse_path(item.get("d"))
            self.assertTrue(all(isinstance(s, CubicBezier) for s in p))
            self.assertEqual((p.start, p.end), (40j, 200 + 40j))
            self.assertTrue(p.iscontinuous())
            for i in range(1, len(p)):
                self.assertLess(
                    abs(p[i - 1].unit_tangent(1) - p[i].unit_tangent(0)), 1e-6
                )

    def test_no_reset(self):
        d = "M0 0 C1 0 16 0 25 0 C40 0 66 0 100 0"
        g = ink(d, nib=2, width=12, pressure=[(0, 0), (0.25, 1), (1, 0)])
        self.assertEqual(g.find("path[@data-offset='0.0']").get("d"), d)
        top = parse_path(g[-1].get("d"))
        self.assertTrue(any(abs(seg.end - (25 + 5j)) < 1e-8 for seg in top))

    def test_dry_edges(self):
        d = "M0 0 Q50 20 100 0"
        a, _ = fit_and_ink(d, width=12)
        b, _ = fit_and_ink(d, width=12, dry=True)
        self.assertEqual(len(b), 7)
        for i in (0, -1):
            self.assertEqual(a[i].get("d"), b[i].get("d"))
        self.assertGreater(len(a), len(b))

    def test_narrow_peak(self):
        group = ink(
            "M0 0 L100 0",
            width=6,
            nib=2,
            pressure=[(0, 0), (0.1, 0), (0.11, 1), (0.12, 0), (1, 0)],
        )
        top = parse_path(group[-1].get("d"))
        self.assertTrue(any(abs(seg.end - (11 + 2j)) < 1e-7 for seg in top))

    def test_dot_cannot_be_inked_or_silently_dropped(self):
        for d in ("M20 20L20 20", "M0 0L5 5 M20 20L20 20"):
            with self.assertRaises(ValueError):
                fit_and_ink(d)

    def test_closepath_before_continuation(self):
        loop = "M0 0C50 0 50 100 0 100C-50 100 -50 0 0 0"
        for close in ("Z", "z"):
            with self.assertRaisesRegex(ValueError, "closepath"):
                ink(loop + close + "L100 0")

    def test_overflowing_coordinate(self):
        with self.assertRaises(ValueError):
            ink("M0 0L1e999 1")

    def test_unsupported_and_invalid(self):
        for d in ["M0 0 L1 1 L2 0", "M0 0L0 2Z", "M0 0L0 1 M0 1L1 1"]:
            with self.assertRaises(ValueError):
                fit_and_ink(d)
        for params in [
            {"nib": 0},
            {"width": np.inf},
            {"pressure": [(0, 0), (0.5, -1), (1, 0)]},
            {"width": 1, "nib": 2},
        ]:
            with self.assertRaises(ValueError):
                ink("M0 0L2 2", **params)
        with self.assertRaises(ValueError):
            ink("M0 0 C1 0 1 1 0 1", width=12)
        with self.assertRaises(ValueError):
            fit_and_ink("M0 40 C60 -70 120 150 200 40", fit_options={"max_segments": 1})


if __name__ == "__main__":
    unittest.main()
