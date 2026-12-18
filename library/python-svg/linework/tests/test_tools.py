import unittest
from xml.etree import ElementTree as ET

from svgpathtools import parse_path

from drawing import Drawing
from drawing.motifs import scatter_along_path
from lantern import demo
from linework import Pen
from linework.pen import ink


class ToolsTests(unittest.TestCase):
    def test_exact_quadratic(self):
        q = "M0 0Q30 30 60 0"
        a = ink(q)
        b = ink("M0 0 C20 20 40 20 60 0")
        self.assertEqual(a.find("path[@data-offset='0.0']").get("d"), q)
        for i in (0, -1):
            self.assertEqual(a[i].get("d"), b[i].get("d"))
        ink("M0 0q30 30 60 0t60 0")
        for d in ("M0 0Q20 20 40 0L60 0", "M0 0Q0 0 0 0", "M0 0Q10 10 20 0Z"):
            with self.assertRaises(ValueError):
                ink(d)

    def test_profiles(self):
        layer = Drawing(110, 20).layer("ink")
        pen = Pen(8, nib=1, pressure="early")
        line = "M0 10L100 10"
        for profile, peak in [
            (None, 25),
            ("late", 75),
            ("balanced", 50),
            ("taper_in", 80),
            ("taper_out", 20),
        ]:
            mark = pen.draw(layer, line, pressure=profile)
            rail = parse_path(mark[-1].get("d"))
            self.assertTrue(any(abs(seg.end - (peak + 13.5j)) < 1e-6 for seg in rail))
            self.assertEqual((rail.start, rail.end), (10j, 100 + 10j))
        self.assertEqual(len(Pen(8, nib=1, dry=True).draw(layer, line)), 7)
        for p in [Pen(2, pressure="early"), Pen(2, nib=1, pressure="missing")]:
            with self.assertRaises(ValueError):
                p.draw(layer, line)
        self.assertEqual(len(layer.element), 6)

    def test_stamps(self):
        def make(seed, spacing=5):
            doc = Drawing(20, 20)
            group = scatter_along_path(
                doc,
                "marks",
                lambda g: g.circle(0, 0, 1, fill="#112233"),
                "M1 1L1 11",
                spacing=spacing,
                scale=(0.4, 0.7),
                seed=seed,
            )
            self.assertEqual(len(group.element), 2)
            self.assertIn(
                "translate(1.0 6.0) rotate(90.0)", group.element[1].get("transform")
            )
            return ET.tostring(group.element)

        self.assertEqual(make(4), make(4))
        self.assertNotEqual(make(4), make(5))
        for invalid in [0, -1, 1e-12]:
            with self.assertRaises(ValueError):
                make(0, invalid)

    def test_example(self):
        doc = demo()
        self.assertEqual(doc.validate(), [])
        self.assertEqual(len(doc.element.findall(".//g[@stroke-width='1']")), 4)
