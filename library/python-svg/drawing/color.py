"""Palette helpers for opaque six-digit sRGB hex colours."""

from colorsys import hls_to_rgb, rgb_to_hls
from math import isfinite

from .checks import color, unit


def _rgb(value):
    return tuple(v / 255 for v in bytes.fromhex(color(value)[1:]))


def _hex(channels):
    return "#" + bytes(round(v * 255) for v in channels).hex()


def mix(a, b, t):
    unit(t)
    return _hex(x + (y - x) * t for x, y in zip(_rgb(a), _rgb(b)))


def lighten(value, amount):
    return mix(value, "#ffffff", amount)


def darken(value, amount):
    return mix(value, "#000000", amount)


def shift_hue(value, degrees):
    if not isfinite(degrees):
        raise ValueError("Expected finite hue shift")
    h, light, s = rgb_to_hls(*_rgb(value))
    return _hex(hls_to_rgb((h + degrees / 360) % 1, light, s))


def saturate(value, amount):
    unit(abs(amount))
    h, light, s = rgb_to_hls(*_rgb(value))
    return _hex(hls_to_rgb(h, light, min(1, max(0, s + amount))))
