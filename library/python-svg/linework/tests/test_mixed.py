import unittest
from xml.etree import ElementTree as ET

from linework import stroke
from linework_demo import SWELLS, demo


class MixedInkTests(unittest.TestCase):
    def test_example_shares_centres_and_keeps_details(self):
        plain, mixed = demo().findall("g")
        self.assertEqual(len(plain), len(mixed))
        bundles = 0
        for left, right in zip(plain, mixed):
            if right.tag == "g":
                bundles += 1
                (center,) = [p for p in right if float(p.get("data-offset")) == 0]
                self.assertEqual(center.get("d"), left.get("d"))
                self.assertEqual(right.get("stroke"), left.get("stroke"))
                self.assertEqual(right.get("fill"), "none")
            elif right.tag == "path":
                self.assertEqual(left.attrib, right.attrib)
        self.assertEqual(bundles, len(SWELLS))
        self.assertTrue(any("a" in p.get("d") for p in mixed.findall("path")))

    def test_invalid_mark_leaves_parent_untouched(self):
        parent = ET.Element("g")
        for options in ({"dry": True}, {"pressure": []}, {"nib": 3}, {"nib": 1}):
            with self.assertRaises(ValueError):
                stroke(parent, "M0 0L10 0L10 10", width=2, **options)
        for width in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                stroke(parent, "M0 0L10 0", width=width)
        self.assertEqual(len(parent), 0)

    def test_dry_selection(self):
        parent = ET.Element("g")
        mark = stroke(parent, "M0 0L100 0", width=16, nib=1, dry=True)
        self.assertIs(parent[0], mark)
        self.assertEqual(len(mark), 7)
