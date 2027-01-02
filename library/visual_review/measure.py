"""Measure registered raster regions and cross-sections in stored sRGB coordinates."""
import argparse
from itertools import compress
import json
from math import ceil, hypot, isfinite
from statistics import mean
from struct import iter_unpack

from PIL import Image

from library.compositing import opaque_rgb, registered, stencil, still


CHANNELS = ("luma", "min_rgb", "darkness")


def _summary(histogram):
    n = sum(histogram)
    if not n:
        raise ValueError("Region contains no selected pixels")
    summary = {"mean": sum(i * count for i, count in enumerate(histogram)) / n}
    cumulative = 0
    for value, count in enumerate(histogram):
        cumulative += count
        for p in (10, 50, 90):
            if cumulative >= ceil(n * p / 100):
                summary.setdefault(f"p{p}", value)
    return summary


def _hue_bins(rgb, mask):
    """Classify exact HSV hue in half-open 30 degree intervals before quantisation."""
    pixels = iter_unpack("BBB", rgb.tobytes())
    if mask is not None:
        pixels = compress(pixels, mask.tobytes())
    bins = [0] * 12
    for r, g, b in pixels:
        high = max(r, g, b)
        span = high - min(r, g, b)
        if not span:
            continue
        # Each 60 degree HSV sector spans two bins. Floor division also
        # handles hues just below red, which wrap to the last bin.
        if r == high:
            index = (2 * (g - b) // span) % 12
        elif g == high:
            index = 4 + 2 * (b - r) // span
        else:
            index = 8 + 2 * (r - g) // span
        bins[index] += 1
    return bins


def region(image, box=None, *, mask=None):
    """Summarise a half-open (left, top, right, bottom) box, optionally masked."""
    box = (0, 0, *image.size) if box is None else box
    x0, y0, x1, y1 = box
    if (any(type(v) is not int for v in box) or not 0 <= x0 < x1 <= image.width
            or not 0 <= y0 < y1 <= image.height):
        raise ValueError("Use a nonempty box inside the frame")
    if mask is not None:
        mask = stencil(mask, image.size, require_split=False).crop(box)
    rgb = opaque_rgb(image).crop(box)
    light = rgb.convert("L").histogram(mask)
    sat = rgb.convert("HSV").getchannel("S").histogram(mask)
    return dict(box=box, pixels=sum(light), luma=_summary(light), saturation=_summary(sat),
                achromatic=sat[0], hue_bins=_hue_bins(rgb, mask))


def _transition(values, background, pitch):
    """First outward 90% to 10% crossings, linearly interpolated between samples."""
    contrast = values[0] - background
    if contrast <= 0:
        return None

    def crossing(level):
        for i, (a, b) in enumerate(zip(values, values[1:])):
            if a > level >= b:
                return i + (a - level) / (a - b)

    high = crossing(background + contrast * 0.9)
    low = crossing(background + contrast * 0.1)
    if high is not None and low is not None:
        return (low - high) * pitch
    return None


def _band(values, luma, saturation, focus, threshold, pitch, flank, reference):
    if values[focus] < threshold:
        return None
    start = end = focus
    while start and values[start - 1] >= threshold:
        start -= 1
    while end + 1 < len(values) and values[end + 1] >= threshold:
        end += 1
    peak = max(range(start, end + 1), key=values.__getitem__)

    def edge_peak(edge, step):
        # Follow this edge inward across any flat steps, stopping at the
        # first drop so the opposite slope never enters this measurement.
        i = edge
        while start <= i + step <= end and values[i + step] >= values[i]:
            i += step
        return i

    left = edge_peak(start, 1)
    right = edge_peak(end, -1)

    def side(edge, direction, local_peak):
        far = edge + direction * flank
        if not 0 <= far < len(values):
            return None
        window = range(edge + direction, far + direction, direction)
        bg = mean(values[i] for i in window)
        ramp = [values[i] for i in range(local_peak, far + direction, direction)]
        return dict(peak=local_peak, luma=mean(luma[i] for i in window),
                    saturation=mean(saturation[i] for i in window),
                    contrast=values[local_peak] - bg, transition_px=_transition(ramp, bg, pitch))

    clipped = start == 0 or end == len(values) - 1
    width = None if clipped else (end - start + 1) * pitch
    # On a single flat top the two walks cross. A valley keeps them apart.
    return dict(first=start, last=end, peak=peak, multiple_peaks=left < right,
                clipped=clipped, width_px=width,
                relative_width=width / reference if reference and width is not None else None,
                before=side(start, -1, left), after=side(end, 1, right))


def section(image, line, *, threshold, channel="luma", focus=None, flank=3, reference=None):
    """Sample a straight segment including both endpoints. Focus is a sample index."""
    x0, y0, x1, y1 = line
    if (any(type(v) is not int for v in line) or
            not all(0 <= x < image.width and 0 <= y < image.height for x, y in ((x0, y0), (x1, y1)))):
        raise ValueError("Use pixel coordinates inside the frame")
    steps = max(abs(x1 - x0), abs(y1 - y0))
    if not steps or type(flank) is not int or flank < 1:
        raise ValueError("Use distinct endpoints and a positive flank length")
    if focus is not None and (type(focus) is not int or not 0 <= focus <= steps):
        raise ValueError("Focus must be a sample index on the line")
    if reference is not None and (not isfinite(reference) or reference <= 0):
        raise ValueError("Reference length must be finite and positive")
    if channel not in CHANNELS or type(threshold) is not int or not 0 <= threshold <= 255:
        raise ValueError(f"Choose from {CHANNELS} and use an integer threshold from 0 to 255")

    pitch = hypot(x1 - x0, y1 - y0) / steps
    points = [(round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps))
              for i in range(steps + 1)]
    rgb = opaque_rgb(image)
    pixels = [rgb.getpixel(point) for point in points]
    strip = Image.new("RGB", (len(points), 1))
    strip.putdata(pixels)
    luma = list(strip.convert("L").tobytes())
    h, s, _ = strip.convert("HSV").split()
    saturation = list(s.tobytes())
    hue = [v if sat else None for v, sat in zip(h.tobytes(), saturation)]
    values = luma
    if channel == "min_rgb":
        values = [min(pixel) for pixel in pixels]
    elif channel == "darkness":
        values = [255 - value for value in luma]
    if focus is None:
        focus = values.index(max(values))
    band = _band(values, luma, saturation, focus, threshold, pitch, flank, reference)
    return dict(line=line, pitch_px=pitch, focus=focus, channel=channel, threshold=threshold,
                flank=flank, reference_px=reference, band=band, points=points, luma=luma,
                saturation=saturation, hue=hue, signal=values)


def measure(image, *, against=None, box=None, mask=None, line=None, **settings):
    """Compare a candidate against a baseline with the same sampling plan."""
    if against is not None:
        registered(image.size, against)
    if line is None and settings:
        raise ValueError("Section options require a line")
    if line is not None and "threshold" not in settings:
        raise ValueError("Supply a threshold for the section")

    def sample(frame):
        frame = opaque_rgb(frame)
        data = {}
        if box is not None or mask is not None or line is None:
            data["region"] = region(frame, box, mask=mask)
        if line is not None:
            data["section"] = section(frame, line, **settings)
        return data

    report = {"size": image.size}
    if against is not None:
        report["baseline"] = baseline = sample(against)
        if line is not None:
            settings["focus"] = baseline["section"]["focus"]
    report["candidate"] = candidate = sample(image)
    if against is not None:
        delta = report["delta"] = {}
        if "region" in candidate:
            for key in ("luma", "saturation"):
                delta[key + "_mean"] = candidate["region"][key]["mean"] - baseline["region"][key]["mean"]
        if line is not None:
            a, b = baseline["section"], candidate["section"]
            delta["signal"] = [y - x for x, y in zip(a["signal"], b["signal"])]
            widths = [s["band"] and s["band"]["width_px"] for s in (a, b)]
            delta["width_px"] = None if None in widths else widths[1] - widths[0]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=still)
    parser.add_argument("--against", type=still, help="Registered baseline")
    parser.add_argument("--box", type=int, nargs=4, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    parser.add_argument("--mask", type=still, help="Binary selection for region statistics only")
    parser.add_argument("--line", type=int, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    group = parser.add_argument_group("cross-section", argument_default=argparse.SUPPRESS)
    group.add_argument("--threshold", type=int)
    group.add_argument("--channel", choices=CHANNELS)
    group.add_argument("--focus", type=int, help="Zero-based sample index")
    group.add_argument("--flank", type=int, help="Samples on each side")
    group.add_argument("--reference", type=float, help="Reference length in pixels")
    try:
        print(json.dumps(measure(**vars(parser.parse_args())), allow_nan=False))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
