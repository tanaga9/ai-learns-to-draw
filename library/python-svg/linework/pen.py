"""Render one smooth AFC run as a bundle of open constant-width SVG strokes."""

import itertools
from functools import lru_cache
from math import ceil, isfinite
from xml.etree import ElementTree as ET

import numpy as np
from scipy.interpolate import PchipInterpolator
from svgpathtools import CubicBezier, Line, Path, QuadraticBezier, parse_path

from .afc import fit_path

DEFAULT = ((0, 0), (0.38, 1), (0.74, 0.55), (1, 0))
DRY = (-1, -0.9, -0.7, 0, 1 / 6, 4 / 15, 1)


def _profile(pressure):
    values = np.asarray(pressure, float)
    if (
        values.ndim != 2
        or values.shape[1] != 2
        or len(values) < 2
        or not np.isfinite(values).all()
        or tuple(values[0]) != (0, 0)
        or tuple(values[-1]) != (1, 0)
        or (np.diff(values[:, 0]) <= 0).any()
        or (values[:, 1] < 0).any()
        or (values[:, 1] > 1).any()
    ):
        raise ValueError(
            "Use increasing (arc fraction, pressure) pairs in [0,1] with (0,0) and (1,0) tips"
        )
    return PchipInterpolator(*values.T)


def _rails(path, profile, radius, precision):
    """Two Hermite rails. All inner strands interpolate the same control pairs."""
    total = path.length()
    start = 0.0
    pieces = []

    def segment_rails(seg, start):
        @lru_cache(maxsize=1024)
        def offset(t):
            v = seg.derivative(t)
            if not abs(v):
                raise ValueError("Stationary tangent")
            u = min(1.0, (start + seg.length(0, t)) / total)
            normal = 1j * v / abs(v)
            distance = radius * float(profile(u))
            rate = radius * float(profile(u, 1)) * abs(v) / total
            turn = (
                (seg.derivative(t, 2) / v).imag if isinstance(seg, CubicBezier) else 0.0
            )
            if abs(distance * turn) >= abs(v):
                raise ValueError("Stroke too broad for this bend")
            return (distance * normal, normal * (rate + 1j * distance * turn))

        def split(a, b, depth):
            da, va = offset(a)
            db, vb = offset(b)
            h = (b - a) / 3
            shift = CubicBezier(da, da + va * h, db - vb * h, db)
            if any(
                abs(shift.point(t) - offset(a + 3 * h * t)[0]) > precision
                for t in (0.125, 0.25, 0.5, 0.75, 0.875)
            ):
                if depth >= 15:
                    raise ValueError("Cannot resolve pressure profile")
                mid = (a + b) / 2
                split(a, mid, depth + 1)
                split(mid, b, depth + 1)
                return
            p, q = seg.point(a), seg.point(b)
            center = (p, p + h * seg.derivative(a), q - h * seg.derivative(b), q)
            pieces.append((center, shift.bpoints()))

        # Split at pressure knots even for a very brief swell.
        cuts = [0.0]
        for u in profile.x[1:-1]:
            dist = u * total - start
            if 1e-9 < dist < seg.length() - 1e-9:
                cuts.append(seg.ilength(dist))
        cuts.append(1.0)
        for a, b in itertools.pairwise(cuts):
            split(a, b, 0)

    for seg in path:
        segment_rails(seg, start)
        start += seg.length()
    return pieces


def _elevate(segment):
    """Exact degree elevation for the offset calculation. Keep the source d intact."""
    if not isinstance(segment, QuadraticBezier):
        return segment
    a, b, c = segment.bpoints()
    return CubicBezier(a, a + (b - a) * (2 / 3), c + (b - c) * (2 / 3), c)


def ink(centerline, *, width=7, nib=1.4, pressure=DEFAULT, dry=False, color="#18212d"):
    """Apply the multi-strand Faux G-Pen to an already fitted open path."""
    if not all(isfinite(x) for x in (width, nib)) or not 0 < nib <= width:
        raise ValueError("Require finite width >= nib > 0")
    profile = _profile(pressure)
    # A closepath followed by more drawing can have distinct overall endpoints.
    if "Z" in centerline or "z" in centerline:
        raise ValueError("Supply one open stroke without closepath")
    path = Path(*(_elevate(seg) for seg in parse_path(centerline)))
    if (
        not path
        or not path.iscontinuous()
        or path.isclosed()
        or sum(c in "Mm" for c in centerline) != 1
    ):
        raise ValueError("Supply one open stroke")
    for i, seg in enumerate(path):
        if (
            not isinstance(seg, (CubicBezier, Line))
            or not np.isfinite(seg.bpoints()).all()
            or not isfinite(seg.length())
            or seg.length() == 0
        ):
            raise ValueError("Use finite nonzero lines, quadratics or cubics")
        if i and abs(path[i - 1].unit_tangent(1) - seg.unit_tangent(0)) > 1e-6:
            raise ValueError("Split corners into separate strokes")
    radius = (width - nib) / 2
    if not dry and radius > 512 * 0.60 * nib:
        raise ValueError("Too many solid strands")
    count = ceil(radius / (0.60 * nib))
    offsets = (
        DRY if dry and radius else [i / max(1, count) for i in range(-count, count + 1)]
    )
    group = ET.Element(
        "g",
        {
            "fill": "none",
            "stroke": color,
            "stroke-width": str(nib),
            "stroke-linecap": "round",
            "stroke-linejoin": "round",
        },
    )
    rails = _rails(path, profile, radius, min(0.035, nib * 0.04))
    for f in offsets:
        d = centerline
        if f:
            parts = []
            for center, shift in rails:
                points = [p + f * v for p, v in zip(center, shift)]
                points[0] = parts[-1].end if parts else path.start
                parts.append(CubicBezier(*points))
            parts[-1] = CubicBezier(*parts[-1].bpoints()[:3], path.end)
            d = Path(*parts).d()
        ET.SubElement(group, "path", {"d": d, "data-offset": str(f)})
    return group


def fit_and_ink(d, *, fit_options=None, **pen):
    """Return (SVG group, AFC report). Keep unsuccessful fits out of the pen."""
    center, reports = fit_path(d, **(fit_options or {}))
    if len(reports) != 1 or reports[0]["output"] not in ("line", "cubic"):
        raise ValueError(
            "Need one fitted open line or cubic chain. Check fit_path diagnostics or split at corners."
        )
    return ink(center, **pen), reports[0]
