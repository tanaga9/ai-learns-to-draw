"""Extract an opaque source through a soft matte, with optional flat-ground cleanup."""
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

from library.compositing import png, registered, still


def vision(source):
    """Optional Apple Vision path. All other operations work on saved mattes."""
    with tempfile.TemporaryDirectory() as temp:
        exe, output = Path(temp) / "foreground", Path(temp) / "matte.png"
        subprocess.run(["swiftc", str(Path(__file__).with_name("foreground.swift")),
                        "-o", str(exe)], check=True)
        subprocess.run([str(exe), str(Path(source).resolve()), str(output)], check=True)
        return still(output)


def extract(source, matte, *, ground=None, tolerance=0, min_gap=None):
    """Use supplied coverage. Only compare RGB distances when a ground is provided."""
    registered(source.size, matte)
    if matte.mode != "L" or "transparency" in matte.info:
        raise ValueError("Expected a grayscale coverage mask")
    if source.convert("RGBA").getchannel("A").getextrema() != (255, 255):
        raise ValueError("Start with an opaque source")
    if not 0 <= tolerance <= 442 or (min_gap is not None and min_gap < 1):
        raise ValueError("Invalid RGB distance or gap area")
    if ground is None and (tolerance or min_gap is not None):
        raise ValueError("Specify a background colour for gap removal")
    result = source.convert("RGBA")
    if ground is None:
        result.putalpha(matte)
        return result

    rgb = np.asarray(source.convert("RGB"), dtype=np.float32)
    bg = np.asarray(ground, dtype=np.float32)
    if bg.shape != (3,) or not np.all((bg >= 0) & (bg <= 255)):
        raise ValueError("Use a single RGB background colour")
    alpha = np.array(matte)
    # Reopen only connected ground unless enclosed gaps were explicitly requested.
    if tolerance or min_gap is not None:
        match = np.linalg.norm(rgb - bg, axis=2) <= tolerance
        labels, count = ndimage.label(match)
        remove = np.zeros(count + 1, dtype=bool)
        remove[labels[alpha == 0]] = True
        if min_gap is not None:
            remove |= np.bincount(labels.ravel(), minlength=count + 1) >= min_gap
        remove[0] = False
        alpha[remove[labels]] = 0

    # Undo the known ground contribution. Low coverage amplifies quantization noise.
    edge = (alpha > 0) & (alpha < 255)
    coverage = alpha[edge, None].astype(np.float32) / 255
    rgb[edge] = bg + (rgb[edge] - bg) / np.maximum(coverage, 0.08)
    rgb[alpha == 0] = 0
    result = Image.fromarray(np.clip(np.rint(rgb), 0, 255).astype(np.uint8))
    result.putalpha(Image.fromarray(alpha))
    return result


def save(folder, result, matte):
    output = Path(folder)
    output.mkdir(parents=True, exist_ok=False)
    for name, plane in (("input-mask", matte), ("alpha", result.getchannel("A")), ("cutout", result)):
        (output / f"{name}.png").write_bytes(png(plane))
    w, h = result.size
    preview = Image.new("RGB", (2 * w, h))
    for index, colour in enumerate(("#f7f8fc", "#182134")):
        panel = Image.new("RGB", (w, h), colour)
        panel.paste(result, mask=result.getchannel("A"))
        preview.paste(panel, (index * w, 0))
    (output / "check.png").write_bytes(png(preview))
