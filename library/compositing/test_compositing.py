from io import BytesIO
import json
from pathlib import Path
import shutil
from struct import pack
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zlib import compress, crc32

from PIL import Image

from . import changed, edit_mask, planes, render, restore, save_restored, save_scene, still, verify
from .details import detail_masks, protection_mask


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

    def test_reject_high_depth_before_blending_or_comparing(self):
        base = Image.new("L", self.size, 255)
        for value in (256, 4096, 65535):
            high = Image.new("I;16", self.size, value)
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "8-bit"):
                changed(high, base)
            for weights in (None, Image.new("L", self.size, 128)):
                for guide, raw in ((high, base), (base, high)):
                    with self.assertRaisesRegex(ValueError, "8-bit"):
                        restore(guide, raw, self.mask, protection=weights)
                    with self.assertRaisesRegex(ValueError, "8-bit"):
                        verify(guide, raw, self.mask, base, protection=weights)
                with self.assertRaisesRegex(ValueError, "8-bit"):
                    verify(base, base, self.mask, high, protection=weights)

    def test_reject_16_bit_png_before_pillow_reduces_colour_depth(self):
        def chunk(name, data):
            return pack(">I", len(data)) + name + data + pack(">I", crc32(name + data))

        for colour_type, channels in ((0, 1), (2, 3), (4, 2), (6, 4)):
            header = pack(">IIBBBBB", 1, 1, 16, colour_type, 0, 0, 0)
            scanline = b"\0" + b"\x12\x34" * channels
            data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                    + chunk(b"IDAT", compress(scanline)) + chunk(b"IEND", b""))
            with self.subTest(colour_type=colour_type), self.assertRaisesRegex(ValueError, "8-bit"):
                still(BytesIO(data))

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


class DetailTests(unittest.TestCase):
    def setUp(self):
        self.area = Image.new("L", (13, 9))
        self.area.paste(255, (1, 1, 12, 8))
        self.guide = Image.new("L", self.area.size, 100)
        self.guide.putpixel((3, 4), 200)
        self.guide.putpixel((9, 4), 0)
        self.guide.putpixel((0, 0), 255)
        self.raw = Image.new("L", self.area.size, 0)

    def test_detectors_and_area(self):
        layers = detail_masks(self.guide, self.area, peaks=100, texture=50, edges=100)
        self.assertEqual(layers["peaks"].getbbox(), (3, 4, 4, 5))
        self.assertEqual(layers["texture"].histogram()[255], 2)
        self.assertEqual(layers["edges"].getpixel((8, 4)), 255)
        self.assertEqual(layers["edges"].getpixel((7, 4)), 0)
        for mask in layers.values():
            self.assertEqual(mask.getpixel((0, 0)), 0)
        wide = detail_masks(self.guide, self.area, edges=100, radius=2)
        self.assertEqual(wide["edges"].getpixel((7, 4)), 255)
        self.assertIsNone(detail_masks(self.guide, self.area, peaks=101)["peaks"].getbbox())

    def test_union_halo_and_manual_locks(self):
        layers = detail_masks(self.guide, self.area, peaks=100, texture=50)
        hard = protection_mask(self.area, layers.values(), blur=1)
        self.assertEqual(hard.getpixel((3, 4)), 255)
        self.assertEqual(hard.getpixel((9, 4)), 255)
        self.assertGreater(hard.getpixel((4, 4)), 0)
        self.assertEqual(hard.getpixel((0, 4)), 0)
        soft = protection_mask(self.area, layers.values(), strength=0.5, protect=layers["peaks"])
        self.assertEqual(soft.getpixel((3, 4)), 255)
        self.assertEqual(soft.getpixel((9, 4)), 128)
        manual = protection_mask(self.area, layers.values(), strength=0, protect=layers["peaks"])
        self.assertEqual(manual.tobytes(), layers["peaks"].tobytes())

    def test_pixel_contract_and_tampering(self):
        weights = Image.new("L", self.area.size)
        weights.putpixel((3, 4), 255)
        weights.putpixel((4, 4), 128)
        weights.putpixel((0, 0), 128)
        output = restore(self.guide, self.raw, self.area, protection=weights)
        self.assertEqual([output.getpixel(p)[0] for p in [(0, 0), (3, 4), (4, 4), (5, 4)]],
                         [255, 200, 50, 0])
        for pixel in [(0, 0), (3, 4), (4, 4), (5, 4)]:
            output.putpixel(pixel, (*output.getpixel(pixel)[:3], 254))
        report = verify(self.guide, self.raw, self.area, output, protection=weights)
        self.assertEqual(report, dict(protected=41, locked_inside=1, raw_drift=41, blended=1,
                                      protected_drift=2, blended_drift=1, editable_drift=1))

    def test_no_wraparound_or_false_peaks_on_step(self):
        guide = Image.new("L", self.area.size)
        guide.paste(255, (0, 0, 6, 9))
        area = Image.new("L", self.area.size, 255)
        area.putpixel((12, 0), 0)
        layers = detail_masks(guide, area, peaks=5, edges=5)
        self.assertIsNone(layers["peaks"].getbbox())
        self.assertEqual(layers["edges"].getbbox(), (5, 0, 7, 9))

    def test_reject_invalid_settings_masks_and_transparent_blends(self):
        for args in ({}, dict(peaks=0), dict(edges=256), dict(texture=0.5), dict(peaks=1, radius=5)):
            with self.assertRaises(ValueError):
                detail_masks(self.guide, self.area, **args)
        for args in (dict(blur=-1), dict(strength=float("nan")), dict(strength=1.1),
                     dict(protect=self.guide)):
            with self.assertRaises(ValueError):
                protection_mask(self.area, [], **args)
        transparent = Image.new("RGBA", self.area.size)
        with self.assertRaises(ValueError):
            detail_masks(transparent, self.area, texture=1)
        for bad in (self.area.convert("RGB"), self.area.crop((1, 1, 5, 5)), self.guide):
            with self.assertRaises(ValueError):
                restore(transparent, self.raw, self.area, protection=bad)
        output = restore(transparent, self.raw, self.area, protection=self.area)
        self.assertIsNone(changed(output, transparent).getbbox())

    def test_cli_generate_restore_and_verify(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for name, image in (("guide", self.guide), ("area", self.area), ("raw", self.raw)):
                image.save(root / f"{name}.png")
            cmd = [sys.executable, "-B", "-m", "library.compositing"]
            shared = [root / "guide.png", root / "raw.png", root / "area.png"]
            make = cmd + ["details", shared[0], shared[2], root / "layers", "--peaks", "60",
                          "--strength", "0.5"]
            subprocess.check_output(make)
            self.assertTrue((root / "layers/peaks.png").is_file())
            self.assertEqual(json.loads((root / "layers/details.json").read_text())["partial"], 1)
            self.assertNotEqual(subprocess.run(make, capture_output=True).returncode, 0)
            weights = ["--protection", root / "layers/protection.png"]
            subprocess.check_output(cmd + ["restore", *shared, root / "edit", *weights])
            exported = root / "edit/protected.png"
            check = cmd + ["verify", *shared, exported, *weights]
            self.assertEqual(json.loads(subprocess.check_output(check))["blended_drift"], 0)
            tampered = still(exported)
            tampered.putpixel((3, 4), (0, 0, 0, 255))
            tampered.save(exported)
            result = subprocess.run(check, capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["blended_drift"], 1)
