"""Check the examples without rewriting the saved drawing."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

import svg_pen

HERE = Path(__file__).resolve().parent


class SVGExamples(unittest.TestCase):
    def test_demo_writes_svg(self):
        with TemporaryDirectory() as tmp:
            preview = Path(tmp) / "strokes.svg"
            svg_pen.demo(preview)
            root = ET.parse(preview).getroot()
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        ids = [node.get("id") for node in root.iter() if "id" in node.attrib]
        self.assertEqual(len(ids), len(set(ids)))
        for name in ("uniform", "pen", "dry"):
            layer = root.find(f".//*[@id='{name}']")
            self.assertIsNotNone(layer)
            self.assertTrue(any(p.get("d") for p in layer.findall("{*}path")))

    def test_pen_rejects_coincident_endpoints(self):
        root = svg_pen.canvas(100, 100, "Loop")
        with self.assertRaises(ValueError):
            svg_pen.faux_g_pen(root, ((0, 0), (10, 20), (30, 40), (0, 0)), "black")

    def test_thin_strands_overlap_and_preserve_dry_edges(self):
        page = svg_pen.canvas(100, 100, "Thin strands")
        curve = ((10, 50), (25, 50), (75, 50), (90, 50))
        solid = svg_pen.group(page, "solid")
        dry = svg_pen.group(page, "dry")
        svg_pen.faux_g_pen(solid, curve, "black", width=1, spread=(12, 12))
        svg_pen.faux_g_pen(dry, curve, "black", width=1, spread=(12, 12), dry=True)

        paths = [mark.get("d") for mark in solid]
        self.assertGreater(len(paths), len(dry))
        self.assertEqual(paths[0], dry[0].get("d"))
        self.assertEqual(paths[-1], dry[-1].get("d"))
        self.assertIn(dry[len(dry) // 2].get("d"), paths)
        for d in paths:
            coords = list(map(float, d[1:].replace("C", "").split()))
            self.assertEqual(coords[:2], [10, 50])
            self.assertEqual(coords[-2:], [90, 50])

        # The two controls are equally displaced, so the widest gap is at t=0.5.
        control_y = [float(d.split()[3]) for d in paths]
        for left, right in zip(control_y, control_y[1:]):
            self.assertLess(.75 * (right - left), 1)

    def test_strand_budget(self):
        curve = ((0, 0), (1, 1), (2, 1), (3, 0))
        # width 15 and spread 17 require one pair per unit of 17.
        limit = svg_pen.MAX_SOLID_STRANDS // 2
        for pairs in (0, limit - 1, limit):
            layer = svg_pen.canvas(10, 10, "Budget")
            svg_pen.faux_g_pen(layer, curve, "black", width=15, spread=(17 * pairs, 0))
            self.assertEqual(len(layer.findall("path")), 2 * pairs + 1)

        layer = svg_pen.canvas(10, 10, "Budget")
        for width, spread in [(15, (0, 17 * (limit + 1))), (1e-310, (12, 12))]:
            with self.assertRaisesRegex(ValueError, "exceeds"):
                svg_pen.faux_g_pen(layer, curve, "black", width=width, spread=spread)
            self.assertEqual(layer.findall("path"), [])
        svg_pen.faux_g_pen(layer, curve, "black", width=.001, dry=True)
        self.assertEqual(len(layer.findall("path")), 7)

    def test_normalized_coordinates_keep_distinct_overlapping_strands(self):
        layer = svg_pen.canvas(1, 1, "Fine lines")
        curve = ((0, .5), (.25, .5), (.75, .5), (1, .5))
        width = .0005
        svg_pen.faux_g_pen(layer, curve, "black", width=width, spread=(.003, .003))
        midpoints = []
        for mark in layer.findall("path"):
            y = list(map(float, mark.get("d").split()[1::2]))
            midpoints.append((y[0] + 3*y[1] + 3*y[2] + y[3]) / 8)
        self.assertGreater(len(midpoints), 1)
        for left, right in zip(midpoints, midpoints[1:]):
            self.assertGreater(right - left, 0)
            self.assertLess(right - left, width)

    def test_readme_example(self):
        example = (HERE / "README.md").read_text().split("```python\n", 1)[1].split("```", 1)[0]
        with TemporaryDirectory() as tmp:
            script = Path(tmp) / "example.py"
            script.write_text(example)
            (Path(tmp) / "svg_pen.py").write_bytes((HERE / "svg_pen.py").read_bytes())
            subprocess.run([sys.executable, script], cwd=tmp, check=True)
            root = ET.parse(Path(tmp) / "wave.svg").getroot()
        layers = {g.get("id"): g.findall("{*}path") for g in root.findall("{*}g")}
        self.assertEqual(len(layers["guide"]), 1)
        self.assertGreater(len(layers["early"]), len(layers["broken"]))
        self.assertEqual(len(layers["early"]), len(layers["late"]))
        self.assertEqual(len(layers["broken"]), 7)
        for name in ("early", "late", "broken"):
            for mark in layers[name]:
                self.assertEqual(mark.get("fill"), "none")
                self.assertEqual(float(mark.get("stroke-width")), 1.25)
        late, dry = layers["late"], layers["broken"]
        for index in (0, -1):
            self.assertEqual(late[index].get("d"), dry[index].get("d"))


if __name__ == "__main__":
    unittest.main()
