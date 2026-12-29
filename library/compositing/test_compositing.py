from io import BytesIO
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from . import changed, edit_mask, planes, render, restore, save_restored, save_scene, still, verify


class CompositingTests(unittest.TestCase):
    def setUp(self):
        self.size = (8, 6)
        self.guide = Image.new("RGBA", self.size, (10, 20, 30, 0))
        self.raw = Image.new("RGBA", self.size, (10, 20, 50, 0))
        self.mask = Image.new("L", self.size)
        self.mask.paste(255, (3, 1, 6, 4))

    def test_exact_roundtrip_including_invisible_rgb_and_alpha(self):
        with TemporaryDirectory() as temp:
            out = Path(temp) / "output"
            report = save_restored(out, self.guide, self.raw, self.mask)
            self.assertEqual(report, dict(protected=39, raw_drift=39, protected_drift=0, editable_drift=0))
            with self.assertRaises(FileExistsError):
                save_restored(out, self.guide, self.raw, self.mask)
            result = still(out / "protected.png")
            result.putpixel((0, 0), (10, 20, 30, 1))
            result.putpixel((4, 2), (10, 20, 30, 0))
            checks = verify(self.guide, self.raw, self.mask, result)
            self.assertEqual((checks["protected_drift"], checks["editable_drift"]), (1, 1))

    def test_grow_shrink_and_protect(self):
        area = edit_mask(self.mask, grow=-1)
        self.assertEqual(area.getbbox(), (4, 2, 5, 3))
        area.putpixel((4, 2), 1)
        self.assertEqual(edit_mask(area, grow=1).tobytes(), self.mask.tobytes())
        larger = edit_mask(self.mask, grow=1, protect=self.mask)
        self.assertEqual(larger.histogram()[255], 16)
        self.assertEqual(larger.getpixel((3, 1)), 0)
        with self.assertRaises(ValueError):
            edit_mask(self.mask, protect=self.mask)

    def test_reject_soft_or_misaligned_stencil(self):
        self.mask.putpixel((0, 0), 1)
        for bad in (self.mask, self.mask.convert("RGB"), self.mask.crop((0, 0, 4, 3))):
            with self.assertRaises(ValueError):
                restore(self.guide, self.raw, bad)

    def test_split_keeps_edges_and_clips_shadow(self):
        background = Image.new("RGB", self.size, "white")
        lead = Image.new("RGBA", self.size, "red")
        lead.putpixel((0, 0), (0, 0, 0, 0))
        addition = Image.new("RGBA", self.size, (0, 0, 255, 128))
        shadow = Image.new("RGBA", self.size, (0, 0, 0, 128))
        layers = planes(background, lead, addition, self.mask, shadow)
        self.assertEqual(layers["shadow"].getpixel((0, 0))[3], 0)
        self.assertEqual(render(layers).getpixel((0, 0)), (127, 127, 255, 255))
        self.assertEqual(render(layers).getpixel((1, 1)), (127, 0, 0, 255))
        self.assertEqual(render(layers).getpixel((4, 2)), (63, 0, 128, 255))
        self.assertEqual(render(layers, visible=False).getpixel((4, 2)), (255, 0, 0, 255))
        self.assertEqual(shadow.getpixel((0, 0))[3], 128)

    def test_shadow_changes_colour_without_changing_coverage(self):
        clear = Image.new("RGBA", self.size)
        lead = Image.new("RGBA", self.size, "red")
        for x, coverage in enumerate((0, 1, 64, 127, 128, 192, 254, 255)):
            lead.putpixel((x, 0), (255, 0, 0, coverage))
        for opacity in (0, 128, 255):
            shadow = Image.new("RGBA", self.size, (0, 0, 0, opacity))
            layers = planes(clear, lead, clear, self.mask, shadow)
            result = render(layers)
            self.assertEqual(result.getchannel("A").tobytes(), lead.getchannel("A").tobytes())
            self.assertEqual(result.getpixel((4, 0)), (255 - opacity, 0, 0, 128))
            self.assertEqual(render(layers, visible=False).getpixel((4, 0)), (255, 0, 0, 128))
        white = Image.new("RGB", self.size, "white")
        layers = planes(white, lead, clear, self.mask, shadow)
        self.assertEqual(render(layers).getpixel((4, 0)), (127, 127, 127, 255))
        rear = Image.new("RGBA", self.size, "blue")
        layers = planes(clear, lead, rear, self.mask, shadow)
        self.assertEqual(render(layers).getpixel((4, 0)), (0, 0, 127, 255))

    @unittest.skipUnless(shutil.which("rsvg-convert"), "needs librsvg")
    def test_svg_and_png_keep_translucent_lead_when_toggling_shadow(self):
        clear = Image.new("RGBA", self.size)
        lead = Image.new("RGBA", self.size, (255, 0, 0, 128))
        shadow = Image.new("RGBA", self.size, "black")
        with TemporaryDirectory() as temp:
            out = Path(temp) / "test"
            save_scene(out, planes(clear, lead, clear, self.mask, shadow))
            source = (out / "layers.svg").read_text()
            for display, name, expected in (("inline", "scene", (0, 0, 0, 128)),
                                            ("none", "without", (255, 0, 0, 128))):
                svg = source.replace("display: inline", "display: " + display)
                data = subprocess.check_output(["rsvg-convert"], input=svg.encode())
                self.assertEqual(still(BytesIO(data)).getpixel((4, 2)), expected)
                self.assertEqual(still(out / (name + ".png")).getpixel((4, 2)), expected)

    @unittest.skipUnless(shutil.which("rsvg-convert"), "needs librsvg")
    def test_example_svg_hides_every_part(self):
        from .demo import example
        with TemporaryDirectory() as temp:
            root = Path(temp) / "example"
            self.assertEqual(example(root)["groups"]["lighting"], ["cool shadows"])
            folder = root / "assembly"
            source = (folder / "layers.svg").read_text()
            states = []
            for display, name in (("inline", "scene"), ("none", "without")):
                svg = source.replace("display: inline", "display: " + display)
                data = subprocess.check_output(["rsvg-convert"], input=svg.encode())
                frame = still(BytesIO(data))
                states.append(frame)
                # The two renderers round premultiplied alpha differently.
                target = still(folder / (name + ".png")).convert("RGB")
                from PIL import ImageChops
                diff = ImageChops.difference(target, frame.convert("RGB"))
                self.assertLessEqual(max(high for _, high in diff.getextrema()), 2)
            self.assertIsNotNone(changed(*states).getbbox())
