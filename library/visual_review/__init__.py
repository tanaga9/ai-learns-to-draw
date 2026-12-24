"""Render matched review images for a local drawing agent."""
from hashlib import sha256
from importlib import import_module
from io import BytesIO
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageOps

from library.project_state.state import StateError, _verify_artifacts, load
from .geometry import ink_box

# Reuse the existing SVG library's native-pixel crop and difference conventions.
_review = import_module("library.python-svg.review")


def _source(root, project, key, revision):
    asset = project.artifacts.get(key)
    if not asset or type(revision) is not int or asset.revision != revision:
        raise StateError("unknown_revision", key, "Select a registered artifact and its current revision.")
    ids = {key}
    for name in reversed(project.order()):
        if name in ids:
            ids.update(project.artifacts[name].inputs)
    issues, local = _verify_artifacts(root, project, ids)
    if issues:
        raise StateError("unverified_artifact", next(iter(issues)), "Restore or register the expected files.")
    path = root / asset.path
    data = path.read_bytes()
    if sha256(data).hexdigest() != asset.sha256:
        raise StateError("unverified_artifact", key, "The file changed during inspection.")
    return data, path.suffix.lower(), (asset.frame.width, asset.frame.height), key in local


def _render(data, suffix, frame, scale):
    if suffix == ".svg":
        png = subprocess.run(
            ["rsvg-convert", "-z", str(scale)], input=data,
            capture_output=True, check=True, timeout=30,
        ).stdout
        with Image.open(BytesIO(png)) as image:
            rendered = image.convert("RGBA")
    elif suffix in (".png", ".webp", ".jpg", ".jpeg"):
        with Image.open(BytesIO(data)) as image:
            if image.size != frame or getattr(image, "n_frames", 1) != 1:
                raise ValueError("Use a single image at the recorded frame size.")
            rendered = image.convert("RGBA")
            if scale != 1:
                rendered = rendered.resize(tuple(n * scale for n in frame), Image.Resampling.NEAREST)
    else:
        raise ValueError("Use SVG, PNG, WebP or JPEG.")
    if rendered.size != tuple(n * scale for n in frame):
        raise ValueError("Rendered size differs from the recorded frame.")
    return rendered


def _paired(images, box=None, transform=None):
    pieces = [im.crop(box) if box else im for im in images]
    if transform:
        pieces = [transform(im) for im in pieces]
    width, height = pieces[0].size
    board = Image.new("RGBA", (width * len(pieces), height))
    for index, image in enumerate(pieces):
        board.paste(image, (index * width, 0))
    return board


def _xywh(box):
    x, y, right, bottom = box
    return x, y, right - x, bottom - y


def _overlay(frame, region, outside):
    rectangles = []
    for box, color in ((region, "#2277aa"), (outside, "#e64032")):
        if box is not None:
            x, y, w, h = box
            rectangles.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" stroke="{color}"/>')
    w, h = frame
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}"><g fill="none" stroke-width="2">'
            + "".join(rectangles) + "</g></svg>\n")


def inspect(root, artifact, revision, *, against=None, bounds=None, element=None,
            scale=2, context=24, mirror=False, grayscale=False, redline=False):
    """Inspect a registered revision, with an optional baseline before it."""
    try:
        return _inspect(Path(root).resolve(), artifact, revision, against, bounds,
                        element, scale, context, mirror, grayscale, redline)
    except (ValueError, OSError, subprocess.SubprocessError, Image.DecompressionBombError) as exc:
        # Avoid exposing external command arguments or absolute source paths.
        detail = str(exc) if type(exc) is ValueError else "Check image inputs, librsvg and project write access."
        raise StateError("inspection_failed", artifact, detail) from exc


def _inspect(root, artifact, revision, against, bounds, element, scale, context,
             mirror, grayscale, redline):
    if bounds is not None and element is not None:
        raise ValueError("Choose either native bounds or an SVG element ID.")
    if type(scale) is not int or not 1 <= scale <= 8 or type(context) is not int or context < 0:
        raise ValueError("Use an integer scale from 1 to 8 and nonnegative context.")
    project = load(root)
    entries = [against, (artifact, revision)] if against else [(artifact, revision)]
    sources = [_source(root, project, *entry) for entry in entries]
    frame = sources[-1][2]
    if any(src[2] != frame for src in sources):
        raise ValueError("Both versions must use the same native frame.")
    render_scale = scale if bounds is not None or element is not None else 1
    if frame[0] * frame[1] * render_scale**2 * len(sources) > 24_000_000:
        raise ValueError("Use a smaller crop scale or a smaller source frame.")
    if element is not None:
        if any(src[1] != ".svg" for src in sources):
            raise ValueError("Use numeric bounds for raster inputs.")
        boxes = [box for data, _, _, _ in sources if (box := ink_box(data, element, frame))]
        if not boxes:
            raise ValueError("Element has no bounds in the frame. Supply numeric bounds to inspect that area.")
        bounds = _xywh((min(b[0] for b in boxes), min(b[1] for b in boxes),
                        max(b[2] for b in boxes), max(b[3] for b in boxes)))
    detail = _review.bounds_box(bounds, scale, tuple(n * scale for n in frame)) if bounds is not None else None
    native = [_render(data, suffix, frame, 1) for data, suffix, _, _ in sources]
    # Premultiplication ignores hidden RGB while retaining alpha changes.
    visible = [im.convert("RGBa").split() for im in native]
    outside = None
    if against and bounds is not None:
        premultiplied = [Image.merge("RGBA", channels) for channels in visible]
        outside = _review.difference_bounds(*premultiplied, ignore=[bounds])
    wider = None
    views = {"whole": _paired(native)}
    if detail:
        x, y, w, h = bounds
        left, top = max(0, x - context), max(0, y - context)
        wider = (left, top, min(frame[0], x + w + context) - left,
                 min(frame[1], y + h + context) - top)
        enlarged = native if scale == 1 else [_render(data, suffix, frame, scale)
                                             for data, suffix, _, _ in sources]
        views["detail"] = _paired(enlarged, detail)
        views["context"] = _paired(enlarged, _review.bounds_box(wider, scale, enlarged[0].size))
    if mirror:
        views["mirror"] = _paired(native, transform=ImageOps.mirror)
    if grayscale:
        views["grayscale"] = _paired(native, transform=lambda im: ImageOps.grayscale(
            Image.alpha_composite(Image.new("RGBA", im.size, "#bdbdbd"), im)))

    scratch = root / "scratch"
    if scratch.is_symlink():
        raise StateError("unsafe_path", "scratch", "Use a real scratch directory inside the project.")
    scratch.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="review-", dir=scratch))
    outputs = {}
    try:
        for name, image in views.items():
            path = folder / f"{name}.png"
            image.save(path)
            outputs[name] = path.relative_to(root).as_posix()
        if redline:
            path = folder / "redline.svg"
            path.write_text(_overlay(frame, bounds, outside), encoding="utf-8")
            outputs["redline"] = path.relative_to(root).as_posix()
    except Exception:
        shutil.rmtree(folder)
        raise
    return {"panels": [{"artifact": key, "revision": rev} for key, rev in entries],
            "frame": frame, "bounds": bounds, "context_bounds": wider,
            "detail_scale": scale if detail else None, "views": outputs,
            "outside_change_checked": bool(against and bounds is not None),
            "outside_change_bounds": outside,
            "sharing": "local" if any(src[3] for src in sources) else "public",
            "external_requests": 0}
