"""Geometry and opacity contracts for editable shadows."""
import unittest

from drawing import Drawing
from drawing.shadows import Shadows


class ShadowTests(unittest.TestCase):
    def setUp(self):
        self.doc = Drawing(100, 90)
        self.receiver = self.doc.circle(50, 40, 20, fill="#ffffff")
        self.shade = Shadows(self.doc, self.receiver, "cloth", ink="#002233")

    def test_share_clip_and_falloff(self):
        first = self.shade.soft("contact", 40, 40, 8, 3, angle=30)
        other = self.shade.soft("ao", 50, 47, 5, 3)
        self.assertEqual(first.get("fill"), other.get("fill"))
        self.assertEqual(first.get("transform"), "rotate(30 40 40)")
        self.assertEqual(self.doc.defs.find("clipPath/use").get("xlink:href"),
                         "#" + self.receiver.get("id"))
        self.assertEqual(self.doc.validate(), [])

    def test_group_strength_preserves_mark_opacity(self):
        mark = self.shade.shape("form", "M0 0 H90 V90 Z", opacity=.4)
        self.shade.shape("cast", "M0 0 H30 V30 Z")
        self.shade.set_strength("form", .3)
        self.assertEqual(mark.get("opacity"), "0.4")
        self.assertEqual(self.shade.layer("form").element.get("opacity"), "0.3")
        self.assertEqual(self.shade.layer("cast").element.get("opacity"), "1")
        self.assertEqual(self.doc.validate(), [])

    def test_reject_invalid_controls(self):
        for kind, value in (("form", -1), ("ao", 1.5), ("blur", 1), ("cast", float("nan"))):
            with self.assertRaises(ValueError):
                self.shade.set_strength(kind, value)
        for radius in (0, -2, float("inf")):
            with self.assertRaises(ValueError):
                self.shade.soft("contact", 20, 25, radius, 10)
        with self.assertRaises(ValueError):
            Shadows(self.doc.layer("other"), self.receiver, "bad", ink="#000000")
