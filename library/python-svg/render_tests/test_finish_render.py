"""Check the full result, local changes and reversibility at native size."""
from pathlib import Path
import tempfile
import unittest

from drawing import Drawing
from drawing.finish import FinishPanel
from review import difference_bounds, render


class FinishRender(unittest.TestCase):
    def test_patch_and_light_have_independent_bounds(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        master = Path(folder.name) / "master.svg"
        doc = Drawing(80, 60)
        doc.rect(0, 0, 80, 60, fill="#123456")
        patch = doc.clip(doc.rect(10, 15, 20, 30), "patch").as_editor_layer(visible=False)
        patch.rect(0, 0, 80, 60, fill="#ff0000")
        doc.rect(50, 20, 12, 10, fill="#ffffff", opacity=0).set("id", "glow")
        doc.layer("source").as_editor_layer(visible=False).rect(0, 0, 80, 60, fill="#abcdef")
        self.assertEqual(doc.save(master), [])
        panel = FinishPanel(master, "Two decisions")
        panel.part("surface", "Surface", {"base": None, "red": "patch"}, initial="base")
        panel.slider("light", "Light", values=range(101), initial=0, unit="%",
                     targets={("glow", "opacity"): lambda v: v / 100})
        panel.compare("Original", "source")
        panel.detail("Corner", (0, 0, 40, 50))

        def output(**values):
            path = master.with_name("selected.svg")
            path.write_text(panel.render(panel.selection(**values)), encoding="utf-8")
            return render(path)

        base = render(master)
        red = output(surface="red")
        self.assertEqual(difference_bounds(base, red), (10, 15, 20, 30))
        for light in (50, 100):
            mix = output(surface="red", light=light)
            self.assertEqual(difference_bounds(red, mix), (50, 20, 12, 10))
            self.assertEqual(difference_bounds(output(light=light), mix), (10, 15, 20, 30))
        self.assertIsNone(difference_bounds(base, output()))
