"""Offline comparisons of private reviewed requests and their unedited results."""
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from library.visual_review.candidates import Candidate, CandidateReview

from .client import check
from .images import embedded_seed, image_settings, inspect_image
from .workflow import project_case, review_digest


def read_json(path):
    check(path.is_file() and not path.is_symlink(), f"Missing or unsafe {path.name}")
    return json.loads(path.read_text(encoding="utf-8"))


def settings(review):
    # Compare guide content, not its location. Preserve the effective prompt, including triggers.
    return {**review["request"], "endpoint": review["endpoint"], "stack": review["stack"],
            "guide_sha256": review.get("guide_sha256"), "mask_sha256": review.get("mask_sha256")}


def seed_status(requested, returned):
    if returned is None:
        return "unknown"
    if requested == -1:
        return "random"
    return "match" if requested == returned else "mismatch"


def reviewed_case(folder, panel, *, for_comparison=True):
    """Read a prepared case and check any generation report against it."""
    review = read_json(folder / "prepared.json")
    values = settings(review)
    report = folder / "generation.json"
    evidence = {}
    if report.exists():
        evidence = read_json(report)
        check(evidence.get("review_sha256") == review_digest(review),
              f"Prepared request changed after generation for panel {panel}")
        check(evidence.get("image_sha256"), f"Missing image digest for panel {panel}")
        if for_comparison:
            check(not evidence.get("conflicting_keys"), f"Conflicting image settings for panel {panel}")
            recorded = evidence.get("seed")
            image_seed = evidence.get("image_seed")
            if "image_seed" not in evidence and recorded is not None:
                # Older reports kept only the preferred seed, even on a conflict.
                row = dict(panel=panel, size=[values["width"], values["height"]],
                           image_sha256=evidence["image_sha256"])
                image_seed = embedded_seed(image_settings(io.BytesIO(result_bytes(folder, row))))
            for seed in (evidence.get("api_seed"), image_seed):
                check(seed is None or (type(seed) is int and type(recorded) is int and seed == recorded),
                      f"Conflicting seed evidence for panel {panel}")
    return review, values, evidence


def cleanup_candidate(folder, case, key, panel, review, values, evidence):
    check(evidence, "Interactive review requires a generation report for each result")
    check(values["guide_sha256"] and "denoising_strength" in values, "Compare cleanups from one guide")
    row = dict(panel=panel, size=[values["width"], values["height"]], image_sha256=evidence["image_sha256"])
    model = review["stack"]["checkpoint"].replace("\\", "/").split("/")[-1]
    return Candidate(key, result_bytes(folder, row), model=model, strength=values["denoising_strength"],
                     seed=evidence.get("seed"), requested_seed=values["seed"],
                     source=case + ":" + review_digest(review))


def case_prompt(project, folder, review):
    """Show only the case text. Both adapter triggers and the case may span lines."""
    request = review["request"]
    prompt = request["prompt"].removesuffix("\n")
    if not review["stack"]["loras"]:
        return prompt
    if "prompt_start" in review:
        start = review["prompt_start"]
        check(type(start) is int and 0 < start < len(prompt) and prompt[:start].endswith(",\n"),
              "Invalid case prompt boundary")
        return prompt[start:]

    # Older snapshots have no boundary. Only use the original input when it
    # matches the end of the reviewed request, including the adapter separator.
    path = folder / "input.json"
    if (not path.exists() and folder.parent.is_relative_to(project)
            and folder.name == f'seed-{request["seed"]}'):
        path = folder.parent / "input.json"
    if path.is_file() and not path.is_symlink():
        try:
            source = read_json(path)
        except (OSError, ValueError):
            return ""
        text = source.get("prompt") if isinstance(source, dict) else None
        if isinstance(text, str) and text.strip() and prompt.endswith(",\n" + text.strip()):
            return text.strip()
    return ""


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
        review, values, evidence = reviewed_case(folder, i + 1)
        if i == 0:
            baseline = values
        changes = {k: [baseline.get(k), values.get(k)] for k in sorted(baseline.keys() | values.keys())
                   if values.get(k) != baseline.get(k)}
        returned = evidence.get("seed")
        rows.append(dict(panel=i + 1, case=str(folder.relative_to(project)), differences=changes,
                         requested_seed=values["seed"], returned_seed=returned,
                         seed_status=seed_status(values["seed"], returned),
                         lora_hashes=evidence.get("lora_hashes"), image_sha256=evidence.get("image_sha256"),
                         size=[values["width"], values["height"]]))
        if interactive:
            check(values["guide_sha256"] == baseline["guide_sha256"], "Compare cleanups from one guide")
            key = ids[i] if ids is not None else f"{i + 1:02}"
            candidates.append(cleanup_candidate(folder, rows[-1]["case"], key, i + 1, review, values, evidence))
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
