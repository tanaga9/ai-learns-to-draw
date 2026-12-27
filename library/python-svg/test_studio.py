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
        for invalid in [dict(settings={"grain": 101}), dict(settings={"red": "0\"/>"}),
                        dict(settings={"curve": 2}), dict(invert=1),
                        dict(shapes=[dict(tool="ellipse", op="add", points=[[1, 2], [5, 2]],
                                          alpha=1, size=1, feather=0)]),
                        dict(shapes=[dict(tool="gradient", op="add", points=[[1, 2], [5, 71]],
                                          alpha=1, size=1, feather=0)])]:
            state["current"]["edits"]["0"] = {**edit, **invalid}
            with self.assertRaises(ValueError):
                studio.render(state)
