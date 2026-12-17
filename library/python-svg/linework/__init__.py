"""Choose a single SVG stroke or a pressure bundle on the same centre line."""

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
