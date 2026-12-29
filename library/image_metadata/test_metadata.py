from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, PngImagePlugin

from . import inspect, parse


class MetadataTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.im = Image.new("RGB", (16, 16))
        self.text = ('swan, cool rim\n<lora:ink:0.2>\nNegative prompt: text\nwatermark\n'
                     'Steps: 3, Seed: 0, Model: demo, Lora hashes: "ink: 01234567, pen: 12345678", '
                     'Other: {"a": 1, "b": 2}')

    def test_png_roles_and_quoted_settings(self):
        meta = PngImagePlugin.PngInfo()
        meta.add_text("parameters", self.text)
        p = self.root / "still.png"
        self.im.save(p, pnginfo=meta)
        record = inspect(p, {"lighting": ["cool rim"]})
        self.assertEqual(record["generation"], {"Steps": "3", "Seed": "0", "Other": '{"a": 1, "b": 2}'})
        self.assertEqual(record["model"]["Lora hashes"], '"ink: 01234567, pen: 12345678"')
        self.assertEqual(record["fields"]["negative_prompt"], "text\nwatermark")
        self.assertEqual(record["groups"]["character"], [])
        self.assertEqual(record["adapters"], ["<lora:ink:0.2>"])
        for invalid in ({"unknown": []}, {"style": ["absent"]}):
            with self.assertRaises(ValueError):
                inspect(p, invalid)

    def test_exif_variants(self):
        for suffix in ("webp", "jpg"):
            for encoding in ("utf-16-be", "utf-16-le", "utf-16", "ascii"):
                p = self.root / ("source." + suffix)
                prefix = b"ASCII\0\0\0" if encoding == "ascii" else b"UNICODE\0"
                exif = Image.Exif()
                exif[34665] = {37510: prefix + self.text.encode(encoding)}
                self.im.save(p, exif=exif)
                self.assertEqual(inspect(p)["fields"], parse(self.text))

    def test_absent_record_stays_unknown(self):
        p = self.root / "still.png"
        self.im.save(p)
        self.assertFalse(inspect(p)["found"])
        self.assertIsNone(parse("a plain image description"))
