"""Rebuild one private project's offline cleanup gallery from its ordered case list."""
import argparse
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from library.forge_neo.comparison import case_prompt, cleanup_candidate, read_json, reviewed_case
from .candidates import Candidate, CandidateReview, viewer_html


def local(project, name):
    path = project / name
    if Path(name).is_absolute() or path.is_symlink() or not path.resolve().is_relative_to(project):
        raise ValueError("Use project-relative paths inside this project")
    return path.resolve()


def load_item(project, item, number):
    key = item["id"]
    if "case" in item:
        folder = local(project, item["case"])
        review, values, evidence = reviewed_case(folder, number)
        candidate = cleanup_candidate(folder, item["case"], key, number, review, values, evidence)
        prompt = case_prompt(project, folder, review)
        return candidate, values["guide_sha256"], folder, prompt, values["negative_prompt"]
    image = local(project, item["image"])
    guide = sha256(local(project, item["guide"]).read_bytes()).hexdigest()
    candidate = Candidate(key, image.read_bytes(), model=item.get("model"), seed=item.get("seed"),
                          strength=item.get("strength"), source=item["image"])
    return candidate, guide, image, item.get("prompt", ""), item.get("negative_prompt", "")


def publish_gallery(state, saved, page, html):
    """Prepare both files locally and roll back the small index if publishing the page fails."""
    with TemporaryDirectory(dir=page.parent) as tmp:
        staged_state = Path(tmp) / state.name
        staged_page = Path(tmp) / page.name
        backup = Path(tmp) / "previous.json"
        staged_state.write_text(json.dumps(dict(sets=saved), indent=2), encoding="utf-8")
        staged_page.write_text(html, encoding="utf-8")
        staged_state.chmod(0o600)
        staged_page.chmod(0o600)
        if state.exists():
            backup.hardlink_to(state)
        staged_state.replace(state)
        try:
            staged_page.replace(page)
        except OSError:
            if backup.exists():
                backup.replace(state)
            else:
                state.unlink()
            raise


def gallery(private, project, *, choices=None):
    if choices is not None and not isinstance(choices, dict):
        raise ValueError("Expected a copied choices object")
    root = Path(private).resolve()
    project = Path(project).resolve()
    parts = project.relative_to(root).parts
    if len(parts) != 2 or parts[0] not in ("artworks", "studies"):
        raise ValueError("Use a private artwork or study project")
    manifest = read_json(project / "cleanup-gallery.json")
    language = manifest.get("language", "en")
    folder = local(project, "comparisons")
    state = folder / "cleanup-gallery-state.json"
    page = folder / "cleanup-gallery.html"
    if state.is_symlink() or page.is_symlink():
        raise ValueError("Unsafe gallery destination")
    previous = read_json(state)["sets"] if state.exists() else []
    if page.exists():
        with page.open("rb") as f:
            if not previous or f.readline() != b"<!doctype html>\n" or f.readline() != b"<!-- cleanup gallery -->\n":
                raise ValueError("Refusing to overwrite a different page")
    if not manifest["sets"] or len(manifest["sets"]) < len(previous):
        raise ValueError("Keep all existing gallery sets")
    seen, sources = set(), set()
    pages, saved, revisions = [], [], []
    checked = None
    for index, group in enumerate(manifest["sets"]):
        stage = group["stage"]
        if stage not in (1, 2) or type(stage) is not int:
            raise ValueError("Specify cleanup stage 1 or 2")
        candidates, metadata = [], []
        for number, item in enumerate(group["items"], 1):
            candidate, digest, source, prompt, negative = load_item(project, item, number)
            if number == 1:
                guide = digest
            if digest != guide:
                raise ValueError("Use one guide per gallery set")
            parent = item.get("parent")
            if parent is not None and parent not in seen:
                raise ValueError("Name an earlier candidate as parent")
            if candidate.key in seen or source in sources:
                raise ValueError("Use unique IDs and sources throughout the gallery")
            if not isinstance(prompt, str) or not isinstance(negative, str):
                raise ValueError("Use text for the prompt fields")
            seen.add(candidate.key)
            sources.add(source)
            meta = dict(parent=parent, prompt=prompt, negative=negative)
            identity = json.dumps([parts, index, stage, guide, candidate.source, meta], sort_keys=True)
            candidates.append(replace(candidate, source=identity))
            metadata.append(meta)

        review = CandidateReview(candidates)
        old = previous[index] if index < len(previous) else None
        marks = None
        saved_id = old["saved"] if old else uuid4().hex
        if old:
            prefix = CandidateReview(candidates[:old["count"]])
            if len(prefix.rows) != old["count"] or prefix.revision != old["revision"]:
                raise ValueError("Existing candidates changed. Restore the ordered list and append new IDs")
            if old["choices"]:
                marks = prefix.validate(old["choices"])
        if choices is not None and choices["revision"] == review.revision:
            checked = marks = review.validate(choices)
            # Returning to an earlier selection must not revive that save's browser draft.
            saved_id = uuid4().hex
        if marks:
            # Only the verified prefix can contribute marks. Added IDs remain neutral.
            marks = review.validate(dict(marks, revision=review.revision))
        saved.append(dict(revision=review.revision, count=len(candidates), choices=marks, saved=saved_id))
        revisions.append(dict(stage=stage, revision=review.revision, ids=[c.key for c in candidates]))
        data = review.page_data(title="清書ギャラリー" if language == "ja" else "Cleanup gallery",
                                language=language, details=group.get("details", ()),
                                pair=marks["pair"] if marks else None)
        for row, meta in zip(data["rows"], metadata):
            row.update(meta)
        data.update(stage=stage, choices=marks, saved=saved_id, scope=CandidateReview(candidates[:2]).revision)
        pages.append(data)
    if choices is not None and checked is None:
        raise ValueError("Expected choices for a current gallery revision")
    html = viewer_html(dict(sets=pages)).replace("<!doctype html>", "<!doctype html>\n<!-- cleanup gallery -->", 1)
    folder.mkdir(exist_ok=True)
    publish_gallery(state, saved, page, html)
    return dict(viewer=str(page), sets=revisions, choices=checked)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--choices", help="Validate and save the copied JSON for the current set")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        choices = json.loads(args.choices) if args.choices is not None else None
        if args.choices is not None and choices is None:
            raise ValueError("Expected a copied choices object")
        result = gallery(Path(__file__).resolve().parents[2] / "private", args.project, choices=choices)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
