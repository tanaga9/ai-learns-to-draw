"""Compare recorded inputs offline. Group equality says nothing about output quality."""
from collections import defaultdict
from difflib import unified_diff
import json
from pathlib import Path
import re

from PIL import Image

from . import inspect


def _changes(before, after):
    diff = {}
    for key in ("prompt", "negative_prompt"):
        if before[key] != after[key]:
            diff[key] = list(unified_diff(before[key].split("\n"), after[key].split("\n"),
                                          fromfile="baseline", tofile="group", lineterm=""))
    a, b = before["settings"], after["settings"]
    settings = {k: {"before": a.get(k), "after": b.get(k)} for k in sorted(a.keys() | b.keys())
                if a.get(k) != b.get(k)}
    if settings:
        diff["settings"] = settings
    return diff


def compare_folder(folder, baseline=None):
    """Group direct children by parsed recipe except Seed. Keep unmatched originals visible."""
    root = Path(folder)
    groups = {}
    unknown = []
    sources = {}
    for path in sorted(root.iterdir()):
        if (path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}
                or path.is_symlink() or not path.is_file()):
            continue
        try:
            record = inspect(path)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            unknown.append(dict(file=path.name, reason="unreadable"))
            continue
        item = dict(file=path.name, sha256=record["sha256"])
        if "conflicting_keys" in record:
            if path.name == baseline:
                raise ValueError("The requested baseline has conflicting settings")
            unknown.append(dict(item, reason="conflicting_settings", conflicting_keys=record["conflicting_keys"]))
            continue
        if not record["found"]:
            unknown.append(dict(item, reason="no_record"))
            continue
        recipe = record["fields"]
        seed = recipe["settings"].pop("Seed", None)
        key = json.dumps(recipe, sort_keys=True, ensure_ascii=False)
        group = groups.setdefault(key, dict(id=len(groups) + 1, fields=recipe, files=[]))
        group["files"].append(dict(item, seed=seed))
        sources[path.name] = group

    if not sources and not unknown:
        raise ValueError("No supported files in directory")
    if baseline is not None and baseline not in sources:
        raise ValueError("Choose the filename of a readable record in this directory")
    baseline = baseline or next(iter(sources), None)
    if sources:
        ref = sources[baseline]
        for group in groups.values():
            seeds = defaultdict(list)
            for item in group["files"]:
                seed = item["seed"]
                if seed and re.fullmatch(r"[0-9]{1,10}", seed) and int(seed) < 2**32:
                    seeds[int(seed)].append(item["file"])
            group["unique_seeds"] = sorted(n for n, files in seeds.items() if len(files) == 1)
            group["repeated_seeds"] = [dict(seed=n, files=files) for n, files in sorted(seeds.items())
                                       if len(files) > 1]
            group["unknown_seed_count"] = len(group["files"]) - sum(map(len, seeds.values()))
        for group in groups.values():
            if group is ref:
                continue
            group["changes"] = _changes(ref["fields"], group["fields"])
            group["shared_unique_seeds"] = sorted(set(ref["unique_seeds"]) & set(group["unique_seeds"]))
    return dict(baseline=baseline, baseline_group=sources[baseline]["id"] if sources else None,
                groups=list(groups.values()), ungrouped=unknown)
