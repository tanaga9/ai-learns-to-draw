"""Place original SVG marks relative to a pair of projected landmarks."""

import json
from dataclasses import dataclass
from math import atan2, degrees, hypot, isfinite
from pathlib import Path


def _point(point):
    if not isinstance(point, (tuple, list)) or len(point) != 2 or any(
        type(v) not in (int, float) or not isfinite(v) for v in point
    ):
        raise ValueError("Expected two finite coordinates")
    return tuple(point)


@dataclass(frozen=True)
class Frame:
    """The origin maps to (0, 0), the second anchor to (1, 0). SVG y points down."""

    origin: tuple
    end: tuple

    def __post_init__(self):
        object.__setattr__(self, "origin", _point(self.origin))
        object.__setattr__(self, "end", _point(self.end))
        if not isfinite(self.scale) or not self.scale:
            raise ValueError("Use two distinct anchors with a finite separation")

    @classmethod
    def head(cls, left, right):
        """Use the midpoint and half-span of two skull guides in screen order."""
        x, y = _point(left)
        u, v = _point(right)
        if x >= u:
            raise ValueError("Order the head guides from screen left to right")
        return cls(((x + u) / 2, (y + v) / 2), (u, v))

    @property
    def _axis(self):
        return self.end[0] - self.origin[0], self.end[1] - self.origin[1]

    @property
    def scale(self):
        return hypot(*self._axis)

    def point(self, along, across=0):
        """Map a local offset to canvas coordinates for a mark crossing frames."""
        a, b = _point((along, across))
        x, y = self.origin
        dx, dy = self._axis
        return _point((x + dx * a - dy * b, y + dy * a + dx * b))

    def layer(self, parent, name):
        """Draw directly in local units. The transform also scales stroke widths."""
        dx, dy = self._axis
        return parent.layer(name, translate=self.origin, rotate=degrees(atan2(dy, dx)), scale=self.scale)


def load_landmarks(drawing, filename, *, camera, pose, unchecked=()):
    """Read visible Scene Builder points plus explicitly named construction anchors."""
    data = json.loads(Path(filename).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("points"), dict):
        raise ValueError("Expected a Scene Builder landmarks file")
    size = [float(drawing.element.get(key)) for key in ("width", "height")]
    if data.get("size") != size or data.get("camera") != camera or data.get("pose") != pose:
        raise ValueError("Landmark size, camera or pose differs from the requested view")
    if isinstance(unchecked, str):
        raise ValueError("List unchecked anchor names separately")
    allowed = set(unchecked)
    result = {}
    for name, entry in data["points"].items():
        state = entry.get("state") if isinstance(entry, dict) else None
        if state not in ("clear", "unchecked", "occluded", "outside"):
            raise ValueError(f"Unknown visibility for {name}")
        if state == "clear" or (state == "unchecked" and name in allowed):
            x, y = _point(entry.get("xy"))
            if not (0 <= x <= size[0] and 0 <= y <= size[1]):
                raise ValueError(f"Anchor outside the canvas: {name}")
            result[name] = (x, y)
    if allowed - result.keys():
        raise ValueError(f"Unavailable anchors: {sorted(allowed - result.keys())}")
    return result
