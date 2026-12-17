"""Compress a sampled planar stroke into a chain of smooth cubic Béziers."""

import numpy as np
from scipy.interpolate import BSpline
from scipy.linalg import null_space
from scipy.optimize import least_squares
from scipy.special import softmax


def resample(z, n):
    s = np.r_[0.0, np.cumsum(abs(np.diff(z)))]
    keep = np.r_[True, np.diff(s) > 0]
    if s[-1] == 0:
        raise ValueError("No arc length")
    return np.interp(np.linspace(0, s[-1], n + 1), s[keep], z[keep])


def _spline(u, points, knots, periodic):
    # Clamped ends, simple interior knots. Fit the free coefficients globally.
    basis = BSpline(np.r_[np.zeros(3), knots, np.ones(3)], np.eye(len(knots) + 2), 3)
    design = basis(u)[:, 1:-1]
    target = points - basis(u)[:, -1] * points[-1]  # first point is zero
    if periodic:
        # Both endpoint coefficients are zero. Match first and second derivatives.
        constraints = np.stack([(basis(1, k) - basis(0, k))[1:-1] for k in (1, 2)])
        free = null_space(constraints)
        coeff = free @ np.linalg.lstsq(design @ free, target, rcond=None)[0]
    else:
        coeff = np.linalg.lstsq(design, target, rcond=None)[0]
    return BSpline(basis.t, np.r_[0j, coeff, points[-1]], 3)


def _chain(z, count, periodic):
    # Variable projection: for each knot placement and speed, solve control
    # positions linearly. Positive intervals keep both parameters monotone.
    t = np.linspace(0, 1, min(len(z), 161))
    points = np.interp(t, np.linspace(0, 1, len(z)), z)
    speed = np.polynomial.chebyshev.chebvander(t[:-1] + t[1:] - 1, min(count + 1, 5))[
        :, 1:
    ]

    def model(x):
        knots = np.r_[0.0, np.cumsum(softmax(np.r_[x[: count - 1], 0.0]))]
        knots[-1] = 1.0
        u = np.r_[0.0, np.cumsum(softmax(speed @ x[count - 1 :]))]
        u[-1] = 1.0
        return knots, u, _spline(u, points, knots, periodic)

    def residual(x):
        _, u, curve = model(x)
        error = curve(u) - points
        return np.r_[error.real, error.imag, 0.00015 * x]

    x = least_squares(
        residual,
        np.zeros(count - 1 + speed.shape[1]),
        bounds=(-1.8, 1.8),
        max_nfev=38,
        ftol=1e-7,
    ).x
    knots, _, curve = model(x)
    p, v = curve(knots), curve(knots, 1)
    h = np.diff(knots) / 3
    return np.column_stack([p[:-1], p[:-1] + h * v[:-1], p[1:] - h * v[1:], p[1:]])


def evaluate(chain, n):
    """Evaluate at equal arc fractions, independent of the fit parameter."""
    t = np.linspace(0, 1, max(256, 2 * n // len(chain)) + 1)[:, None]
    basis = np.hstack([(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t**2 * (1 - t), t**3])
    return resample((chain @ basis.T).ravel(), n)


def compress(
    points,
    tolerance=0.25,
    max_segments=8,
    *,
    periodic=False,
    reference=None,
    source_limit=None,
    accept=None,
):
    """Return a complex (segments, 4) array, or None if the budget is exhausted."""
    z = np.asarray(points, complex)
    if z.ndim != 1 or len(z) < 4 or not np.isfinite(z).all():
        raise ValueError("Supply at least four finite AFC samples")
    if (
        not np.isfinite(tolerance)
        or tolerance < 0
        or type(max_segments) is not int
        or max_segments < 1
    ):
        raise ValueError("Invalid cubic budget")
    if source_limit is not None and (
        reference is None or not np.isfinite(source_limit) or source_limit < 0
    ):
        raise ValueError("Supply a reference and a finite nonnegative source limit")
    if periodic and z[0] != z[-1]:
        raise ValueError("Periodic fitting requires coincident endpoints")
    n = max(1920, len(z) - 1)
    target = resample(z, n)
    if reference is not None:
        reference = np.asarray(reference, complex)
        if (
            reference.ndim != 1
            or len(reference) < 2
            or not np.isfinite(reference).all()
        ):
            raise ValueError("Invalid reference samples")
        reference = resample(reference, n)
    length = abs(np.diff(target)).sum()
    normal = (target - target[0]) / length
    for count in range(3 if periodic else 1, max_segments + 1):
        chain = _chain(normal, count, periodic) * length + target[0]
        chain[0, 0], chain[-1, -1] = z[0], z[-1]
        if np.any(abs(np.diff(chain, axis=1)[:, [0, 2]]) < 1e-10 * length):
            continue
        approx = evaluate(chain, n)
        error = float(abs(approx - target).max())
        if error > tolerance or (accept is not None and not accept(approx)):
            continue
        source_error = (
            None if reference is None else float(abs(approx - reference).max())
        )
        if source_limit is not None and source_error > source_limit:
            continue
        return chain, {
            "segments": count,
            "afc_error": error,
            "source_error": source_error,
        }
    return None, {"segments": 0, "reason": "no passing cubic chain within budget"}
