"""Registration checks for body, head and Scene Builder anchors."""

import json
import tempfile
import unittest
from pathlib import Path

from drawing import Drawing
from drawing.anchors import Frame, load_landmarks


class AnchorTests(unittest.TestCase):
    def test_body_axis(self):
        arm = Frame((70, 10), (40, 50))
        self.assertEqual(arm.scale, 50)
        self.assertEqual(arm.point(0), (70, 10))
        self.assertEqual(arm.point(1), (40, 50))
        self.assertEqual(arm.point(0.5, 0.1), (51, 27))
        self.assertEqual(Frame(arm.end, arm.origin).point(0.5, -0.1), (51, 27))

    def test_head_roll(self):
        head = Frame.head([12, 20], [28, 32])
        self.assertEqual(head.point(-1), (12, 20))
        self.assertEqual(head.point(1), (28, 32))
        self.assertEqual(head.point(0, 1), (14, 34))
        self.assertEqual(head.scale, 10)

    def test_invalid_frames(self):
        for end in ((0, 0), (0, float("inf")), ("1", 5), [2], None):
            with self.subTest(end=end), self.assertRaises(ValueError):
                Frame((0, 0), end)
        with self.assertRaises(ValueError):
            Frame.head((5, 2), (3, 2))
        with self.assertRaises(ValueError):
            Frame((0, 0), (5, 0)).point(float("nan"))

    def test_scene_builder(self):
        doc = Drawing(120, 80)
        points = {
            state: {"xy": [24, 36], "state": state}
            for state in ("clear", "unchecked", "occluded", "outside")
        }
        data = dict(size=[120, 80], camera="front", pose="reach", points=points)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "landmarks.json"

            def read(**options):
                path.write_text(json.dumps(data), encoding="utf-8")
                view = dict(camera="front", pose="reach")
                return load_landmarks(doc, path, **{**view, **options})

            self.assertEqual(read(), {"clear": (24, 36)})
            self.assertEqual(read(unchecked=["unchecked"])["unchecked"], (24, 36))
            for key in ("occluded", "outside", "missing"):
                with self.subTest(key=key), self.assertRaises(ValueError):
                    read(unchecked=[key])
            for options in (dict(camera="side"), dict(pose="rest"), dict(unchecked="unchecked")):
                with self.assertRaises(ValueError):
                    read(**options)
            for xy in ([121, 5], [5, -1], [0, None]):
                points["clear"]["xy"] = xy
                with self.assertRaises(ValueError):
                    read()
            points["clear"]["xy"] = [24, 36]
            data["size"] = [60, 40]
            with self.assertRaisesRegex(ValueError, "size"):
                read()
