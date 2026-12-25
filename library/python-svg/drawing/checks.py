"""Checks for the subset produced by Drawing, before serialization."""

import base64
import re
from math import isfinite


def identifier(name):
    if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_.-]*", name):
        raise ValueError(f"Invalid SVG id {name!r}")
    return name


def color(value):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError(f"Expected #RRGGBB, got {value!r}")
    return value


def positive(value):
    if not isfinite(value) or value <= 0:
        raise ValueError("Expected a finite positive value")
    return str(value)


def unit(value):
    if not 0 <= value <= 1:
        raise ValueError("Expected a value in [0, 1]")
    return str(value)


NUMBERS = re.compile(
    r"nan|inf(?:inity)?|(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?", re.IGNORECASE
)
GRADIENTS = {"linearGradient", "radialGradient"}


def validate(root):
    ids = {}
    notes = []
    for el in root.iter():
        if "id" in el.attrib:
            key = identifier(el.get("id"))
            if key in ids:
                raise ValueError(f"Duplicate id {key}")
            ids[key] = el.tag
        if el.tag == "g" and not len(el):
            notes.append(f"Empty layer {el.get('id')}")
    used = set()

    def reference(key, kinds):
        if ids.get(key) not in kinds:
            raise ValueError(f"Missing or wrong reference #{key}")
        used.add(key)

    for el in root.iter():
        for attr, value in el.items():
            if attr == "xlink:href":
                if el.tag == "image":
                    prefix = "data:image/png;base64,"
                    if not value.startswith(prefix) or not base64.b64decode(
                        value[len(prefix):], validate=True
                    ).startswith(b"\x89PNG\r\n\x1a\n"):
                        raise ValueError("Expected an embedded PNG")
                    continue
                if not value.startswith("#"):
                    raise ValueError("Use local references")
                reference(value[1:], {"circle", "rect", "path", "ellipse", "image"})
            elif attr in ("fill", "stroke", "clip-path"):
                match = re.fullmatch(r"url\(#(.+)\)", value)
                if match:
                    reference(
                        match[1], {"clipPath"} if attr == "clip-path" else GRADIENTS
                    )
                elif value != "none":
                    if attr == "clip-path":
                        raise ValueError("Invalid clip-path")
                    color(value)
            elif attr == "stop-color":
                color(value)
            elif attr in (
                "d",
                "transform",
                "viewBox",
                "cx",
                "cy",
                "x",
                "y",
                "r",
                "rx",
                "ry",
                "width",
                "height",
                "stroke-width",
            ) and any(not isfinite(float(v)) for v in NUMBERS.findall(value)):
                raise ValueError(f"Non-finite {attr} in {el.tag}")
    return notes + [
        f"Unused definition {key}"
        for key, tag in ids.items()
        if tag in GRADIENTS | {"clipPath", "image"} and key not in used
    ]
