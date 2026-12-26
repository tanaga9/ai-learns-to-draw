"""Offline comparisons of private reviewed requests and their unedited results."""
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .client import check
from .images import inspect_image
from .workflow import project_case, review_digest


def read_json(path):
    check(path.is_file() and not path.is_symlink(), f"Missing or unsafe {path.name}")
    return json.loads(path.read_text(encoding="utf-8"))


def settings(review):
    # Compare guide content, not its location. Preserve the effective prompt, including triggers.
    return {**review["request"], "endpoint": review["endpoint"], "stack": review["stack"],
            "guide_sha256": review.get("guide_sha256")}


def seed_status(requested, returned):
    if returned is None:
        return "unknown"
    if requested == -1:
        return "random"
    return "match" if requested == returned else "mismatch"


def compare(private, cases, *, sheet=False):
    """Compare each case to the first one. No profile, server or inferred visual verdict."""
    private = Path(private).resolve()
    folders = [project_case(private, p) for p in cases]
    check(len(set(folders)) == len(folders) >= 2, "Choose at least two distinct cases")
    project = private.joinpath(*folders[0].relative_to(private).parts[:2])
    check(all(p.is_relative_to(project) for p in folders), "Use cases from one project")
    rows = []
    for i, folder in enumerate(folders):
        review = read_json(folder / "prepared.json")
        values = settings(review)
        if i == 0:
            baseline = values
        changes = {k: [baseline.get(k), values.get(k)] for k in sorted(baseline.keys() | values.keys())
                   if values.get(k) != baseline.get(k)}
        report = folder / "generation.json"
        evidence = {}
        if report.exists():
            evidence = read_json(report)
            check(evidence.get("review_sha256") == review_digest(review),
                  f"Prepared request changed after generation for panel {i + 1}")
            check(evidence.get("image_sha256"), f"Missing image digest for panel {i + 1}")
        returned = evidence.get("seed")
        rows.append(dict(panel=i + 1, case=str(folder.relative_to(project)), differences=changes,
                         requested_seed=values["seed"], returned_seed=returned,
                         seed_status=seed_status(values["seed"], returned),
                         lora_hashes=evidence.get("lora_hashes"), image_sha256=evidence.get("image_sha256"),
                         size=[values["width"], values["height"]]))
    result = {"cases": rows}
    if sheet:
        out = folders[0] / "comparison.png"
        render_sheet(folders, rows, out)
        result["sheet"] = str(out)
    return result


def render_sheet(folders, rows, out):
    """One full-frame scale across all panels. Never crop or align by subject."""
    width, height = rows[0]["size"]
    check(all(row["size"] == [width, height] for row in rows), "Sheet requires equal frame sizes")
    check(all(type(n) is int and 256 <= n <= 2048 and n % 8 == 0 for n in (width, height)),
          "Invalid dimensions")
    scale = min(1, 720 / width, 720 / height)
    w, h = round(width * scale), round(height * scale)
    cell = max(256, w)
    canvas = Image.new("RGB", (2 * cell + 24, ((len(rows) + 1) // 2) * (h + 44) + 8), "#141c29")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=19)
    for i, (case, row) in enumerate(zip(folders, rows)):
        files = list(case.glob("result.*"))
        check(len(files) == 1 and files[0].is_file() and not files[0].is_symlink(),
              f"Expected one regular image for panel {i + 1}")
        raw = files[0].read_bytes()
        if row["image_sha256"] is not None:
            check(hashlib.sha256(raw).hexdigest() == row["image_sha256"],
                  f"Result changed after generation for panel {i + 1}")
        inspect_image(raw, (width, height))
        x, y = 8 + i % 2 * (cell + 8), 8 + i // 2 * (h + 44)
        seed = row["returned_seed"]
        label = f"{i + 1:02}    Seed {seed if seed is not None else '?'}"
        mismatch = row["seed_status"] == "mismatch"
        if mismatch:
            label += "  !"
        draw.text((x + 4, y + 5), label, fill="#ffc983" if mismatch else "#f2f6ff", font=font)
        with Image.open(io.BytesIO(raw)) as image:
            panel = image.convert("RGBA").resize((w, h), Image.Resampling.LANCZOS)
            canvas.paste(panel, (x + (cell - w) // 2, y + 36), panel)
    with out.open("xb") as f:
        canvas.save(f, "PNG")
