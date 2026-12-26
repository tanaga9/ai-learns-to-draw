"""Offline comparisons of private reviewed requests and their unedited results."""
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from library.visual_review.candidates import Candidate, CandidateReview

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


def compare(private, cases, *, sheet=False, viewer=None, choices=None, ids=None,
            detail=(), language="en", pair=None):
    """Compare each case to the first one. No profile, server or inferred visual verdict."""
    private = Path(private).resolve()
    folders = [project_case(private, p) for p in cases]
    check(len(set(folders)) == len(folders) >= 2, "Choose at least two distinct cases")
    project = private.joinpath(*folders[0].relative_to(private).parts[:2])
    check(all(p.is_relative_to(project) for p in folders), "Use cases from one project")
    interactive = viewer is not None or choices is not None
    check(sum([sheet, viewer is not None, choices is not None]) <= 1, "Choose one comparison output")
    check(interactive or ids is None, "IDs require a viewer or returned choices")
    check(viewer is not None or (not detail and pair is None), "Details and initial pair require a viewer")
    check(ids is None or len(ids) == len(folders), "Provide one ID per case")
    candidates = []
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
        if interactive:
            check(evidence, "Interactive review requires a generation report for each result")
            check(values["guide_sha256"] and values["guide_sha256"] == baseline["guide_sha256"]
                  and "denoising_strength" in values, "Compare cleanups from one guide")
            model = review["stack"]["checkpoint"].replace("\\", "/").split("/")[-1]
            candidates.append(Candidate(
                ids[i] if ids is not None else f"{i + 1:02}", result_bytes(folder, rows[-1]),
                model=model, strength=values["denoising_strength"], seed=returned,
                requested_seed=values["seed"], source=(rows[-1]["case"] + ":" + review_digest(review))))
    if interactive:
        panel = CandidateReview(candidates)
        result = {"revision": panel.revision, "cases": {
            c.key: row["case"] for c, row in zip(candidates, rows)}}
        if choices is not None:
            result["choices"] = panel.validate(json.loads(choices))
            return result
        check(Path(viewer).name == viewer and viewer.endswith(".html"), "Give a local .html filename")
        scratch = project / "scratch"
        check(not scratch.is_symlink(), "Unsafe scratch directory")
        scratch.mkdir(exist_ok=True)
        out = scratch / viewer
        boxes = [(name, *map(int, coords)) for name, *coords in detail]
        panel.save(out, title="清書候補" if language == "ja" else "Cleanup candidates",
                   language=language, details=boxes, pair=pair)
        result["viewer"] = str(out)
        return result
    result = {"cases": rows}
    if sheet:
        out = folders[0] / "comparison.png"
        render_sheet(folders, rows, out)
        result["sheet"] = str(out)
    return result


def result_bytes(case, row):
    files = list(case.glob("result.*"))
    check(len(files) == 1 and files[0].is_file() and not files[0].is_symlink(),
          f"Expected one regular image for panel {row['panel']}")
    raw = files[0].read_bytes()
    if row["image_sha256"] is not None:
        check(hashlib.sha256(raw).hexdigest() == row["image_sha256"],
              f"Result changed after generation for panel {row['panel']}")
    inspect_image(raw, tuple(row["size"]))
    return raw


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
        raw = result_bytes(case, row)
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
