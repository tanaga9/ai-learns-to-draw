"""Validate a single image and report only the relevant generation evidence."""
import base64
import io
import json
import re

from PIL import Image

from library.compositing import stencil
from library.image_metadata import ConflictingSettings, parameters, parse

from .client import check

FORMATS = {"WEBP": "webp", "PNG": "png", "JPEG": "jpg"}


def inspect_image(raw, size=None):
    with Image.open(io.BytesIO(raw), formats=list(FORMATS)) as image:
        check(getattr(image, "n_frames", 1) == 1, "Expected one still image")
        if size is None:
            check(image.format == "PNG", "Guide must be PNG")
            check(image.getexif().get(274, 1) == 1, "Normalize guide orientation before preparation")
            check(all(256 <= n <= 2048 and n % 8 == 0 for n in image.size),
                  "Guide dimensions must be multiples of eight from 256 to 2048")
        else:
            check(image.size == size, "Unexpected result size")
        image.load()
        return image.size, FORMATS[image.format]


def inspect_mask(raw, size):
    """Accept one binary, full-frame grayscale stencil. White is editable."""
    with Image.open(io.BytesIO(raw), formats=["PNG"]) as image:
        check(image.size == size and getattr(image, "n_frames", 1) == 1,
              "Mask must be a single PNG matching the guide size")
        check(image.getexif().get(274, 1) == 1, "Normalize mask orientation before preparation")
        stencil(image, size)


def unpack(response, size):
    images = response["images"]
    check(isinstance(images, list) and len(images) == 1, "Expected one result")
    raw = base64.b64decode(re.sub(r"^data:image/[^;,]+;base64,", "", images[0]), validate=True)
    _, suffix = inspect_image(raw, size)
    return raw, suffix


def image_settings(source):
    try:
        text = parameters(source)
    except (OSError, ValueError, TypeError, AttributeError):
        return {}
    fields = parse(text) if isinstance(text, str) else None
    return fields["settings"] if fields else {}


def embedded_seed(settings):
    value = settings.get("Seed", "")
    return int(value) if re.fullmatch(r"[0-9]{1,10}", value) and int(value) < 2**32 else None


def evidence(path, info, adapters):
    conflicts = []
    try:
        settings = image_settings(path)
    except ConflictingSettings as exc:
        # Keep the original and write the report even when image evidence conflicts.
        conflicts = exc.keys
        settings = {}
    try:
        data = json.loads(info) if isinstance(info, str) else info
    except ValueError:
        data = None
    seeds = data.get("all_seeds") if isinstance(data, dict) else None
    api_seed = seeds[0] if isinstance(seeds, list) and len(seeds) == 1 else None
    if type(api_seed) is not int or not 0 <= api_seed < 2**32:
        api_seed = None
    image_seed = embedded_seed(settings)
    seed = api_seed if api_seed is not None else image_seed
    if image_seed is not None and image_seed != seed:
        seed = None
    hashes = next((v for k, v in settings.items() if k.casefold() == "lora hashes"), "").strip('"')
    entries = [s.strip().rpartition(":") for s in hashes.split(",")] if hashes else []
    results = {}
    for adapter in adapters:
        names = {name for key in ("name", "registered", "alias")
                 if isinstance(name := adapter.get(key), str) and name.strip()}
        found = {v.strip().lower() for k, _, v in entries if k.strip() in names}
        expected = adapter.get("hash")
        status = "unknown"
        if len(found) == 1:
            value = found.pop()
            if re.fullmatch("[0-9a-f]{8,64}", value):
                if expected is None:
                    status = "recorded_unverified"
                elif isinstance(expected, str) and re.fullmatch("[0-9a-fA-F]{64}", expected):
                    status = "match" if expected.lower().startswith(value) else "mismatch"
        results[adapter["name"]] = status
    report = dict(seed=seed, api_seed=api_seed, image_seed=image_seed, lora_hashes=results)
    if conflicts:
        report.update(seed=None, conflicting_keys=conflicts)
    return report
