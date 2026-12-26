"""Exercise finish choices without a browser or renderer."""
import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from drawing.finish import FinishPanel


MASTER = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="10 20 100 50">
<g id="base"/><g id="B"/><g id="C" display="none"/>
<ellipse id="glow" rx="4" ry="2"/>
<g id="original"/>
</svg>"""


class FinishChoices(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "master.svg"
        self.path.write_text(MASTER, encoding="utf-8")

    def panel(self, factor=4):
        panel = FinishPanel(self.path, "Light & shade")
        panel.slider("span", "Width", values=[1, 1.25, 2], initial=1, unit="×",
                     targets={("glow", "rx"): lambda n: factor * n, ("glow", "ry"): lambda n: 2 * n})
        panel.part("patch", "Patch", {"A": None, "B": "B", "Vector": "C"}, initial="B")
        panel.compare("A", "original")
        panel.detail("Edge", (10, 25, 20, 30))
        return panel

    def test_replay_after_reopening(self):
        panel = self.panel()
        for choice, visible in [("A", []), ("B", ["B"]), ("Vector", ["C"])]:
            selection = json.loads(json.dumps(panel.selection(patch=choice, span=1.25)))
            root = ET.fromstring(self.panel().render(selection))
            self.assertEqual(root.get("viewBox"), "10 20 100 50")
            layers = {g.get("id"): g.get("display") for g in root.findall("{*}g")}
            self.assertIsNone(layers["base"])
            self.assertEqual(layers["original"], "none")
            self.assertEqual([k for k, v in layers.items() if v == "inline"], visible)
            glow = root.find("{*}ellipse")
            self.assertEqual((float(glow.get("rx")), float(glow.get("ry"))), (5, 2.5))
        self.assertEqual(self.path.read_text(encoding="utf-8"), MASTER)

    def test_reject_stale_art_or_mapping(self):
        selection = self.panel().selection()
        with self.assertRaises(ValueError):
            self.panel(factor=5).render(selection)
        self.path.write_text(MASTER.replace('rx="4"', 'rx="9"'), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.panel().render(selection)

    def test_partial_change_preserves_agreed_parts_and_revision(self):
        panel = self.panel()
        prior = panel.selection(patch="Vector", span=2)
        updated = panel.revise(prior, span=1.25)
        self.assertEqual(updated, panel.selection(patch="Vector", span=1.25))
        self.assertEqual(prior["values"]["span"], 2)
        for invalid in (self.panel(factor=3).selection(), {**prior, "values": {"patch": "A"}}):
            with self.assertRaises(ValueError):
                panel.revise(invalid, span=1)
        with self.assertRaises(ValueError):
            panel.revise(prior, span=1.1)

    def test_reject_choices_masked_by_another_switch_or_hidden_parent(self):
        for parent in ('id="B"', 'display="none"'):
            nested = MASTER.replace('<g id="B"/>', f'<g {parent}><g id="cuff"/></g>')
            self.path.write_text(nested, encoding="utf-8")
            panel = FinishPanel(self.path, "Jacket")
            panel.part("cuff", "Cuff", {"A": None, "C": "cuff"}, initial="C")
            if parent == 'id="B"':
                panel.part("sleeve", "Sleeve", {"A": None, "B": "B"}, initial="A")
            with self.assertRaises(ValueError):
                panel.selection()

    def test_comparison_must_stay_independent_of_adjustments(self):
        nested = MASTER.replace('<g id="original"/>', '<g id="outer"><g id="original"><g id="inner"/></g></g>')
        self.path.write_text(nested, encoding="utf-8")
        for key in ("inner", "original", "outer"):
            panel = FinishPanel(self.path, "Comparison")
            panel.compare("Source", "original")
            panel.slider("light", "Light", values=[0, 1], initial=1, unit="",
                         targets={(key, "opacity"): float})
            with self.subTest(key=key), self.assertRaises(ValueError):
                panel.selection()

    def test_require_every_choice_with_exact_values(self):
        panel = self.panel()
        selection = panel.selection()
        for values in ({"patch": "A"}, {"patch": "A", "span": 1, "extra": 1},
                       {"patch": "unknown", "span": 1}, {"patch": "B", "span": 1.1},
                       {"patch": "B", "span": True}, {"patch": "A", "span": "1"}):
            with self.subTest(values=values), self.assertRaises(ValueError):
                panel.render({**selection, "values": values})

    def test_invalid_targets_ranges_and_details(self):
        panel = self.panel()
        for target in ("missing", "glow", "C"):
            with self.assertRaises(ValueError):
                panel.part("other", "Other", {"A": None, "B": target}, initial="A")
        for attr, values in [("opacity", [0, 2]), ("x", [0, float("inf")]),
                             ("x", [0, 0]), ("rx", [1, 2]), ("href", [1, 2])]:
            with self.assertRaises(ValueError):
                panel.slider("other", "Test", values=values, initial=values[0], unit="",
                             targets={("glow", attr): lambda n: n})
        with self.assertRaises(ValueError):
            panel.detail("Outside", (0, 0, 50, 20))

    def test_local_page_carries_exact_choices_and_escapes_labels(self):
        panel = FinishPanel(self.path, "光 </script> & 影", language="ja")
        panel.part("patch", "部分", {"A": None, "B": "B"}, initial="A")
        page = self.path.with_suffix(".html")
        panel.save(page)
        payload = page.read_text(encoding="utf-8").split('id="panel-data">')[1].split("</script>")[0]
        data = json.loads(payload)
        self.assertEqual(data["title"], panel.title)
        self.assertEqual(data["revision"], panel.selection()["revision"])
        self.assertEqual(data["controls"]["patch"]["choices"], ["A", "B"])

    def test_static_master_only(self):
        for fragment in ('<image href="other.png"/>', '<g id="B"/>', '<script/>', '<g onclick="x"/>'):
            self.path.write_text(MASTER.replace("</svg>", fragment + "</svg>"), encoding="utf-8")
            with self.assertRaises(ValueError):
                FinishPanel(self.path, "Test")
