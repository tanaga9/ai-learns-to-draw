"""Find project references by exact tags, purpose and sharing scope."""
from pathlib import Path
import subprocess
import unicodedata

from library.project_state.state import StateError, _goal, _verify_artifacts, artifact_closure, load

TAG_FIELDS = ("subject", "angle", "feature")


def _tag(value):
    return unicodedata.normalize("NFKC", value).strip().casefold()


def references(root, goal, use, destination, *, subject=(), angle=(), feature=(),
               limit=6, sheet=False):
    """Return permitted references for one goal and optionally render a local sheet."""
    if destination not in ("local", "public"):
        raise StateError("invalid_destination", goal, "Choose local or public.")
    if type(limit) is not int or not 1 <= limit <= 12:
        raise StateError("invalid_limit", goal, "Choose a result limit from 1 to 12.")
    if not isinstance(use, str) or not use.strip():
        raise StateError("invalid_use", goal, "Specify the intended use from the manifest.")

    root = Path(root).resolve()
    project = load(root)
    target = _goal(project, goal)
    requested = {field: {_tag(tag) for tag in tags}
                 for field, tags in zip(TAG_FIELDS, (subject, angle, feature))}
    private_sources = {ref.source for ref in project.references.values()
                       if ref.sharing == "local"}
    private_sources.update(key for key, asset in project.artifacts.items()
                           if asset.sharing == "local")

    candidates = []
    for name, ref in project.references.items():
        if use not in ref.permitted or use in ref.excluded:
            continue
        asset = project.artifacts[ref.source]
        if ref.source_revision != asset.revision:
            continue
        dependencies = artifact_closure(project, {ref.source})
        local = bool(dependencies & private_sources)
        if destination == "public" and local:
            continue
        if any(not needed.issubset({_tag(tag) for tag in getattr(ref, field)})
               for field, needed in requested.items()):
            continue
        linked = target.references.get(name) == use
        candidates.append((not linked, ref.crop is None, name, dependencies, local))

    results = []
    checked = {}
    for _, _, name, dependencies, local in sorted(candidates, key=lambda entry: entry[:3]):
        ref = project.references[name]
        asset = project.artifacts[ref.source]
        if ref.source not in checked:
            try:
                issues, _ = _verify_artifacts(root, project, dependencies)
                checked[ref.source] = not issues
            except StateError:
                checked[ref.source] = False
        if not checked[ref.source]:
            continue
        linked = target.references.get(name) == use
        reasons = ["permitted_use"]
        if linked:
            reasons.append("linked_to_goal")
        if any(requested.values()):
            reasons.append("exact_tags")
        if ref.crop:
            reasons.append("registered_crop")
        row = {
            "id": name, "source": ref.source, "source_revision": ref.source_revision,
            "path": asset.path, "frame": asset.frame.model_dump(),
            "crop": ref.crop.model_dump() if ref.crop else None,
            "sharing": "local" if local else "public",
            "use": use, "excluded": ref.excluded,
            "tags": {field: getattr(ref, field) for field in TAG_FIELDS},
            "match": reasons,
        }
        if destination == "local" and ref.reviewer:
            row["recorded_feedback"] = {"reviewer": ref.reviewer, "text": ref.feedback}
        results.append(row)
        if len(results) == limit:
            break

    path = None
    if sheet and results:
        from .sheet import contact_sheet

        try:
            path = contact_sheet(root, project, results)
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            raise StateError("sheet_failed", goal, "Check the selected image files and renderer.") from exc
    return {"goal": goal, "project_revision": project.revision, "use": use,
            "destination": destination, "results": results, "sheet": path,
            "sheet_sharing": ("local" if any(row["sharing"] == "local" for row in results)
                              else "public") if path else None, "external_requests": 0}
