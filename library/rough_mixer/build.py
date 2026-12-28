"""Package registered sRGB roughs and optional silhouette masks for offline review."""
from base64 import b64decode, b64encode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import webbrowser

from PIL import Image, ImageChops, ImageFilter, ImageOps


def pack(image):
    data = BytesIO()
    image.save(data, "PNG")
    return "data:image/png;base64," + b64encode(data.getvalue()).decode("ascii")


def revision(payload):
    return "mix1-" + sha256(json.dumps(payload).encode()).hexdigest()[:16]


def build(destination, paths, *, title, detail, mattes=None):
    """Use opaque sRGB artwork. Detail is a normalized (cx, cy, zoom)."""
    if len(paths) != 3 or (mattes is not None and len(mattes) != 3):
        raise ValueError("Expected three registered inputs")
    x, y, zoom = detail
    if not (0 <= x <= 1 and 0 <= y <= 1 and 1 < zoom <= 100):
        raise ValueError("Expected normalized coordinates and zoom in (1, 100]")
    photos, fields = [], []
    for i, path in enumerate(paths):
        with Image.open(path) as src:
            if i == 0:
                frame = src.size
            if src.size != frame or src.convert("RGBA").getchannel("A").getextrema() != (255, 255):
                raise ValueError("All roughs must be opaque and have the same dimensions")
            photos.append(pack(src.convert("RGB")))
        if mattes is not None:
            mask = mattes[i]
            if mask.size != frame or mask.mode != "L":
                raise ValueError("Expected a grayscale mask at the source resolution")
            soft = mask.filter(ImageFilter.GaussianBlur(frame[0] * .016))
            edge = ImageChops.multiply(mask, ImageOps.invert(soft))
            fields.append(pack(Image.merge("RGB", (mask, soft, edge))))
    payload = dict(photos=photos, fields=fields, title=title, detail=detail, frame=frame)
    payload["revision"] = revision(payload)
    html = Path(__file__).with_name("mixer.html").read_text(encoding="utf-8")
    engine = Path(__file__).with_name("engine.cjs").read_text(encoding="utf-8")
    html = html.replace("/*__ENGINE__*/", engine)
    data = json.dumps(payload).replace("<", r"\u003c")
    Path(destination).write_text(html.replace("__MIX_DATA__", data), encoding="utf-8")
    return payload["revision"]


def read_selection(path):
    """A download is a candidate. Its source revision must match before use."""
    path = Path(path)
    if path.suffix.lower() == ".png":
        with Image.open(path) as image:
            if image.format != "PNG" or "RoughMixer" not in image.text:
                raise ValueError("Expected a settings PNG or a settings JSON file")
            text = image.text["RoughMixer"]
    else:
        text = path.read_text(encoding="utf-8")
    selection = json.loads(text)
    if not isinstance(selection, dict) or not isinstance(selection.get("settings"), dict):
        raise ValueError("Missing Rough Mixer settings")
    return selection


def check_guide_chunks(stream):
    """Only the structural chunks of a plain RGB guide may leave the mixer."""
    stream.seek(8)  # Pillow has already identified the PNG signature.
    while True:
        header = stream.read(8)
        length, kind = int.from_bytes(header[:4], "big"), header[4:]
        if kind == b"IEND" and length == 0:
            if len(stream.read(5)) == 4:  # final CRC and no trailing data
                return
            break
        if kind not in (b"IHDR", b"IDAT"):
            break
        stream.seek(length + 4, 1)
    raise ValueError("Use render to remove mixer settings and other metadata before cleanup")


def check_pixels(path, expected, *, guide=False):
    with Path(path).open("rb") as stream, Image.open(stream) as actual:
        if (actual.format != "PNG" or getattr(actual, "n_frames", 1) != 1
                or actual.size != expected.size
                or actual.convert("RGBA").tobytes() != expected.convert("RGBA").tobytes()):
            raise ValueError(f"Pixel mismatch in {path}")
        if guide:
            check_guide_chunks(stream)


def fit_guide(image, size):
    """Downsample the complete frame and centre it with repeated edge pixels."""
    if len(size) != 2 or any(type(n) is not int or not 0 < n <= limit
                             for n, limit in zip(size, image.size)):
        raise ValueError("Expected positive target dimensions no larger than the master")
    width, height = size
    content = ImageOps.contain(image, (width, height), Image.Resampling.LANCZOS)
    w, h = content.size
    if not w or not h:
        raise ValueError("Target too small to preserve the frame")
    left, top = (width - w) // 2, (height - h) // 2
    result = Image.new("RGB", (width, height))
    result.paste(content, (left, top))
    # Contain fills one dimension. An odd extra pixel goes to the right or bottom.
    for box, dest, extent in (
        ((0, 0, 1, h), (0, 0), (left, h)),
        ((w - 1, 0, w, h), (left + w, 0), (width - left - w, h)),
        ((0, 0, w, 1), (0, 0), (w, top)),
        ((0, h - 1, w, h), (0, top + h), (w, height - top - h)),
    ):
        if min(extent):
            result.paste(content.crop(box).resize(extent, Image.Resampling.NEAREST), dest)
    return result


def render(page, output, selection=None, *, sources=None, preview=None, verify=False,
           master=None, size=None):
    """Replay locally. Check embedded previews before writing a metadata-free guide."""
    if (master is None) != (size is None):
        raise ValueError("Provide both --master and --size for a fitted guide")
    if master is not None and sources is None:
        raise ValueError("Check all three sources for a fitted guide")
    html = Path(page).read_text(encoding="utf-8")
    marker = "const src = "
    start = html.index(marker) + len(marker)
    data, _ = json.JSONDecoder().raw_decode(html, start)
    tag = data.pop("revision")
    if revision(data) != tag or (selection is not None and selection.get("revision") != tag):
        raise ValueError("Rough Mixer revision mismatch")
    if len(data["photos"]) != 3 or len(data["fields"]) not in (0, 3):
        raise ValueError("Invalid input count")
    if sources is not None and len(sources) != 3:
        raise ValueError("Check all three sources in order")
    width, height = data["frame"]
    raw = bytearray()
    for i, url in enumerate(data["photos"] + data["fields"]):
        prefix, _, encoded = url.partition(",")
        if prefix != "data:image/png;base64":
            raise ValueError("Expected an embedded PNG")
        png = b64decode(encoded, validate=True)
        with Image.open(BytesIO(png)) as image:
            if image.size != (width, height):
                raise ValueError("Frame mismatch")
            rgba = image.convert("RGBA").tobytes()
        if sources is not None and i < 3:
            with Image.open(sources[i]) as current:
                if current.size != (width, height) or current.convert("RGBA").tobytes() != rgba:
                    raise ValueError("Rough changed since this mixer was built")
        raw.extend(rgba)
    args = dict(w=width, h=height)
    if selection is not None:
        args["settings"] = selection["settings"]
    result = subprocess.run(
        ["node", str(Path(__file__).with_name("render.cjs")), json.dumps(args, allow_nan=False)],
        input=raw, capture_output=True,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode().strip())
    image = Image.frombytes("RGBA", (width, height), result.stdout).convert("RGB")
    if preview is not None:
        check_pixels(preview, image)
    if master is not None:
        check_pixels(master, image, guide=True)
        image = fit_guide(image, size)
    if verify:
        check_pixels(output, image, guide=True)
    else:
        with Path(output).open("xb") as stream:
            image.save(stream, "PNG")
    return tag


def prepare(folder, paths, *, title="ラフの調整", detail=(.5, .5, 2.5), mattes=None, launch=True):
    """Start a new review round. Preserve existing pages and the unadjusted mean."""
    folder = Path(folder)
    page, mean = folder / "index.html", folder / "mean.png"
    if page.exists() or mean.exists():
        raise FileExistsError("Use a new review folder for a new round")
    folder.mkdir(parents=True, exist_ok=True)
    # A missing dependency or render failure should leave the round retryable.
    with TemporaryDirectory(dir=folder) as staging:
        draft = Path(staging) / page.name
        tag = build(draft, paths, title=title, detail=detail, mattes=mattes)
        render(draft, mean, sources=paths)
        draft.replace(page)
    if launch and not webbrowser.open(page.resolve().as_uri(), new=2):
        raise RuntimeError(f"Could not launch browser. Open {page} locally")
    return tag
