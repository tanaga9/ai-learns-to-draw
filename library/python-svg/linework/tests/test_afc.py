import unittest

from linework.afc import fit, fit_path, sample, turns
from svgpathtools import parse_path


class AutoFit(unittest.TestCase):
    def test_straight_and_stationary(self):
        d, r = fit_path("m2 1 c0 0 8 0 8 0")
        self.assertEqual(r[0]["pulses"], 0)
        self.assertEqual(len(parse_path(d)), 1)
        self.assertEqual(parse_path(d).end, 10 + 1j)

    def test_quadratic_and_non_cubic(self):
        for q in ([0, 50 + 50j, 100], [0, 15j, 25 + 45j, 55 + 30j, 100]):
            z, r = fit([q])
            self.assertTrue(r["accepted"])
            self.assertEqual((z[0], z[-1]), (q[0], q[-1]))
            self.assertLessEqual(max(abs(z - sample([q]))), 1.25)

    def test_inflection(self):
        q = [[40j, 60 - 70j, 120 + 150j, 200 + 40j]]
        b, r = fit(q)
        self.assertTrue(r["accepted"])
        self.assertEqual(turns(b), turns(sample(q)))

    def test_corner(self):
        d, reports = fit_path("M 0 0 Q 30 0 50 30 L 50 -10")
        self.assertEqual(len(reports), 2)
        self.assertEqual(parse_path(d)[-1].start, 50 + 30j)

    def test_loop_pen_lifts_and_closure(self):
        for close in ("", "z"):
            d, r = fit_path("M0 0 C90 0 0 90 0 0" + close)
            self.assertEqual(d.endswith("Z"), bool(close))
            self.assertTrue(r[0]["accepted"])
            self.assertEqual(parse_path(d).end, 0)
        d, r = fit_path("M0 0 L10 0 m0 0 l20 0")
        self.assertEqual(d.count("M"), 2)
        self.assertEqual(parse_path(d).end, 30)

    def test_zero_length_subpath(self):
        d, reports = fit_path("M0 0L5 5 m15 15l0 0 m2 3l5 0")
        self.assertEqual(d.count("M"), 3)
        self.assertEqual([r["output"] for r in reports], ["line", "original", "line"])
        path = parse_path(d)
        self.assertEqual(path[1].bpoints(), (20 + 20j, 20 + 20j))
        self.assertEqual(path[2].start, 22 + 23j)

        for close in ("", "Z"):
            d, reports = fit_path("M0 0L0 0" + close)
            self.assertEqual(d.endswith("Z"), bool(close))
            self.assertEqual(parse_path(d)[0].bpoints(), (0j, 0j))
            self.assertFalse(reports[0]["accepted"])

    def test_closed_moveto_dot(self):
        d, reports = fit_path("M20 20Z m5,-2z m2 3l5 0")
        self.assertEqual(d.count("Z"), 2)
        self.assertEqual(
            [r["output"] for r in reports], ["original", "original", "line"]
        )
        path = parse_path(d)
        self.assertEqual(path[0].bpoints(), (20 + 20j, 20 + 20j))
        self.assertEqual(path[1].bpoints(), (25 + 18j, 25 + 18j))
        self.assertEqual(path[2].bpoints(), (27 + 21j, 32 + 21j))

    def test_fallback(self):
        d, r = fit_path("M1 0 L10 0 C0 20 90 -60 80 10", 0.001, 0)
        self.assertFalse(r[-1]["accepted"])
        self.assertEqual(
            parse_path(d)[-1].bpoints(), (10 + 0j, 20j, 90 - 60j, 80 + 10j)
        )

    def test_invalid(self):
        for q in ([], [[0, 0]], [[0, float("nan")]], [[1, 2], [4, 5]]):
            with self.assertRaises((ValueError, TypeError)):
                fit(q)
        for d in ["M0 0 A10 10 0 0 1 3 4", "M0 0"]:
            with self.assertRaises((ValueError, TypeError)):
                fit_path(d)
        with self.assertRaises((ValueError, TypeError)):
            fit_path("M0 0 L5 5", -1)


if __name__ == "__main__":
    unittest.main()
