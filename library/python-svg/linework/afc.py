"""Fit signed raised-cosine curvature profiles to connected Bézier segments."""

import argparse
import itertools
import json
import re
from pathlib import Path as File

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from svgpathtools import Arc, CubicBezier, Path, parse_path

from .cubic_fit import compress

N = 480


def sample(segments, n=N):
    """Arc-length lookup via dense de Casteljau samples. Drop stationary spans."""
    parts = []
    for segment in segments:
        q = np.asarray(segment, complex)
        if q.ndim != 1 or len(q) < 2 or not np.isfinite(q).all():
            raise ValueError("Need at least two finite complex controls per segment")
        if parts and parts[-1][-1] != q[0]:
            raise ValueError("Disconnected segments")
        t = np.linspace(0, 1, max(4 * n, 128 * len(q)) + 1)[:, None]
        while q.shape[-1] > 1:
            q = (1 - t) * q[..., :-1] + t * q[..., 1:]
        parts.append(q[:, 0])
    if not parts:
        raise ValueError("Empty path")
    z = np.concatenate(parts)
    s = np.r_[0, np.cumsum(abs(np.diff(z)))]
    if not np.isfinite(s[-1]) or s[-1] == 0:
        raise ValueError("No measurable length")
    keep = np.r_[True, np.diff(s) > 0]
    return np.interp(np.linspace(0, s[-1], n + 1), s[keep], z[keep])


def pulse(t, peak, width):
    # Integral of a single raised cosine, truncated to the available support.
    l, r = np.minimum(peak, width), np.minimum(1 - peak, width)
    reach = np.where(t < peak, l, r)
    x = np.clip((t - peak) / reach, -1, 1)
    return (l + reach * (x + np.sin(np.pi * x) / np.pi)) / (l + r)


def heading(t, params):
    # The first term gives constant curvature. Each triple adds one signed turn.
    a = params[0] * t
    for turn, peak, width in np.reshape(params[1:], (-1, 3)):
        a = a + turn * pulse(t, peak, width)
    return a


def project(params, target):
    n = len(target) - 1
    a = heading((np.arange(n) + 0.5) / n, params)
    steps = np.exp(1j * a) / n
    chord = target[-1] - target[0]
    if abs(chord) > 0.08:
        end = steps.sum()
        if abs(end) < 1e-10:
            end = 1e-10
        steps *= chord / end
    else:
        # A nearly closed chord is an unstable scale reference. Align tangents
        # and distribute closure drift uniformly. Fit the actual corrected line.
        steps *= np.exp(1j * np.angle(np.vdot(steps, np.diff(target))))
        steps += (chord - steps.sum()) / n
    z = np.r_[0j, steps.cumsum()] + target[0]
    z[-1] = target[-1]
    return z


def seed(t, angles, params):
    """Pick the extra turn most correlated with the remaining angular error."""
    peaks, widths = np.meshgrid(
        np.linspace(0.02, 0.98, 33), [0.06, 0.15, 0.35, 0.65, 1.0]
    )
    p, w = peaks.reshape(-1, 1), widths.reshape(-1, 1)
    basis = pulse(t, p, w)
    design = [np.ones_like(t), t]
    for _, peak, width in np.reshape(params[1:], (-1, 3)):
        design.append(pulse(t, peak, width))
    u, _ = np.linalg.qr(np.stack(design, axis=1))
    residual = basis - (basis @ u) @ u.T
    norms = np.linalg.norm(residual, axis=1)
    i = np.argmax(abs(residual @ angles) / np.maximum(norms, 1e-6))
    coef = np.linalg.lstsq(np.stack(design + [basis[i]], axis=1), angles, rcond=None)[0]
    result = np.r_[params, coef[-1], p[i, 0], w[i, 0]]
    result[0], result[1::3] = coef[1], coef[2:]
    return result


def turns(z):
    """Signed runs of bending, ignoring turns below half a degree."""
    steps = np.diff(z)
    angle = np.angle(steps[1:] * steps[:-1].conj())
    groups = np.split(angle, np.flatnonzero(np.diff(np.sign(angle))) + 1)
    signs = []
    for group in groups:
        change = float(group.sum())
        if abs(change) > np.deg2rad(0.5):
            sign = 1 if change > 0 else -1
            if not signs or signs[-1] != sign:
                signs.append(sign)
    return signs


def fit(segments, tolerance=1.25, max_pulses=5):
    """Fit one smooth run. Return the original samples on rejection."""
    if (
        not np.isfinite(tolerance)
        or tolerance < 0
        or type(max_pulses) is not int
        or max_pulses < 0
    ):
        raise ValueError("Invalid tolerance or pulse budget")
    raw = sample(segments)
    length = np.sum(abs(np.diff(raw)))
    if length == 0:
        raise ValueError("No sampled motion")
    full = (raw - raw[0]) / length
    target = full[::4]
    t = (np.arange(len(target) - 1) + 0.5) / (len(target) - 1)
    angles = np.unwrap(np.angle(np.diff(target)))
    # Curvature consistency keeps a tiny position error from hiding a reversal.
    turn = gaussian_filter1d(np.diff(angles), 1.5)
    params = np.array([np.polyfit(t, angles, 1)[0]])

    def loss(x):
        z = project(x, target)
        d = z - target
        tangents = np.diff(d) * (len(z) - 1)
        # Preserve position first, then penalize tangent mismatch and large turns.
        delta = np.diff(z)
        k = np.angle(delta[1:] * delta[:-1].conj())
        return np.r_[
            d.real,
            d.imag,
            0.032 * tangents.real,
            0.032 * tangents.imag,
            0.32 * (k - turn),
            0.0004 * x[1::3],
        ]

    original_turns = turns(raw)
    best = None
    for k in range(max_pulses + 1):
        if k:
            params = seed(t, angles, params)
        lo = np.r_[-12.0, np.tile([-10.0, 0.003, 0.012], k)]
        hi = np.r_[12.0, np.tile([10.0, 0.997, 1.0], k)]
        params = least_squares(
            loss, np.clip(params, lo, hi), bounds=(lo, hi), max_nfev=90, ftol=1e-8
        ).x
        candidate = project(params, full) * length + raw[0]
        candidate[0], candidate[-1] = raw[0], raw[-1]
        delta = abs(candidate - raw)
        error = float(delta.max())
        bends = turns(candidate)
        extra = len(bends) > len(original_turns)
        if best is None or (extra, error) < (best["extra_turns"], best["max_error"]):
            best = {
                "max_error": error,
                "rms": float(np.sqrt(np.mean(delta**2))),
                "pulses": k,
                "parameters": params.tolist(),
                "source_turns": original_turns,
                "candidate_turns": bends,
                "extra_turns": extra,
                "accepted": not extra and error <= tolerance,
            }
            output = candidate
        if best["accepted"]:
            break
    return (output if best["accepted"] else raw), best


def runs(segments, corner=12):
    """Keep sharp control-polygon joins as explicit anchors."""
    group = []
    last = None
    for seg in segments:
        if isinstance(seg, Arc):
            raise TypeError("SVG elliptical arcs must first be converted to Béziers")
        q = list(seg.bpoints())
        if not np.isfinite(q).all():
            raise ValueError("Non-finite control point")
        nonzero = [b - a for a, b in itertools.pairwise(q) if b != a]
        if not nonzero:
            continue
        if last is not None and abs(np.angle(nonzero[0] / last, deg=True)) > corner:
            yield group
            group = []
        group.append(seg)
        last = nonzero[-1]
    if group:
        yield group


def fit_path(
    d, tolerance=1.25, max_pulses=5, corner=12, *, cubic_tolerance=0.25, max_segments=8
):
    """SVG path data in, SVG path data and per-run diagnostics out."""
    if not 0 <= corner <= 180:
        raise ValueError("Invalid corner angle")
    if cubic_tolerance is not None and (
        not np.isfinite(cubic_tolerance) or cubic_tolerance < 0
    ):
        raise ValueError("Invalid cubic tolerance")
    if type(max_segments) is not int or max_segments < 1:
        raise ValueError("Invalid segment cap")
    paths, reports = [], []
    # Keep explicit pen lifts even when two subpaths share an endpoint.
    current = 0j
    if not re.match(r"^\s*[Mm]", d):
        raise ValueError("Expected SVG path data starting with a moveto")
    for part in re.split(r"(?=[Mm])", d):
        if not part.strip():
            continue
        if re.search(r"[Zz]\s*\S", part):
            raise ValueError("Use a new moveto after a closepath")
        closed = part.rstrip()[-1] in "Zz"
        sub = parse_path(part, current_pos=current)
        if not sub and closed:
            # svgpathtools drops M … Z. An explicit zero-length line recovers
            # the dot and resolves relative moves against the previous endpoint.
            sub = parse_path(part.rstrip()[:-1] + " l0 0", current_pos=current)
        if not sub:
            raise ValueError("Empty subpath")
        current = sub.end
        commands = []
        for group in runs(sub, corner):
            z, info = fit([s.bpoints() for s in group], tolerance, max_pulses)
            reports.append(info)
            info["output"] = "original"
            if (
                info["accepted"]
                and info["pulses"] == 0
                and abs(info["parameters"][0]) < 1e-12
                and abs(z[-1] - z[0]) > 0
            ):
                info["output"] = "line"
                cmd = f"M{z[0].real} {z[0].imag}L{z[-1].real} {z[-1].imag}"
            elif info["accepted"]:
                chain = None
                if cubic_tolerance is not None:
                    # A closed path can have an intentional corner at the seam.
                    source = sample([s.bpoints() for s in group], 1920)
                    periodic = (
                        source[0] == source[-1]
                        and abs(
                            np.angle(
                                (source[1] - source[0]) / (source[-1] - source[-2]),
                                deg=True,
                            )
                        )
                        <= corner
                    )
                    expected = turns(z)
                    chain, info["cubic"] = compress(
                        z,
                        cubic_tolerance,
                        max_segments,
                        periodic=periodic,
                        reference=source,
                        source_limit=tolerance,
                        accept=lambda pts, expected=expected: (
                            turns(pts[::4]) == expected
                        ),
                    )
                if chain is None:
                    info["output"] = "polyline"
                    cmd = "M" + "L".join(f"{p.real!r} {p.imag!r}" for p in z.tolist())
                else:
                    info["output"] = "cubic"
                    cmd = Path(*(CubicBezier(*row) for row in chain.tolist())).d()
            else:
                cmd = Path(*group).d()
            commands.append(_tail(cmd) if commands else cmd)
        if not commands:
            # A zero-length subpath can paint a dot with round or square caps.
            commands.append(sub.d())
            reports.append(
                {
                    "output": "original",
                    "accepted": False,
                    "reason": "zero-length subpath",
                }
            )
        paths.append(" ".join(commands) + (" Z" if closed else ""))
    if not reports:
        raise ValueError("No drawable segments")
    return " ".join(paths), reports


def _tail(cmd):
    return cmd[min(i for i, c in enumerate(cmd) if c in "LQC") :]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("d", help='SVG path data, e.g. "M0 40 C40 0 80 90 110 40"')
    ap.add_argument("--tolerance", type=float, default=1.25)
    ap.add_argument("--max-pulses", type=int, default=5)
    ap.add_argument("--cubic-tolerance", type=float, default=0.25)
    ap.add_argument("--max-segments", type=int, default=8)
    ap.add_argument("--polyline", action="store_true", help="skip cubic compression")
    ap.add_argument("--corner", type=float, default=12)
    ap.add_argument("--out", type=File, required=True, help="new .svg file")
    args = ap.parse_args()
    result, report = fit_path(
        args.d,
        args.tolerance,
        args.max_pulses,
        args.corner,
        cubic_tolerance=None if args.polyline else args.cubic_tolerance,
        max_segments=args.max_segments,
    )
    x, X, y, Y = parse_path(result).bbox()
    margin = max(2, 0.05 * max(X - x, Y - y))
    box = f"{x - margin} {y - margin} {X - x + 2 * margin} {Y - y + 2 * margin}"
    with args.out.open("x") as f:
        f.write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">'
            f'<path d="{result}" fill="none" stroke="#18212d" stroke-linejoin="round" '
            'stroke-linecap="round"/></svg>'
        )
    print(json.dumps(report, indent=2))
