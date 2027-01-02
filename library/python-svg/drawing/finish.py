"""Build a local finish picker and replay its choices on the same static SVG."""

import hashlib
import json
import math
import re
from pathlib import Path
from xml.dom import minidom

from .checks import identifier


def _number(value):
    return type(value) in (int, float) and abs(value) < 2**53 and math.isfinite(value)


def _label(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Expected a non-empty label")
    return text


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


# Only controlled attribute values, never markup, vary between selections.
_MARKER = "__finish_slot_"
_UNIT = {"opacity", "fill-opacity", "stroke-opacity", "stop-opacity"}
_POSITIVE = {"width", "height", "r", "rx", "ry"}
_LENGTH = {"x", "y", "cx", "cy", "stroke-width", "stdDeviation"}


def _sample(attr, value):
    if not _number(value):
        raise ValueError(f"Invalid numeric sample for {attr}")
    if attr in _UNIT and not 0 <= value <= 1:
        raise ValueError(f"{attr} outside [0, 1]")
    if attr in _POSITIVE and value <= 0:
        raise ValueError(f"Expected positive {attr}")
    if attr in ("stroke-width", "stdDeviation") and value < 0:
        raise ValueError(f"Negative {attr}")
    return str(value)


class FinishPanel:
    """Configure once per trusted, self-contained working master. Keep the file private."""

    def __init__(self, source, title, *, language="en"):
        if language not in ("en", "ja"):
            raise ValueError("Expected en or ja")
        self.title, self.language = _label(title), language
        text = Path(source).read_text(encoding="utf-8")
        # Slot substitution hides the original values of controlled attributes.
        self._master_digest = hashlib.sha256(text.encode()).hexdigest()
        if "<!DOCTYPE" in text or "<?xml-stylesheet" in text:
            raise ValueError("Use a static SVG without templates or external declarations")
        self.root = minidom.parseString(text).documentElement
        if _MARKER in self.root.toxml():
            raise ValueError("Reserved slot marker in SVG")
        if self.root.localName != "svg" or self.root.namespaceURI != "http://www.w3.org/2000/svg":
            raise ValueError("Expected an SVG master")
        self.frame = [float(n) for n in self.root.getAttribute("viewBox").replace(",", " ").split()]
        if len(self.frame) != 4 or not all(map(_number, self.frame)) or min(self.frame[2:]) <= 0:
            raise ValueError("Expected a finite SVG viewBox with positive dimensions")
        self.nodes = {}
        for node in [self.root, *self.root.getElementsByTagName("*")]:
            if node.localName in {"script", "foreignObject", "style", "animate", "set", "animateTransform", "animateMotion"}:
                raise ValueError("Use static SVG with presentation attributes")
            for attr in node.attributes.values():
                value = attr.value.strip()
                if attr.localName.startswith("on") or attr.name == "xml:base":
                    raise ValueError("Use static SVG without events or external bases")
                if attr.localName == "href" and not value.startswith("#"):
                    if node.localName != "image" or not value.startswith("data:image/png;base64,"):
                        raise ValueError("Only local references and embedded PNGs are supported")
                if re.search(r"url\((?!#[\w.-]+\))", value, re.I):
                    raise ValueError("Use local paint and clip references")
            if node.hasAttribute("id"):
                key = node.getAttribute("id")
                if key in self.nodes:
                    raise ValueError(f"Duplicate SVG id {key}")
                self.nodes[key] = node
        self.controls = {}
        self.details = {}
        self.comparisons = {}
        self._slots = {}

    def _target(self, key, attr):
        if key not in self.nodes or (key, attr) in self._slots:
            raise ValueError(f"Missing or already controlled target {key}.{attr}")
        node = self.nodes[key]
        if attr == "display" and node.localName != "g":
            raise ValueError("Visibility choices require named SVG groups")
        if re.search(rf"(?:^|;)\s*{attr}\s*:", node.getAttribute("style"), re.I):
            raise ValueError(f"Move inline style {key}.{attr} to a presentation attribute")
        return node

    def _bind(self, key, attr, control, values):
        node = self._target(key, attr)
        node.setAttribute(attr, f"{_MARKER}{len(self._slots)}__")
        self._slots[key, attr] = (control, values)

    def _control(self, key, label, choices, initial, unit=None):
        if identifier(key) in self.controls or len(choices) < 2 or initial not in choices:
            raise ValueError(f"Invalid or duplicate control {key}")
        self.controls[key] = dict(label=_label(label), choices=choices, initial=initial, unit=unit)

    def part(self, key, label, options, *, initial):
        """Map source labels to alternative groups. None reveals the base."""
        if len(set(options.values())) != len(options):
            raise ValueError("Give each option a different group or one base fallback")
        for choice, target in options.items():
            _label(choice)
            if target is not None:
                self._target(target, "display")
        self._control(key, label, list(options), initial)
        for choice, target in options.items():
            if target is not None:
                self._bind(target, "display", key, ["inline" if c == choice else "none" for c in options])

    def slider(self, key, label, *, values, initial, unit, targets, window=None):
        """Sample artwork-defined numeric mappings once for both browser and replay."""
        choices = list(values)
        if (not targets or not isinstance(unit, str) or not _number(initial)
                or not all(map(_number, choices))
                or any(a >= b for a, b in zip(choices, choices[1:]))):
            raise ValueError(f"Expected increasing finite values and targets for {key}")
        if window is not None:
            low, high = window
            if (not _number(low) or not _number(high) or low not in choices or high not in choices or low >= high
                    or not low <= initial <= high):
                raise ValueError("Choose a slider window within the samples containing the initial value")
        samples = {}
        for (target, attr), fn in targets.items():
            if attr not in _UNIT | _POSITIVE | _LENGTH:
                raise ValueError(f"Unsupported attribute {attr}")
            self._target(target, attr)
            samples[target, attr] = [_sample(attr, fn(n)) for n in choices]
        self._control(key, label, choices, initial, unit)
        if window is not None:
            self.controls[key]["window"] = [choices.index(low), choices.index(high)]
        for (target, attr), table in samples.items():
            self._bind(target, attr, key, table)

    def opacity_mix(self, key, label, groups, *, initial, exclude=()):
        """Scale existing paint opacities from a known, nonzero percentage."""
        if type(initial) is not int or not 1 <= initial <= 100:
            raise ValueError("Expected an initial percentage from 1 to 100")
        targets = {}

        def collect(node):
            if node.getAttribute("id") in exclude:
                return
            if node.hasAttribute("opacity"):
                name = node.getAttribute("id")
                if not name:
                    name = f"finish-mark-{len(self.nodes)}"
                    while name in self.nodes:
                        name += "_"
                    node.setAttribute("id", name)
                    self.nodes[name] = node
                base = float(node.getAttribute("opacity"))
                targets[name, "opacity"] = lambda n, b=base: b if n == initial else min(1, round(b*n/initial, 7))
                return
            for child in node.childNodes:
                if child.nodeType == child.ELEMENT_NODE:
                    collect(child)

        for group in groups:
            collect(self.nodes[group])
        self.slider(key, label, values=range(101), initial=initial, unit="%", targets=targets)

    def compare(self, label, layer):
        """Show one full-frame overlay for inspection only. Never include it visibly."""
        self._target(layer, "display")
        if _label(label) in self.comparisons:
            raise ValueError("Duplicate comparison label")
        self.comparisons[label] = layer
        self._bind(layer, "display", None, [layer])

    def detail(self, label, box):
        bounds = list(box)
        if len(bounds) != 4 or not all(map(_number, bounds)):
            raise ValueError("Expected four viewBox coordinates")
        x, y, w, h = bounds
        left, top, width, height = self.frame
        if (min(w, h) <= 0 or x < left or y < top or x + w > left + width
                or y + h > top + height or _label(label) in self.details):
            raise ValueError("Invalid or duplicate detail")
        self.details[label] = bounds

    def _check_layers(self):
        # Check after registration so the order of part(), slider() and compare() is immaterial.
        switches = {key for key, attr in self._slots if attr == "display"}
        tuned = {key for key, attr in self._slots if attr != "display"}
        originals = set(self.comparisons.values())
        for key in switches | tuned:
            node = self.nodes[key]
            while node.nodeType == node.ELEMENT_NODE:
                ancestor = node.getAttribute("id")
                if (key in originals and ancestor in tuned) or (key in tuned and ancestor in originals):
                    raise ValueError(f"Keep comparison layers independent of sliders near {key}")
                if key in switches and node is not self.nodes[key]:
                    hidden = node.getAttribute("display").strip() == "none" or re.search(
                        r"(?:^|;)\s*display\s*:\s*none\b", node.getAttribute("style"), re.I)
                    if ancestor in switches or hidden:
                        raise ValueError(f"Switch {key} requires visible, unswitched ancestors")
                node = node.parentNode

    def _data(self, *, allow_empty=False):
        if not self.controls and not allow_empty:
            raise ValueError("Provide at least one part or slider")
        self._check_layers()
        xml = self.root.toxml()
        chunks = re.split(_MARKER + r"(\d+)__", xml)
        slots = list(self._slots.values())
        data = dict(master=self._master_digest, title=self.title, language=self.language, frame=self.frame,
                    controls=self.controls, details=self.details, comparisons=self.comparisons,
                    chunks=chunks[::2], bindings=[slots[int(i)] for i in chunks[1::2]])
        data["revision"] = hashlib.sha256(_json(data).encode()).hexdigest()[:16]
        return data

    def selection(self, /, **overrides):
        """Start from the initial proposal. Use revise() for an agreed mix."""
        values = {k: spec["initial"] for k, spec in self.controls.items()}
        revision = self._data()["revision"]
        result = dict(revision=revision, values={**values, **overrides})
        self._indexes(result, revision)
        return result

    def revise(self, selection, /, **changes):
        """Validate the previous selection before replacing only the named choices."""
        revision = self._data()["revision"]
        self._indexes(selection, revision)
        result = dict(revision=revision, values={**selection["values"], **changes})
        self._indexes(result, revision)
        return result

    def _indexes(self, selection, revision):
        if (not isinstance(selection, dict) or selection.keys() != {"revision", "values"}
                or selection["revision"] != revision):
            raise ValueError("Expected a selection for this panel revision")
        values = selection["values"]
        if not isinstance(values, dict) or values.keys() != self.controls.keys():
            raise ValueError("Expected one choice for every control")
        indexes = {}
        for key, spec in self.controls.items():
            if spec["unit"] is not None and not _number(values[key]):
                raise ValueError(f"Expected a numeric value for {key}")
            indexes[key] = spec["choices"].index(values[key])
        return indexes

    def render(self, selection):
        """Return full-frame SVG text for the exact revision and complete selection."""
        data = self._data()
        indexes = self._indexes(selection, data["revision"])
        output = [data["chunks"][0]]
        for (key, table), tail in zip(data["bindings"], data["chunks"][1:]):
            output.extend(("none" if key is None else table[indexes[key]], tail))
        return "".join(output)

    def save(self, filename):
        """Write a self-contained local HTML picker. Never overwrite the input SVG."""
        dest = Path(filename)
        if dest.suffix.lower() != ".html":
            raise ValueError("Expected an .html destination")
        template = Path(__file__).with_name("finish.html").read_text(encoding="utf-8")
        payload = _json(self._data()).replace("<", "\\u003c")
        dest.write_text(template.replace("/*PANEL*/", payload), encoding="utf-8")

    def studio(self, *, regions=None, layers=None, particles=None):
        """Freeze this panel and add reusable adjustment, masking and review tools."""
        from .studio import FinishStudio
        return FinishStudio(self, regions or {}, layers or {}, particles or {})
