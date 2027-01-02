"""Validate studio data and offline SVG replay with no browser dependencies."""
from copy import deepcopy
from pathlib import Path
import shutil
import tempfile
import unittest
from xml.etree import ElementTree as ET

from drawing.finish import FinishPanel
from drawing.studio import create, replay


class StudioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / "art.svg"
        self.base.write_text("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 70">
        <rect width="100" height="70" fill="#556677"/>
        <g id="shine"><path opacity=".21" d="M0 0H30V20Z"/><g id="other" opacity=".5"/></g>
        <g id="ref"/><g id="moved" transform="translate(2 3)"/></svg>""", encoding="utf-8")
        self.page = self.base.with_suffix(".html")

    def test_standalone_without_special_controls(self):
        create(self.base, title="</script><b>").save(self.page)
        html = self.page.read_text(encoding="utf-8")
        self.assertNotIn("</script><b>", html)
        self.assertIn("Stephen Ruiz Ltd", html)
        self.assertNotIn("/*ENGINE*/", html)
        self.assertNotIn("<script src", html)
        self.assertNotIn("/*UI*/", html)
        for scopes in (dict(regions={"Bad": "shine"}), dict(layers={"Bad": "moved"}),
                       dict(layers={"Bad": "missing"}), dict(layers={"Duplicate": ["shine", "shine"]})):
            with self.assertRaises(ValueError):
                create(self.base, **scopes)

    @unittest.skipUnless(shutil.which("node"), "Offline replay needs Node")
    def test_controls_and_standalone_replay(self):
        panel = FinishPanel(self.base, "Study")
        panel.opacity_mix("light", "Light", ["shine"], initial=30, exclude=["other"])
        panel.compare("Reference", "ref")
        studio = panel.studio(layers={"Glow": "shine"})
        studio.save(self.page)
        session = studio.session()
        self.assertEqual(studio.render(session), panel.render(panel.selection()))
        session["current"]["values"]["light"] = 60
        session["current"]["pins"] = [dict(at=[4, 10], text="<never-paint/>")]
        session["snapshots"].append(dict(name="Light", state=deepcopy(session["current"])))
        session["current"]["edits"]["1"] = dict(settings={}, disabled=[], invert=False, shapes=[
            dict(tool="brush", op="subtract", points=[[5, 10], [7, 18]], alpha=.6, feather=.3, size=10)])
        svg = replay(self.page, session)
        self.assertEqual(svg, studio.render(session))
        ET.fromstring(svg)
        self.assertIn('opacity="0.42"', svg)
        self.assertIn('opacity=".5"', svg)
        self.assertIn('id="ref" display="none"', svg)
        self.assertIn('mask="url(#fs-m1)"', svg)
        self.assertNotIn("never-paint", svg)
        self.assertIn("feGaussianBlur", svg)
        session["snapshots"][0]["state"]["values"]["light"] = 101
        with self.assertRaises(ValueError):
            replay(self.page, session)

    @unittest.skipUnless(shutil.which("node"), "Offline replay needs Node")
    def test_untrusted_settings(self):
        studio = create(self.base)
        state = studio.session()
        for entry in [dict(revision="wrong"), dict(current={}),
                      dict(current=dict(values={}, edits={"2": {}}, pins=[]))]:
            with self.assertRaises(ValueError):
                studio.render({**state, **entry})
        edit = dict(settings={}, disabled=[], shapes=[], invert=False)
        state["current"]["edits"]["0"] = edit
        for invalid in [dict(settings={"grain": 201}), dict(settings={"red": "0\"/>"}),
                        dict(settings={"curve": 2}), dict(invert=1),
                        dict(shapes=[dict(tool="ellipse", op="add", points=[[1, 2], [5, 2]],
                                          alpha=1, size=1, feather=0)]),
                        dict(shapes=[dict(tool="gradient", op="add", points=[[1, 2], [5, 71]],
                                          alpha=1, size=1, feather=0)])]:
            state["current"]["edits"]["0"] = {**edit, **invalid}
            with self.assertRaises(ValueError):
                studio.render(state)

    def test_compact_window_and_particle_scopes(self):
        panel = FinishPanel(self.base, "Study")
        for window in [(2, 7), (0, 12), (0, 0)]:
            with self.assertRaises(ValueError):
                panel.slider("size", "Size", values=range(10), initial=1, unit="px",
                             window=window, targets={("other", "x"): float})
        panel.slider("size", "Size", values=range(10), initial=1, unit="px",
                     window=(1, 4), targets={("other", "x"): float})
        self.assertIn('x="8.0"', panel.render(panel.selection(size=8)))
        for invalid in [{"seed": -1}, {"color": "red"}, {"mask": "shine"},
                        {"anchors": []}, {"anchors": [(1, 88)]}, {"strength": 20}]:
            with self.assertRaises(ValueError):
                panel.studio(particles={"Dots": invalid})

    @unittest.skipUnless(shutil.which("node"), "Offline replay needs Node")
    def test_seeded_particles_and_extended_replay(self):
        studio = create(self.base, particles={"Dust": {"seed": 13, "anchors": [[35, 15]]},
                                             "Drops": {"seed": 14}})
        session = studio.session()
        edits = session["current"]["edits"]
        edits["0"] = dict(settings={"exposure": -3, "saturation": 120},
                          shapes=[], invert=False, disabled=[])
        edits["1"] = dict(settings={"count": 30, "strength": 70, "blur": 1.25, "spread": 2.5},
                          shapes=[], invert=False, disabled=[])
        edits["2"] = dict(settings={"count": 40, "strength": 60},
                          shapes=[], invert=False, disabled=[])
        studio.save(self.page, session=session)
        xml = replay(self.page, session)
        self.assertEqual(xml, studio.render(session))
        self.assertEqual(xml.count("<circle "), 70)
        self.assertIn('stdDeviation="1.25"', xml)
        edits["2"]["disabled"] = ["strength"]
        edits["1"]["settings"]["count"] = 35
        second = studio.render(session)
        self.assertEqual(second.count("<circle "), 35)

        def marks(text):
            return [el.attrib for el in ET.fromstring(text).iter("{http://www.w3.org/2000/svg}circle")]

        self.assertEqual(marks(xml)[:30], marks(second)[:30])
        edits["1"]["settings"].update(radius=4.5, blur=6, strength=10)
        changed = marks(studio.render(session))
        self.assertEqual([(m["cx"], m["cy"]) for m in marks(second)], [(m["cx"], m["cy"]) for m in changed])
        self.assertNotEqual(marks(second)[0]["r"], changed[0]["r"])
        for bad in [{"count": 2.5}, {"blur": -1}, {"spread": 514}, {"strength": 101},
                    {"radius": 0}, {"glow": 2}]:
            edits["1"]["settings"] = bad
            with self.assertRaises(ValueError):
                studio.render(session)

    @unittest.skipUnless(shutil.which("node"), "Offline replay needs Node")
    def test_particle_revision_and_global_mask(self):
        studio = create(self.base, particles={"Dust": {"seed": 7}})
        session = studio.session()
        cut = dict(tool="ellipse", op="add", points=[[50, 20], [65, 28]], alpha=1, feather=0, size=3)
        session["current"]["edits"] = {
            "0": dict(settings={"contrast": 130}, disabled=[], shapes=[cut], invert=False),
            "1": dict(settings={"count": 12, "strength": 80}, disabled=[], shapes=[], invert=False),
        }
        doc = ET.fromstring(studio.render(session))
        ids = [node.get("id") for node in doc.iter() if node.get("id")]
        self.assertEqual(len(set(ids)), len(ids))
        other = create(self.base, particles={"Dust": {"seed": 8}})
        with self.assertRaises(ValueError):
            other.save(self.page, session=session)
        self.assertFalse(self.page.exists())
