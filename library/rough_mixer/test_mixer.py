"""Exercise the offline 04–05 transfer without project artwork."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from PIL.PngImagePlugin import PngInfo

from library.forge_neo.images import inspect_image
from library.rough_mixer.build import fit_guide, prepare, read_selection, render


class MixerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "round"
        self.sources = [self.root / f"{k}.png" for k in "abc"]
        for file, colour in zip(self.sources, ("#ff0000", "#00ff00", "#0000ff")):
            Image.new("RGB", (12, 16), colour).save(file)
        self.page = self.folder / "index.html"
        self.output = self.folder / "guide.png"
        self.settings = json.loads(subprocess.check_output(
            ["node", "-e", "console.log(JSON.stringify(require('./engine.cjs').initial()))"],
            cwd=Path(__file__).parent,
        ))

    def start(self, **kwargs):
        self.tag = prepare(self.folder, self.sources, launch=False, **kwargs)

    def replay(self):
        render(self.page, self.output, {"revision": self.tag, "settings": self.settings},
               sources=self.sources)

    @patch("library.rough_mixer.build.webbrowser.open", return_value=True)
    def test_opens_new_round_once_with_mean(self, browser):
        prepare(self.folder, self.sources, title="</script> <example>")
        browser.assert_called_once_with(self.page.resolve().as_uri(), new=2)
        self.assertNotIn("</script> <example>", self.page.read_text())
        with Image.open(self.folder / "mean.png") as img:
            self.assertEqual(img.getpixel((0, 0)), (85, 85, 85))
        with self.assertRaises(FileExistsError):
            prepare(self.folder, self.sources)
        self.assertEqual(browser.call_count, 1)

    def test_selected_weights_and_no_overwrite(self):
        self.start()
        self.settings["weights"] = [.5, .3, .2]
        self.replay()
        with Image.open(self.output) as img:
            self.assertEqual(img.getpixel((0, 0)), (128, 77, 51))
        with self.assertRaises(FileExistsError):
            self.replay()

    def test_reject_changed_sources_stale_settings_and_invalid_values(self):
        self.start()
        self.sources.reverse()
        with self.assertRaisesRegex(ValueError, "Rough changed"):
            self.replay()
        self.sources.reverse()
        self.settings["ev"] = -9
        with self.assertRaisesRegex(ValueError, "Invalid setting ev"):
            self.replay()
        self.settings["ev"] = 0
        self.tag = "previous"
        with self.assertRaisesRegex(ValueError, "revision mismatch"):
            self.replay()
        self.assertFalse(self.output.exists())

    def test_mattes_and_lighting(self):
        matte = Image.new("L", (12, 16), 0)
        matte.paste(255, (0, 0, 6, 16))
        self.start(mattes=[matte] * 3)
        self.settings.update(ev=-1, p0=90, shadow=60, bounce=50)
        self.replay()
        with Image.open(self.output) as img:
            left = img.getpixel((2, 5))
            self.assertGreater(left[2], left[0])
            self.assertNotEqual(left, img.getpixel((10, 5)))

    def test_reject_incomplete_or_mismatched_round(self):
        for paths in [self.sources[:2], self.sources]:
            Image.new("RGB", (1, 1)).save(self.sources[-1])
            with self.assertRaises(ValueError):
                prepare(self.folder, paths, launch=False)
        self.assertFalse(self.page.exists())

    def test_empty_selection_never_falls_back_to_mean(self):
        path = self.root / "settings.json"
        for body in ("null", "{}", "[]", '{"settings":null}'):
            with self.subTest(body=body), self.assertRaises(ValueError):
                path.write_text(body)
                read_selection(path)

    def test_settings_png_round_trip_and_pixel_verification(self):
        self.start()
        self.settings["weights"] = [.5, .3, .2]
        metadata = PngInfo()
        metadata.add_text("RoughMixer", json.dumps({"revision": self.tag, "settings": self.settings}))
        preview = self.root / "candidate.png"
        photo = Image.new("RGB", (12, 16), (128, 77, 51))
        photo.save(preview, pnginfo=metadata)
        choice = read_selection(preview)
        render(self.page, self.output, choice, sources=self.sources, preview=preview)
        with Image.open(self.output) as image:
            self.assertFalse(image.text)
        render(self.page, self.output, choice, sources=self.sources, preview=preview, verify=True)
        with self.assertRaisesRegex(ValueError, "remove mixer settings"):
            render(self.page, preview, choice, sources=self.sources, verify=True)
        with self.assertRaisesRegex(ValueError, "Pixel mismatch"):
            render(self.page, self.output, sources=self.sources, verify=True)
        photo.putpixel((2, 3), (128, 77, 50))
        photo.save(preview, pnginfo=metadata)
        another = self.root / "other.png"
        with self.assertRaisesRegex(ValueError, "Pixel mismatch"):
            render(self.page, another, choice, sources=self.sources, preview=preview)
        self.assertFalse(another.exists())

    def test_verify_mean_rechecks_sources_and_does_not_overwrite(self):
        self.start()
        mean = self.folder / "mean.png"
        original = mean.read_bytes()
        render(self.page, mean, sources=self.sources, verify=True)
        self.sources.reverse()
        with self.assertRaisesRegex(ValueError, "Rough changed"):
            render(self.page, mean, sources=self.sources, verify=True)
        self.assertEqual(original, mean.read_bytes())

    def test_reject_metadata_in_pixel_identical_guides(self):
        self.start()
        exif = Image.Exif()
        exif[315] = "local artist"
        text = PngInfo()
        text.add_text("Comment", "local note")
        text.add_itxt("Description", "作業用")
        private = PngInfo()
        private.add(b"prIv", b"local data", after_idat=True)
        for options in (dict(exif=exif), dict(pnginfo=text), dict(pnginfo=private)):
            with self.subTest(options=options):
                with Image.open(self.folder / "mean.png") as mean:
                    mean.save(self.output, **options)
                with self.assertRaisesRegex(ValueError, "metadata"):
                    render(self.page, self.output, sources=self.sources, verify=True)
        self.output.write_bytes((self.folder / "mean.png").read_bytes() + b"local note")
        with self.assertRaisesRegex(ValueError, "metadata"):
            render(self.page, self.output, sources=self.sources, verify=True)

    def test_fit_for_backend_from_large_master(self):
        self.folder.mkdir()
        master = Image.new("RGB", (1800, 2400), "navy")
        master.save(self.output)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            inspect_image(self.output.read_bytes())
        target = self.folder / "fit.png"
        fit_guide(master, (768, 1024)).save(target)
        self.assertEqual(inspect_image(target.read_bytes()), ((768, 1024), "png"))
        for invalid in [(0, 16), (12, -1), (1801, 2400)]:
            with self.subTest(size=invalid), self.assertRaisesRegex(ValueError, "dimensions"):
                fit_guide(master, invalid)

    def test_fit_checks_master_and_derivative_separately(self):
        self.start()
        self.settings["weights"] = [.5, .3, .2]
        self.replay()
        choice = {"revision": self.tag, "settings": self.settings}
        target = self.folder / "fit.png"
        options = dict(sources=self.sources, master=self.output, size=(8, 14))
        for missing in ("master", "size", "sources"):
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                render(self.page, target, choice, **{**options, missing: None})
        render(self.page, target, choice, **options)
        original = target.read_bytes()
        render(self.page, target, choice, verify=True, **options)
        self.assertEqual(original, target.read_bytes())
        with self.assertRaises(FileExistsError):
            render(self.page, target, choice, **options)
        with self.assertRaisesRegex(ValueError, "Pixel mismatch"):
            render(self.page, target, choice, sources=self.sources, verify=True)
        with Image.open(target) as img:
            self.assertEqual(img.size, (8, 14))
            self.assertEqual(img.getpixel((0, 0)), (128, 77, 51))
            self.assertFalse(img.info)
            altered = img.copy()
        altered.putpixel((0, 0), (0, 0, 0))
        altered.save(target)
        with self.assertRaisesRegex(ValueError, "Pixel mismatch"):
            render(self.page, target, choice, verify=True, **options)
        target.write_bytes(original)
        with Image.open(target) as image:
            metadata = PngInfo()
            metadata.add_text("Comment", "local note")
            image.copy().save(target, pnginfo=metadata)
        with self.assertRaisesRegex(ValueError, "metadata"):
            render(self.page, target, choice, verify=True, **options)
        target.write_bytes(original)
        Image.new("RGB", (12, 16), "black").save(self.output)
        with self.assertRaisesRegex(ValueError, "Pixel mismatch"):
            render(self.page, target, choice, verify=True, **options)

    def test_fit_cli_preserves_frame_and_repeats_edges(self):
        vertical = Image.linear_gradient("L")
        horizontal = vertical.transpose(Image.Transpose.TRANSPOSE)
        gradient = Image.merge("RGB", (vertical, horizontal, vertical)).resize((12, 16))
        for source in self.sources:
            gradient.save(source)
        self.start()
        master = self.folder / "mean.png"
        for size, content, offset in [((8, 14), (8, 11), (0, 1)), ((9, 8), (6, 8), (1, 0))]:
            target = self.folder / f"fit-{size[0]}.png"
            cli = [sys.executable, "-B", "-m", "library.rough_mixer"]
            args = ["--mean", "--sources", *self.sources, "--size", *map(str, size)]
            subprocess.check_output([*cli, "fit", self.page, master, target, *args])
            subprocess.check_output([*cli, "verify", self.page, target, "--master", master, *args])
            expected = gradient.resize(content, Image.Resampling.LANCZOS)
            with Image.open(target) as actual:
                self.assertEqual(actual.size, size)
                for y in range(size[1]):
                    for x in range(size[0]):
                        u = max(0, min(x - offset[0], content[0] - 1))
                        v = max(0, min(y - offset[1], content[1] - 1))
                        self.assertEqual(actual.getpixel((x, y)), expected.getpixel((u, v)))

    def test_failed_render_does_not_block_retry(self):
        with patch("library.rough_mixer.build.render", side_effect=OSError("renderer missing")):
            with self.assertRaises(OSError):
                self.start()
        self.assertFalse(self.page.exists())
        self.start()
        self.assertTrue(self.page.exists())
