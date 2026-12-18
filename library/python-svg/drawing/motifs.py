"""Stamp a local motif at arc-length intervals on a continuous open SVG guide."""

from math import atan2, ceil, degrees, isfinite
from random import Random


def scatter_along_path(
    parent, name, motif, d, *, spacing, scale=(1, 1), rotation=(0, 0), seed=0
):
    from svgpathtools import parse_path

    a, b = scale
    lo, hi = rotation
    if not all(map(isfinite, (a, b, lo, hi, spacing))) or not (
        0 < a <= b and spacing > 0 and lo <= hi
    ):
        raise ValueError("Check spacing and motif ranges")
    path = parse_path(d)
    if (
        not path
        or sum(c in "Mm" for c in d) != 1
        or "z" in d.lower()
        or not path.iscontinuous()
        or path.isclosed()
        or any(seg.length() == 0 for seg in path)
    ):
        raise ValueError("Use one open continuous guide without zero-length segments")
    length = path.length()
    if not isfinite(length / spacing) or length / spacing > 10000:
        raise ValueError("Use at most 10000 finite placements")
    rng = Random(seed)
    count = ceil(length / spacing)
    layer = parent.layer(name)
    for i in range(count):
        t = path.ilength(i * spacing)
        point = path.point(t)
        direction = path.unit_tangent(t)
        angle = degrees(atan2(direction.imag, direction.real))
        stamp = layer.layer(
            f"{name}-{i}",
            translate=(point.real, point.imag),
            rotate=angle + rng.uniform(lo, hi),
            scale=rng.uniform(a, b),
        )
        motif(stamp)
    return layer
