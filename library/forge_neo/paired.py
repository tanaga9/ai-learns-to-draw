"""Offline inpaint review from saved Forge cases. Never call the server."""
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from library.compositing import png, restore, save_restored, still, verify
from library.visual_review.candidates import CandidateReview, viewer_html
from .client import check
from .comparison import cleanup_candidate, reviewed_case
from .images import inspect_mask
from .workflow import project_case


def checked_bytes(path, digest):
    check(path.is_file() and not path.is_symlink(), "Missing or unsafe input")
    data = path.read_bytes()
    check(sha256(data).hexdigest() == digest, "Saved input changed after preparation")
    return data


def inputs(private, folder, label, *, for_comparison=True):
    review, values, evidence = reviewed_case(folder, label, for_comparison=for_comparison)
    check(values["mask_sha256"], "Expected an inpaint case")
    candidate = cleanup_candidate(folder, folder.relative_to(private).as_posix(), label, label,
                                  review, values, evidence)
    guide = Path(review["guide"])
    check(guide.resolve().is_relative_to(private), "Guide must remain private")
    name = review["mask"]
    check(Path(name).name == name, "Invalid mask filename")
    path = folder / name
    # Multi-seed submissions keep the single reviewed mask beside the batch input.
    if not path.exists() and folder.name == f'seed-{values["seed"]}' and not (folder / "input.json").exists():
        path = folder.parent / name
    raw = checked_bytes(path, values["mask_sha256"])
    inspect_mask(raw, (values["width"], values["height"]))
    guide = still(BytesIO(checked_bytes(guide, values["guide_sha256"])))
    return candidate, values, guide, still(BytesIO(candidate.raw)), still(BytesIO(raw))


def protect(private, case):
    private = Path(private).resolve()
    folder = project_case(private, case)
    _, _, guide, raw, mask = inputs(private, folder, "protected", for_comparison=False)
    return save_restored(folder / "restored", guide, raw, mask)


def pairs(private, left, right, viewer=None, *, language="en", detail=(), choices=None):
    """One recipe per side. Reconstruct matched protected views from checked inputs."""
    private = Path(private).resolve()
    folders = [project_case(private, p) for p in [*left, *right]]
    check(len(left) == len(right) > 0 and len(set(folders)) == len(folders),
          "Use two equal sets of distinct cases")
    project = private.joinpath(*folders[0].relative_to(private).parts[:2])
    check(all(p.is_relative_to(project) for p in folders), "Use one project")
    check((viewer is None) != (choices is None), "Choose one viewer or a returned selection")
    if viewer is not None:
        check(Path(viewer).name == viewer and viewer.endswith(".html"), "Use a local .html name")
    recipes, sides = [], []
    for side, paths in zip("AB", (folders[:len(left)], folders[len(left):])):
        by_seed = {}
        for number, folder in enumerate(paths, 1):
            candidate, values, guide, raw, mask = inputs(private, folder, f"{side}{number}")
            seed = candidate.seed
            check(type(seed) is int and seed == candidate.requested_seed and 0 <= seed < 2**32,
                  "Explicit and returned seeds must match")
            check(seed not in by_seed, "Duplicate seed on one side")
            recipe = {k: v for k, v in values.items() if k != "seed"}
            if not by_seed:
                recipes.append(recipe)
            check(recipe == recipes[-1], "Within a side vary only the seed")
            data = png(restore(guide, raw, mask))
            report = verify(guide, raw, mask, still(BytesIO(data)))
            check(not report["protected_drift"] and not report["editable_drift"], "Restore failed")
            by_seed[seed] = (replace(candidate, key=f"{side}-{seed}", raw=data),
                             dict(case=folder.relative_to(project).as_posix(), **report))
        sides.append(by_seed)

    a, b = recipes
    for field in ("guide_sha256", "mask_sha256", "width", "height"):
        check(a[field] == b[field], "Use the same guide, mask and frame for both sides")
    check(sides[0].keys() == sides[1].keys(), "Unpaired seed")
    rows, results = [], []
    for seed in sorted(sides[0]):
        (first, one), (second, two) = [side[seed] for side in sides]
        rows.extend((first, second))
        results.append(dict(seed=seed, left=one, right=two))
    review = CandidateReview(rows)
    result = dict(revision=review.revision, pairs=results,
                  changed_fields=sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k)))
    if choices is not None:
        return dict(result, choices=review.validate(json.loads(choices)))
    title = "同じシードで比較・保護領域を復元" if language == "ja" else "Matched seeds · Protected copies"
    boxes = [(label, *map(int, box)) for label, *box in detail]
    data = review.page_data(title=title, language=language, details=boxes)
    data["pairedSeeds"] = True
    scratch = project / "scratch"
    check(not scratch.is_symlink(), "Unsafe scratch directory")
    scratch.mkdir(exist_ok=True)
    out = scratch / viewer
    with out.open("x", encoding="utf-8") as stream:
        stream.write(viewer_html(data))
    return dict(result, viewer=str(out))
