"""Synthetic full-frame plates stand in for independent cleanup passes."""
import base64
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from PIL import Image, PngImagePlugin

from drawing import Drawing
from review import difference_bounds, render


class RasterLayers(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.doc = Drawing(80, 60)

    def plate(self, name, color, size=(80, 60)):
        path = self.root / (name + ".png")
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("parameters", "private test metadata")
        Image.new("RGBA", size, color).save(path, pnginfo=metadata)
        return path

    def test_nested_clips_and_reversible_selection(self):
        doc = self.doc
        background = doc.layer("background").as_editor_layer()
        background.rect(0, 0, 80, 60, fill="#123456")
        a, b, c = [doc.embed_raster(name, self.plate(name, color))
                   for name, color in zip("ABC", ("red", "green", "blue"))]
        # A is opaque. The silhouette must reveal the vector background.
        subject = doc.clip(doc.rect(10, 8, 60, 48), "subject").as_editor_layer()
        subject.place_raster(a)
        cloth = subject.clip(subject.rect(5, 20, 48, 24), "cloth").as_editor_layer()
        cloth.place_raster(b)
        cuff = cloth.clip(cloth.rect(40, 38, 13, 6), "cuff").as_editor_layer()
        cuff.place_raster(c)
        doc.layer("compare-B").as_editor_layer(visible=False).place_raster(b)
        for path in self.root.glob("*.png"):
            path.unlink()
        svg = self.root / "working.svg"
        self.assertEqual(doc.save(svg), [])
        tree = ET.parse(svg)
        images = tree.findall(".//{*}image")
        self.assertEqual(len(images), 3)
        for image in images:
            href = image.get("{http://www.w3.org/1999/xlink}href")
            with Image.open(BytesIO(base64.b64decode(href.split(",")[1]))) as embedded:
                self.assertNotIn("parameters", embedded.info)
        final = render(svg)
        self.assertEqual(final.getpixel((8, 25)), (18, 52, 86, 255))
        self.assertEqual(final.getpixel((20, 15)), (255, 0, 0, 255))
        self.assertEqual(final.getpixel((12, 24)), (0, 128, 0, 255))
        self.assertEqual(final.getpixel((46, 41)), (0, 0, 255, 255))
        cuff.set_visible(False)
        doc.save(svg)
        self.assertEqual(difference_bounds(final, render(svg)), (40, 38, 13, 6))
        cuff.set_visible(True)
        doc.save(svg)
        self.assertIsNone(difference_bounds(final, render(svg)))

    def test_shared_source_in_disjoint_clips(self):
        plate = self.doc.embed_raster("same", self.plate("tint", (255, 0, 0, 128)))
        for name, x in [("left", 5), ("right", 60)]:
            region = self.doc.clip(self.doc.rect(x, 10, 12, 30), name)
            region.place_raster(plate)
        svg = self.root / "reused.svg"
        self.doc.save(svg)
        self.assertEqual(svg.read_text().count("data:image/png;base64,"), 1)
        output = render(svg)
        for x in (10, 65):
            self.assertEqual(output.getpixel((x, 20)), (255, 0, 0, 128))
        self.assertEqual(output.getpixel((40, 20))[-1], 0)

    def test_rejects_invalid_sources(self):
        doc = self.doc
        with self.assertRaisesRegex(ValueError, "matching"):
            doc.embed_raster("bad", self.plate("wrong", "white", (60, 80)))
        self.assertEqual(len(doc.defs), 0)
        source = doc.embed_raster("plate", self.plate("ok", "white"))
        with self.assertRaisesRegex(ValueError, "this drawing"):
            Drawing(80, 60).place_raster(source)
        doc.place_raster(source)
        source.set("xlink:href", "external.png")
        with self.assertRaisesRegex(ValueError, "embedded PNG"):
            doc.validate()
