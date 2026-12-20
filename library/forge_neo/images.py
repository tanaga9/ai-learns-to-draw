"""Validate a single image and report only the relevant generation evidence."""
import base64
import io
import json
import re

from PIL import Image

from .client import check

FORMATS = {"WEBP": "webp", "PNG": "png", "JPEG": "jpg"}


def inspect_image(raw, size=None):
    with Image.open(io.BytesIO(raw), formats=list(FORMATS)) as image:
        check(getattr(image, "n_frames", 1) == 1, "Expected one still image")
        if size is None:
            check(image.format == "PNG", "Guide must be PNG")
            check(all(256 <= n <= 2048 and n % 8 == 0 for n in image.size),
                  "Guide dimensions must be multiples of eight from 256 to 2048")
        else:
            check(image.size == size, "Unexpected result size")
        image.load()
        return image.size, FORMATS[image.format]


def unpack(response, size):
    images = response["images"]
    check(isinstance(images, list) and len(images) == 1, "Expected one result")
    raw = base64.b64decode(re.sub(r"^data:image/[^;,]+;base64,", "", images[0]), validate=True)
    _, suffix = inspect_image(raw, size)
    return raw, suffix


def parameters(path):
    with Image.open(path) as image:
        image.load()
        if image.info.get("parameters"):
            return image.info["parameters"]
        comment = image.getexif().get_ifd(34665).get(37510, b"")
        if comment.startswith(b"UNICODE\0"):
            return comment[8:].decode("utf-16-be")
        return comment.removeprefix(b"ASCII\0\0\0").decode("utf-8")


def evidence(path, info, adapters):
    try:
        text = parameters(path)
    except (OSError, ValueError, TypeError, AttributeError):
        text = ""
    settings = text.rpartition("\nSteps:")[-1] if isinstance(text, str) and "\nSteps:" in text else ""
    try:
        data = json.loads(info) if isinstance(info, str) else info
    except ValueError:
        data = None
    seeds = data.get("all_seeds") if isinstance(data, dict) else None
    seed = seeds[0] if isinstance(seeds, list) and len(seeds) == 1 else None
    if type(seed) is not int or not 0 <= seed < 2**32:
        match = re.search(r", Seed: ([0-9]{1,10})(?=,|$)", settings)
        seed = int(match[1]) if match and int(match[1]) < 2**32 else None
    hashes = re.search(r'Lora hashes: "([^"]*)"', settings, re.I)
    entries = [s.strip().rpartition(":") for s in hashes[1].split(",")] if hashes else []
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
    return {"seed": seed, "lora_hashes": results}
