"""Read local generation evidence. Nothing here configures or contacts a model."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re

from PIL import Image


class ConflictingSettings(ValueError):
    """Different values for one or more keys in a single generation record."""

    def __init__(self, keys):
        super().__init__("Conflicting settings in the generation record")
        self.keys = sorted(keys)


def _text(value):
    if isinstance(value, str):
        return value.strip("\0")
    if not isinstance(value, bytes):
        return ""
    if value.startswith(b"UNICODE\0"):
        data = value[8:]
        encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-16-be"
        if encoding != "utf-16" and data[1:32:2].count(0) > data[:32:2].count(0):
            encoding = "utf-16-le"
        return data.decode(encoding, errors="replace").strip("\0")
    return value.removeprefix(b"ASCII\0\0\0").decode("utf-8", errors="replace").strip("\0")


def parameters(source):
    """Read a PNG parameters block or a generation record in an EXIF comment."""
    with Image.open(source, formats=["PNG", "JPEG", "WEBP"]) as image:
        image.load()
        if image.info.get("parameters"):
            return _text(image.info["parameters"])
        exif = image.getexif()
        for comment in (exif.get_ifd(34665).get(37510), exif.get(37510),
                        exif.get(270), image.info.get("comment")):
            text = _text(comment)
            if re.search(r"(?m)^Steps:\s*\d", text):
                return text
    return ""


def _fields(text):
    """Commas in quoted adapter hashes and nested options belong to the value."""
    start = depth = 0
    quoted = escaped = False
    for i, char in enumerate(text):
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == '"':
            quoted = not quoted
        elif not quoted:
            if char in "([{":
                depth += 1
            elif char in ")]}":
                depth = max(0, depth - 1)
            elif char == "," and not depth:
                yield text[start:i].strip()
                start = i + 1
    yield text[start:].strip()


def parse(text):
    """Preserve the prompt verbatim across lines. Leave missing records unknown."""
    text = text.replace("\r\n", "\n")
    matches = list(re.finditer(r"(?m)^Steps:\s*\d+", text))
    if not matches:
        return None
    start = matches[-1].start()
    body = text[:start].rstrip("\n")
    positive, _, negative = ("\n" + body).partition("\nNegative prompt:")
    settings = {}
    conflicts = set()
    for item in _fields(text[start:]):
        key, sep, value = item.partition(":")
        key, value = key.strip(), value.strip()
        if not sep or not key:
            continue
        if key in settings and settings[key] != value:
            conflicts.add(key)
        else:
            settings[key] = value
    if conflicts:
        raise ConflictingSettings(conflicts)
    return dict(prompt=positive.strip(), negative_prompt=negative.strip(), settings=settings)


def inspect(source, roles=None):
    """Keep prompt roles explicit. No adapter or phrase is inherited by default."""
    raw = Path(source).read_bytes()
    text = parameters(BytesIO(raw))
    digest = sha256(raw).hexdigest()
    try:
        fields = parse(text)
    except ConflictingSettings as exc:
        if roles:
            raise
        return dict(sha256=digest, found=False, fields=None, conflicting_keys=exc.keys)
    report = dict(sha256=digest, found=fields is not None, fields=fields)
    if fields is None:
        if roles:
            raise ValueError("No generation record to annotate")
        return report
    settings = fields["settings"]
    stack = {key: value for key, value in settings.items()
             if key in ("Model", "Model hash", "VAE", "VAE hash", "Lora hashes")
             or key.startswith("Module ")}
    groups = {key: [] for key in ("style", "lighting", "character", "composition")}
    if roles is not None:
        if not isinstance(roles, dict) or roles.keys() - groups.keys():
            raise ValueError("Unknown prompt group")
        for key, parts in roles.items():
            if not isinstance(parts, list) or any(
                    not isinstance(part, str) or not part.strip() or part not in fields["prompt"]
                    for part in parts):
                raise ValueError("Use a list of exact positive prompt fragments")
            groups[key] = parts
    report.update(model=stack, generation={k: v for k, v in settings.items() if k not in stack},
                  groups=groups, adapters=re.findall(r"<lora:[^<>\n]+>", fields["prompt"], re.I))
    return report
