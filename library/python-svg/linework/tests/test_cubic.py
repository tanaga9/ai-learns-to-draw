import unittest

import numpy as np
from linework.afc import fit_path, sample
from linework.cubic_fit import compress, evaluate, resample
from svgpathtools import CubicBezier, parse_path


class CubicTests(unittest.TestCase):
    def assert_smooth(self, path, closed=False):
        for i in range(0 if closed else 1, len(path)):
            a, b = path[i - 1], path[i]
            self.assertEqual(a.end, b.start)
            self.assertLess(abs(np.angle(a.derivative(1) / b.derivative(0))), 1e-9)

            def curvature(seg, t):
                v = seg.derivative(t)
                return (seg.derivative(t, 2) / v).imag / abs(v)

            self.assertAlmostEqual(curvature(a, 1), curvature(b, 0), places=9)

    def test_round_trip(self):
        src = "M0 40 C60 -70 120 150 200 40"
        d, r = fit_path(src)
        path = parse_path(d)
        self.assertTrue(all(isinstance(seg, CubicBezier) for seg in path))
        self.assertTrue(1 < len(path) <= 8)
        self.assertEqual(len(path), r[0]["cubic"]["segments"])
        self.assert_smooth(path)
        self.assertEqual((path.start, path.end), (40j, 200 + 40j))
        line = parse_path(fit_path(src, cubic_tolerance=None)[0])
        target = resample(np.array([line.start] + [seg.end for seg in line]), 3840)
        approx = evaluate(np.array([seg.bpoints() for seg in path]), 3840)
        self.assertLessEqual(abs(approx - target).max(), 0.25)
        self.assertLessEqual(
            abs(approx - sample([parse_path(src)[0].bpoints()], 3840)).max(), 1.25
        )

    def test_periodic(self):
        src = "M100 0 C100 55 55 100 0 100 S-100 55 -100 0 S-55 -100 0 -100 S100 -55 100 0Z"
        d, r = fit_path(src)
        self.assertEqual(r[0]["output"], "cubic")
        self.assertTrue(d.endswith("Z"))
        self.assert_smooth(parse_path(d), True)

    def test_budget(self):
        src = "M0 40 C60 -70 120 150 200 40"
        d, r = fit_path(src, max_segments=1, cubic_tolerance=0.001)
        self.assertEqual(r[0]["output"], "polyline")
        self.assertEqual(d, fit_path(src, cubic_tolerance=None)[0])

    def test_source_guard(self):
        z = np.exp(1j * np.linspace(0, 1, 481))
        a, _ = compress(z, 0.1, 1, reference=z + 1, source_limit=0.1)
        self.assertIsNone(a)

    def test_invalid(self):
        for options in [{"tolerance": -1}, {"max_segments": 0}, {"periodic": True}]:
            with self.assertRaises(ValueError):
                compress([0, 1, 2, 3], **options)
        with self.assertRaises(ValueError):
            compress([0j] * 4)
