"""Suggest protection inside a predeclared edit area from the original raster."""
import json
from math import isfinite
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

from . import opaque_rgb, png, stencil


def _peaks(light, radius):
    # Require a rise above all four axial samples. Discard wrapped borders.
    w, h = light.size
    if min(w, h) <= 2 * radius:
        raise ValueError("Peak detection needs room on both sides of each axis")
    neighbours = Image.new("L", light.size)
    for x, y in ((radius, 0), (-radius, 0), (0, radius), (0, -radius)):
        neighbours = ImageChops.lighter(neighbours, ImageChops.offset(light, x, y))
    peaks = ImageChops.subtract(light, neighbours)
    inside = (radius, radius, w - radius, h - radius)
    result = Image.new("L", light.size)
    result.paste(peaks.crop(inside), inside)
    return result


def detail_masks(guide, area, *, peaks=None, texture=None, edges=None, radius=1):
    """Return separate binary suggestions. Thresholds are inclusive luma differences."""
    stencil(area, guide.size)
    if type(radius) is not int or not 1 <= radius <= max(guide.size):
        raise ValueError("Use a positive integer radius within the frame")
    light = opaque_rgb(guide).convert("L")
    masks = {}

    def select(name, response, threshold):
        if type(threshold) is not int or not 1 <= threshold <= 255:
            raise ValueError(f"Use a {name} threshold from 1 to 255")
        masks[name] = ImageChops.darker(area, response.point(lambda v: 255 if v >= threshold else 0))

    if peaks is not None:
        select("peaks", _peaks(light, radius), peaks)
    if texture is not None:
        smooth = light.filter(ImageFilter.GaussianBlur(radius))
        select("texture", ImageChops.difference(light, smooth), texture)
    if edges is not None:
        # A square window, grown in small passes to avoid large rank filters.
        high = low = light
        for _ in range(radius):
            high = high.filter(ImageFilter.MaxFilter(3))
            low = low.filter(ImageFilter.MinFilter(3))
        select("edges", ImageChops.subtract(high, low), edges)
    if not masks:
        raise ValueError("Select at least one of peaks, texture or edges")
    return masks


def protection_mask(area, masks, *, strength=1.0, blur=0.0, protect=None):
    """Combine binary suggestions by union. Feather outwards, then add hard locks."""
    stencil(area, area.size)
    if not isfinite(strength) or not 0 <= strength <= 1:
        raise ValueError("Strength must be in [0, 1]")
    if not isfinite(blur) or not 0 <= blur <= max(area.size):
        raise ValueError("Use a nonnegative blur within the frame")
    selected = Image.new("L", area.size)
    for mask in masks:
        selected = ImageChops.lighter(selected, stencil(mask, area.size, require_split=False))
    selected = ImageChops.darker(selected, area)
    if blur:
        selected = ImageChops.lighter(selected, selected.filter(ImageFilter.GaussianBlur(blur)))
    # Only full strength may create a hard lock.
    if strength < 1:
        selected = selected.point(lambda v: min(254, round(v * strength)))
    if protect is not None:
        selected = ImageChops.lighter(selected, stencil(protect, area.size, require_split=False))
    return ImageChops.darker(selected, area)


def save_details(folder, guide, area, *, strength=1.0, blur=0.0, protect=None, **settings):
    masks = detail_masks(guide, area, **settings)
    protection = protection_mask(area, masks.values(), strength=strength, blur=blur, protect=protect)
    bins = protection.histogram()
    report = dict(settings=dict(**settings, strength=strength, blur=blur, manual=protect is not None),
                  selected={name: mask.histogram()[255] for name, mask in masks.items()},
                  locked=bins[255], partial=sum(bins[1:255]))
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    for name, mask in {**masks, "protection": protection}.items():
        (folder / f"{name}.png").write_bytes(png(mask))
    (folder / "details.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
