"""Check compositing bounds, mask math and resets using the production compiler."""
from pathlib import Path
import shutil
import tempfile
import unittest


from drawing.studio import create
from review import difference_bounds, render


@unittest.skipUnless(shutil.which("node"), "Offline replay needs Node")
class StudioRender(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.svg = Path(folder.name) / "base.svg"
        self.svg.write_text("""<svg xmlns="http://www.w3.org/2000/svg" width="120" height="60"
        viewBox="10 5 120 60"><defs><mask id="left" maskUnits="userSpaceOnUse"
        x="10" y="5" width="120" height="60"><rect x="10" y="5" width="60" height="60"
        fill="white"/></mask></defs>
        <rect x="10" y="5" width="120" height="60" fill="#404040"/>
        <g id="paint"><rect x="10" y="5" width="120" height="5" fill="#800000"/></g></svg>""")
        self.studio = create(self.svg, regions={"Left": "left", "Right": "!left"}, layers={"Paint": "paint"})
        self.base = render(self.svg)

    def output(self, index, *, settings=None, disabled=(), shapes=(), invert=False):
        data = self.studio.session()
        data["current"]["edits"][str(index)] = dict(settings=settings or {}, disabled=disabled,
                                                     shapes=shapes, invert=invert)
        path = self.svg.with_name("adjusted.svg")
        path.write_text(self.studio.render(data), encoding="utf-8")
        return render(path)

    def test_region_and_complement(self):
        for k, bounds in [(0, (0, 0, 120, 60)), (1, (0, 0, 60, 60)), (2, (60, 0, 60, 60))]:
            result = self.output(k, settings={"exposure": 1})
            self.assertEqual(difference_bounds(self.base, result), bounds)
            result = self.output(k, settings={"exposure": 1}, disabled=["exposure"])
            self.assertIsNone(difference_bounds(self.base, result))

    def test_layer_and_mask_combinations(self):
        dot = dict(tool="ellipse", op="add", points=[[40, 35], [60, 55]], alpha=1, feather=0, size=5)
        cut = {**dot, "tool": "brush", "op": "subtract", "points": [[35, 35], [45, 35]], "size": 10}
        settings = {"exposure": 1}
        result = self.output(1, settings=settings, shapes=[dot, cut])
        self.assertEqual(difference_bounds(self.base, result), (10, 10, 40, 40))
        self.assertEqual(result.getpixel((30, 30)), self.base.getpixel((30, 30)))
        inverted = self.output(1, settings=settings, shapes=[dot, cut], invert=True)
        self.assertEqual(inverted.getpixel((30, 30))[0], 128)
        self.assertEqual(inverted.getpixel((80, 30))[0], 64)
        result = self.output(3, shapes=[dot])
        self.assertEqual(difference_bounds(self.base, result), (0, 0, 120, 5))
        gradient = {**dot, "tool": "gradient", "points": [[10, 35], [130, 35]]}
        result = self.output(0, settings=settings, shapes=[gradient])
        samples = [result.getpixel((x, 30))[0] for x in (5, 60, 115)]
        self.assertGreater(samples[0], samples[1])
        self.assertGreater(samples[1], samples[2])

    def test_layer_mask_ignores_documentation_and_inherited_stroke(self):
        for comment in ("", '<!-- example: <g id="paint"> -->'):
            with self.subTest(comment=comment):
                self.svg.write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" width="100" height="60"
                    viewBox="0 0 100 60" stroke="black" stroke-width="10">
                    <rect stroke="none" width="100" height="60" fill="#eee"/>{comment}
                    <g id="paint"><rect stroke="none" width="100" height="60" fill="#888"/></g></svg>""")
                self.studio = create(self.svg, layers={"Paint": "paint"})
                cut = dict(tool="ellipse", op="subtract", points=[[50, 30], [60, 40]],
                           alpha=1, feather=0, size=10)
                result = self.output(1, shapes=[cut])
                self.assertEqual(difference_bounds(render(self.svg), result), (40, 20, 20, 20))

    def test_png_and_filter_chain(self):
        path = self.svg.with_suffix(".png")
        self.base.save(path)
        self.studio = create(path)
        self.assertIsNone(difference_bounds(self.base, self.output(0)))
        effects = dict(exposure=.5, contrast=8, saturation=-5, warmth=20, red=5, green=-4, blue=-5,
                       shadows=2, mids=4, lights=1, glow=10, grain=15, sharp=25, vignette=15)
        first = self.output(0, settings=effects)
        self.assertIsNotNone(difference_bounds(self.base, first))
        self.assertIsNone(difference_bounds(first, self.output(0, settings=effects)))
        self.assertIsNone(difference_bounds(self.base, self.output(0, settings=effects, disabled=list(effects))))

    def test_blurred_particles_respect_both_masks(self):
        self.studio = create(self.svg, particles={"Test": dict(mask="left", anchors=[(69, 34)])})
        settings = dict(strength=100, spread=8, radius=3, blur=2)
        visible = self.output(1, settings=settings)
        x, _, width, _ = difference_bounds(self.base, visible)
        self.assertLessEqual(x + width, 60)
        self.assertIsNone(difference_bounds(self.base, self.output(1, settings=settings, disabled=["strength"])))
        circle = dict(tool="ellipse", op="add", points=[[65, 35], [80, 45]], alpha=1, feather=0, size=1)
        clipped = self.output(1, settings=settings, shapes=[circle])
        self.assertEqual(difference_bounds(self.base, clipped), (40, 20, 20, 20))
        self.assertIsNone(difference_bounds(self.base, self.output(1)))
