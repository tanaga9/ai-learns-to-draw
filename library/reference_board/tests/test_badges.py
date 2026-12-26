import unittest

from library.reference_board.badges import badge_overlaps, badge_tray


class BadgeTests(unittest.TestCase):
    def test_independent_shapes_and_labels(self):
        shapes = badge_tray("draft", 10, 15, labels=("採用", "保留", "見送り"))
        self.assertEqual(len({s["id"] for s in shapes}), 15)
        self.assertEqual([s["props"]["richText"]["content"][0]["content"][0]["text"]
                          for s in shapes if s["type"] == "text"], ["採用", "保留", "見送り"])
        markers = [s for s in shapes if s["type"] == "geo"]
        self.assertEqual([s["props"]["color"] for s in markers],
                         ["green"] * 6 + ["orange"] * 3 + ["red"] * 3)
        self.assertTrue(all(not s["isLocked"] and "parentId" not in s for s in markers))
        self.assertTrue(all(a["x"] + a["props"]["w"] < b["x"] for a, b in zip(shapes, shapes[1:])))
        self.assertEqual(len(badge_tray("second", 0, 0, counts=(2, 1, 1))), 7)
        with self.assertRaises(ValueError):
            badge_tray("invalid", 0, 0, counts=(1, -1, 2))

    def test_repeated_page_cannot_replace_missing_shapes(self):
        image = dict(id="image", type="image", bounds=dict(x=0, y=0, w=100, h=100))
        page = dict(coordinateSpace="page", revision="v2", currentPageId="p", offset=0,
                    nextOffset=None, total=2, shapes=[image, image])
        with self.assertRaises(ValueError):
            badge_overlaps(page)

    def test_preserve_ambiguous_conflicting_and_unused_marks(self):
        def item(key, x, symbol=None):
            return dict(id=key, type="geo" if symbol else "image", text=symbol,
                        props={"geo": "ellipse"}, bounds=dict(x=x, y=0, w=42 if symbol else 100, h=100))

        shapes = [item("a", 0), item("b", 100), item("one", 10, "✓"), item("two", 75, "?"),
                  item("three", 20, "×"), item("spare", 200, "✓"), item("unrelated", 10, "1")]
        page = dict(coordinateSpace="page", revision="v2", currentPageId="p", offset=0,
                    nextOffset=None, total=len(shapes), shapes=shapes)
        result = badge_overlaps(page)
        self.assertEqual((result["revision"], result["page"]), ("v2", "p"))
        self.assertEqual([(m["symbol"], m["images"]) for m in result["marks"]],
                         [("✓", ["a"]), ("?", ["a", "b"]), ("×", ["a"]), ("✓", [])])
        for change in (dict(offset=1), dict(nextOffset=7), dict(total=8), dict(coordinateSpace="local")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                badge_overlaps({**page, **change})
