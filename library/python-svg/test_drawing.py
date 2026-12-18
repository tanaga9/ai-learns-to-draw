"""Standard-library drawing checks, including reject-before-overwrite cases."""

import math
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from drawing import Drawing
from drawing.color import darken, lighten, mix, saturate, shift_hue
from linework import Pen


class DrawingTests(unittest.TestCase):
    def setUp(self):
        self.doc = Drawing(120, 80, "Light & shade")

    def test_nested_sibling_order(self):
        top = self.doc.layer("top", translate=(30, 20), rotate=-10, scale=0.75)
        top.layer("detail").circle(0, 0, 5, fill="#ddeeff")
        self.doc.layer("bottom", before="top").ellipse(5, 6, 1, 2, fill="#abcdef")
        groups = self.doc.element.findall("g")
        self.assertEqual([node.get("id") for node in groups], ["bottom", "top"])
        self.assertEqual(
            top.element.get("transform"),
            "translate(30 20) rotate(-10) scale(0.75 0.75)",
        )
        with self.assertRaises(ValueError):
            self.doc.layer("other", before="detail")
        self.assertEqual(self.doc.validate(), [])

    def test_clip_and_gradients(self):
        doc = self.doc
        sky = doc.linear_gradient("shadow", ["#000000", "#112233", "#ffffff"])
        glow = doc.radial_gradient("light", [(0, "#ffbb22", 1), (0.7, "#ffbb22", 0)])
        layer = doc.mirror_x("reflected", 60)
        shape = layer.rect(10, 10, 34, 56, fill=sky, width=3, stroke="#112233")
        inside = layer.clip(shape, "window")
        inside.circle(10, 10, 22, fill=glow)
        Pen(1).draw(inside, "M0 0L5 5")
        shape.set("width", "40")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "test.svg"
            self.assertEqual(doc.save(output), [])
            root = ET.parse(output)
        self.assertEqual(root.find("{*}title").text, "Light & shade")
        boundary = root.find(".//{*}rect")
        self.assertEqual(boundary.get("width"), "40")
        self.assertEqual(boundary.get("stroke-width"), "3")
        self.assertEqual(boundary.get("fill"), "url(#shadow)")
        self.assertEqual(
            root.find(".//{*}use").get("{http://www.w3.org/1999/xlink}href"),
            "#" + boundary.get("id"),
        )
        self.assertEqual(len(root.findall(".//{*}rect")), 1)
        self.assertEqual(doc.defs[0][1].get("offset"), "0.5")
        self.assertEqual(doc.defs[1][1].get("stop-opacity"), "0")
        with self.assertRaises(ValueError):
            doc.clip(shape, "foreign")

    def test_invalid_gradient_does_not_leave_definition(self):
        for stops in (
            [],
            ["#111111"],
            ["shadow", "#112233"],
            [(1, "#333333", 1), (0, "#333333", 1)],
            [(0, "#123456", math.nan), "#ffffff"],
        ):
            with self.assertRaises(ValueError):
                self.doc.linear_gradient("shadow", stops)
        self.assertEqual(len(self.doc.defs), 0)

    def test_validation_before_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "test.svg"
            target.write_bytes(b"original")
            self.doc.layer("same")
            self.doc.layer("same")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                self.doc.save(target)
            self.assertEqual(target.read_bytes(), b"original")

    def test_bad_references_and_numbers(self):
        for attr, value in [
            ("fill", "shadow"),
            ("stroke", "#12345g"),
            ("fill", "url(#missing)"),
            ("fill", "url(#layer)"),
            ("clip-path", "url(#layer)"),
            ("d", "M0 0LNaN 1"),
            ("d", "M0 0L1e999 2"),
        ]:
            with self.subTest(attr=attr, value=value), self.assertRaises(ValueError):
                doc = Drawing(1, 1)
                doc.layer("layer").path("M0 0L1 1").set(attr, value)
                doc.validate()
        with self.assertRaises(ValueError):
            self.doc.circle(0, 0, 0)
        with self.assertRaises(ValueError):
            self.doc.layer("invalid", scale=0)
        with self.assertRaises(ValueError):
            self.doc.rect(1, 1, 1, 1, opacity=1.1)

    def test_advisories(self):
        self.doc.layer("spare")
        self.doc.linear_gradient("sky", ["#abcdef", "#ffffff"])
        self.assertCountEqual(
            self.doc.validate(), ["Empty layer spare", "Unused definition sky"]
        )

    def test_palette(self):
        self.assertEqual(mix("#ff0000", "#0000ff", 0.5), "#800080")
        self.assertEqual(lighten("#123456", 1), "#ffffff")
        self.assertEqual(darken("#123456", 1), "#000000")
        self.assertEqual(shift_hue("#ff0000", -120), "#0000ff")
        self.assertEqual(saturate("#00ff00", -1), "#808080")
        with self.assertRaises(ValueError):
            lighten("#111111", math.nan)
