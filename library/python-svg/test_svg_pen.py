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
        for name in ("early", "late", "broken"):
            self.assertEqual(len(layers[name]), 7)
            for mark in layers[name]:
                self.assertEqual(mark.get("fill"), "none")
                self.assertEqual(float(mark.get("stroke-width")), 5)
        late, dry = layers["late"], layers["broken"]
        changed = [i for i in range(7) if late[i].get("d") != dry[i].get("d")]
        self.assertEqual(changed, [1, 2, 4, 5])


if __name__ == "__main__":
    unittest.main()
