"""A rotated SVG group must agree with coordinates used outside the group."""

import tempfile
import unittest
from pathlib import Path

from drawing import Drawing
from drawing.anchors import Frame
from review import render


class RenderAnchors(unittest.TestCase):
    def test_group_matches_canvas_points(self):
        doc = Drawing(200, 160)
        head = Frame.head((20, 30), (100, 90))
        arm = Frame((160, 40), (100, 120))
        for name, frame in (("head", head), ("arm", arm)):
            layer = frame.layer(doc, name)
            layer.circle(0.4, 0.2, 0.08, fill="#206080")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "frames.svg"
            self.assertEqual(doc.save(path), [])
            image = render(path)
            for frame in (head, arm):
                center = tuple(round(v) for v in frame.point(0.4, 0.2))
                self.assertEqual(image.getpixel(center), (32, 96, 128, 255))
                self.assertEqual(image.getpixel(frame.origin)[3], 0)
