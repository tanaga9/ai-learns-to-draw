"""Choose a single SVG stroke or a pressure bundle on the same centre line."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from xml.etree import ElementTree as ET


def stroke(parent, d, *, width, color="#18212d", nib=None, pressure=None, dry=False):
    """Append one mark. Supply a nib width for Faux G-Pen, omit it for uniform ink."""
    if not isfinite(width) or width <= 0:
        raise ValueError("Use a finite positive width")
    if nib is None:
        if pressure is not None or dry:
            raise ValueError("Pressure and dry brush require a nib")
        return ET.SubElement(
            parent,
            "path",
            d=d,
            fill="none",
            stroke=color,
            **{
                "stroke-width": str(width),
                "stroke-linecap": "round",
                "stroke-linejoin": "round",
            },
        )

    from .pen import DEFAULT, ink

    mark = ink(
        d,
        width=width,
        color=color,
        nib=nib,
        pressure=DEFAULT if pressure is None else pressure,
        dry=dry,
    )
    parent.append(mark)
    return mark


_PROFILES = {
    "balanced": ((0, 0), (0.5, 1), (1, 0)),
    "early": ((0, 0), (0.25, 1), (1, 0)),
    "late": ((0, 0), (0.75, 1), (1, 0)),
    "taper_in": ((0, 0), (0.8, 1), (0.97, 1), (1, 0)),
    "taper_out": ((0, 0), (0.03, 1), (0.2, 1), (1, 0)),
}


@dataclass(frozen=True)
class Pen:
    """Reusable mark settings. Omit nib for uniform ink."""

    width: float
    nib: float | None = None
    color: str = "#18212d"
    pressure: str | None = None
    dry: bool = False

    def draw(self, parent, d, *, pressure=None):
        profile = self.pressure if pressure is None else pressure
        if profile is not None and profile not in _PROFILES:
            raise ValueError(f"Unknown pressure preset {profile!r}")
        return stroke(
            getattr(parent, "element", parent),
            d,
            width=self.width,
            color=self.color,
            nib=self.nib,
            dry=self.dry,
            pressure=_PROFILES.get(profile),
        )
