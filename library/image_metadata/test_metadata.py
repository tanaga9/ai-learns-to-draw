from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image, PngImagePlugin

from . import inspect, parse
from .batch import compare_folder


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

    def write_image(self, name, text):
        meta = PngImagePlugin.PngInfo()
        meta.add_text("parameters", text)
        self.im.save(self.root / name, pnginfo=meta)

    def test_duplicate_settings_must_agree(self):
        same = self.text + ', Seed :  0, Model: demo, Note: "blue, Seed: 9", Map: {Model: other}'
        self.assertEqual(parse(same)["settings"]["Seed"], "0")
        self.assertEqual(parse(same)["settings"]["Model"], "demo")
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            parse(self.text + ", Seed: 1, Seed: 0")

    def test_conflicts_never_enter_groups_or_seed_pairs(self):
        self.write_image("a.png", self.text.replace("Seed: 0", "Seed: 2, Seed: 0"))
        self.write_image("b.png", self.text.replace("Model: demo", "Model: other, Model: demo"))
        self.write_image("c.png", self.text + ", Seed: 1, Model: other, Seed: 2")
        report = compare_folder(self.root)
        self.assertEqual(report["groups"], [])
        self.assertIsNone(report["baseline"])
        self.assertEqual([r["conflicting_keys"] for r in report["ungrouped"]],
                         [["Seed"], ["Model"], ["Model", "Seed"]])
        for item in report["ungrouped"]:
            self.assertEqual(item["reason"], "conflicting_settings")
            record = inspect(self.root / item["file"])
            self.assertIsNone(record["fields"])
            self.assertEqual(item["sha256"], record["sha256"])
        self.write_image("d.png", self.text + ", Seed: 0")
        self.write_image("e.png", self.text.replace("swan", "lake"))
        report = compare_folder(self.root)
        self.assertEqual(report["baseline"], "d.png")
        first, second = report["groups"]
        self.assertEqual([f["file"] for f in first["files"]], ["d.png"])
        self.assertEqual(second["shared_unique_seeds"], [0])
        with self.assertRaisesRegex(ValueError, "conflicting"):
            compare_folder(self.root, "a.png")

    def test_groups_without_guessing_matches(self):
        for name, seed in (("a", 0), ("b", 7), ("c", 7), ("d", -1)):
            self.write_image(name + ".png", self.text.replace("Seed: 0", f"Seed: {seed}"))
        other = self.text.replace("swan", "lake").replace("text", "letters") + ", Other key: yes"
        self.write_image("e.PNG", other)
        self.write_image("f.png", other.replace("Seed: 0", "Seed: 7"))
        self.write_image("g.png", other.replace("Seed: 0, ", ""))
        report = compare_folder(self.root, "e.PNG")
        self.assertEqual(report["baseline_group"], 2)
        a, b = report["groups"]
        self.assertEqual(a["shared_unique_seeds"], [0])
        self.assertEqual(a["repeated_seeds"], [dict(seed=7, files=["b.png", "c.png"])])
        self.assertEqual((a["unknown_seed_count"], b["unknown_seed_count"]), (1, 1))
        self.assertEqual(a["changes"]["settings"], {"Other key": {"before": "yes", "after": None}})
        self.assertIn("+swan, cool rim", a["changes"]["prompt"])
        self.assertIn("+text", a["changes"]["negative_prompt"])
        self.assertNotIn("Seed", b["fields"]["settings"])
        self.assertEqual(b["files"][0]["sha256"], inspect(self.root / "e.PNG")["sha256"])

    def test_batch_keeps_missing_and_broken_records_separate(self):
        self.im.save(self.root / "blank.jpg")
        (self.root / "bad.png").write_bytes(b"bad")
        (self.root / "notes.txt").touch()
        report = compare_folder(self.root)
        self.assertIsNone(report["baseline"])
        self.assertEqual(report["groups"], [])
        self.assertEqual([r["reason"] for r in report["ungrouped"]], ["unreadable", "no_record"])
        with self.assertRaises(ValueError):
            compare_folder(self.root, "blank.jpg")
