"""Build a local, self-contained comparison from one set of full-frame stills."""
import base64
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

from PIL import Image


@dataclass(frozen=True)
class Candidate:
    key: str
    raw: bytes
    model: str | None = None
    strength: float | None = None
    seed: int | None = None
    requested_seed: int | None = None
    # Opaque provenance contributes to the revision but never enters the page.
    source: str = ""


def _json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def viewer_html(data):
    template = Path(__file__).with_name("candidates.html").read_text(encoding="utf-8")
    return template.replace("/*DATA*/", _json(data).replace("<", "\\u003c"))


def _png(image):
    buffer = BytesIO()
    image.save(buffer, "PNG", compress_level=2)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def _previews(raw, frame):
    with Image.open(BytesIO(raw), formats=["PNG", "JPEG", "WEBP"]) as original:
        if original.size != frame or getattr(original, "n_frames", 1) != 1:
            raise ValueError("Use same-size still images")
        if original.getexif().get(274, 1) != 1:
            raise ValueError("Normalize image orientation before comparing")
        # Preserve decoded samples. Leave comments, EXIF, profiles and prompts behind.
        image = original.convert("RGBA")
        image.info.clear()
    full = _png(image)
    image.thumbnail((320, 320), Image.Resampling.LANCZOS)
    return dict(full=full, thumb=_png(image))


class CandidateReview:
    """Pair and mark alternatives. A returned shortlist never grants approval."""

    def __init__(self, candidates):
        self.candidates = tuple(candidates)
        self.rows = []
        sources = []
        if len(self.candidates) < 2:
            raise ValueError("Choose at least two candidates")
        for item in self.candidates:
            if not isinstance(item.key, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,39}", item.key):
                raise ValueError("Use short alphanumeric candidate IDs")
            if item.model is not None and (not isinstance(item.model, str) or not item.model.strip()):
                raise ValueError("Expected a model label")
            if item.strength is not None and (type(item.strength) not in (int, float)
                                               or not 0 <= item.strength <= 1):
                raise ValueError("Invalid strength")
            for seed, low in ((item.seed, 0), (item.requested_seed, -1)):
                if seed is not None and (type(seed) is not int or not low <= seed < 2**32):
                    raise ValueError("Invalid seed")
            self.rows.append(dict(id=item.key, model=item.model, strength=item.strength,
                                  seed=item.seed, requested=item.requested_seed))
            sources.append((item.source, sha256(item.raw).hexdigest()))
        self.ids = {item.key for item in self.candidates}
        if len(self.ids) != len(self.rows):
            raise ValueError("Use unique candidate IDs")
        self.revision = sha256(_json([self.rows, sources]).encode()).hexdigest()[:16]

    def validate(self, choices):
        """Check the copied pair and mutually exclusive marks against this exact set."""
        fields = ("pair", "favorite", "hold", "skip")
        if (not isinstance(choices, dict) or choices.keys() != {"revision", *fields}
                or choices["revision"] != self.revision):
            raise ValueError("Expected choices for this candidate revision")
        for field in fields:
            group = choices[field]
            if not isinstance(group, list) or any(type(k) is not str or k not in self.ids for k in group):
                raise ValueError(f"Invalid candidate IDs in {field}")
        marks = choices["favorite"] + choices["hold"] + choices["skip"]
        if len(choices["pair"]) != 2 or len(set(choices["pair"])) != 2 or len(marks) != len(set(marks)):
            raise ValueError("Choose a distinct pair and at most one mark per candidate")
        return choices

    def page_data(self, *, title, language, details=(), pair=None):
        if language not in ("en", "ja") or not title.strip():
            raise ValueError("Use a title and language en or ja")
        with Image.open(BytesIO(self.candidates[0].raw)) as first:
            width, height = first.size
        boxes = {}
        for label, x, y, w, h in details:
            if (not isinstance(label, str) or not label.strip() or label in boxes
                    or any(type(n) is not int for n in (x, y, w, h))
                    or min(x, y) < 0 or min(w, h) <= 0 or x + w > width or y + h > height):
                raise ValueError("Use unique labels and detail boxes inside the frame")
            boxes[label] = [x, y, w, h]
        pair = [item.key for item in self.candidates[:2]] if pair is None else list(pair)
        if len(pair) != 2 or len(set(pair)) != 2 or not set(pair) <= self.ids:
            raise ValueError("Choose two distinct candidate IDs for the initial pair")
        return dict(title=title, language=language, revision=self.revision, pair=pair,
                    width=width, height=height, details=boxes,
                    rows=[{**row, **_previews(item.raw, (width, height))}
                          for item, row in zip(self.candidates, self.rows)])

    def save(self, path, *, title="Cleanup", language="en", details=(), pair=None):
        """Write one new HTML file. Details are (label, x, y, width, height) in native pixels."""
        path = Path(path)
        if path.suffix.lower() != ".html":
            raise ValueError("Use an HTML path")
        html = viewer_html(self.page_data(title=title, language=language, details=details, pair=pair))
        with path.open("x", encoding="utf-8") as out:
            out.write(html)
