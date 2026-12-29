"""Prepare saved-camera guides and compare isolated rough passes entirely offline."""
import argparse
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageFilter, ImageOps

from library.project_state import StateError, gate, load, status
from library.project_state.production_log import after_write

EXPORT = Path(__file__).resolve().parents[1] / "mannequin" / "structure.py"
# Version 1 used viewport geometry and could retain Blender stamp metadata.
PACKET_VERSION = 2


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
        return h.hexdigest()


def inside(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or path == root:
        raise ValueError("Keep inputs and outputs in the owning project")
    return path


def binding(root, scene_id):
    approvals = gate(root, "rough")["approvals"]
    project = load(root)
    if not project.production.use_3d:
        raise ValueError("This comparison needs an approved 3D layout")
    key = project.production.render
    render = project.artifacts[key]
    if scene_id not in render.inputs:
        raise ValueError("Use the saved scene registered as an input to the approved render")
    scene = project.artifacts[scene_id]
    if not scene.path.lower().endswith(".blend"):
        raise ValueError("Use the approved .blend source")
    return dict(render=key, render_revision=render.revision, render_sha256=render.sha256,
                scene=scene_id, scene_revision=scene.revision, scene_sha256=scene.sha256,
                approvals=approvals, size=[render.frame.width, render.frame.height]), scene, render


def read_image(path, size):
    with Image.open(path) as im:
        if (list(im.size) != size or getattr(im, "n_frames", 1) != 1
                or im.getexif().get(274, 1) != 1):
            raise ValueError("Use one unrotated image at the original pixel dimensions")
        rgba = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(rgba, mask=rgba.getchannel("A"))
        return bg


def details(config, size):
    regions = config.get("details", {})
    if not isinstance(regions, dict):
        raise ValueError("details must map labels to [x, y, width, height]")
    for label, rect in regions.items():
        if (not label.strip() or not isinstance(rect, list) or len(rect) != 4
                or any(type(n) is not int for n in rect)):
            raise ValueError("Use a name and four integer pixel bounds per detail")
        x, y, w, h = rect
        if min(x, y) < 0 or min(w, h) < 1 or x+w > size[0] or y+h > size[1]:
            raise ValueError("Detail outside the approved frame")
    return regions


def change_rules(spec, stage):
    """Keep the order of the shared brief. Audit sees both production passes."""
    rules = spec.get("changes", [])
    if not isinstance(rules, list):
        raise ValueError("changes must be a list")
    selected = []
    for item in rules:
        if (not isinstance(item, dict) or set(item) - {"kind", "cue", "detail", "stage"}
                or item.get("kind") not in ("fixed", "adapt", "free", "exclude")
                or not isinstance(item.get("cue"), str) or not item["cue"].strip()
                or item.get("stage", "both") not in ("structure", "colour", "both")
                or ("detail" in item and (not isinstance(item["detail"], str)
                    or item["detail"] not in spec.get("details", {})))):
            raise ValueError("Invalid change rule. Check kind, cue, stage and detail")
        if stage == "audit" or item.get("stage", "both") in (stage, "both"):
            selected.append(item)
    return selected


def prepare(root, scene_id, config, out, blender):
    link, scene, render = binding(root, scene_id)
    source = inside(root, scene.path)
    reference = inside(root, render.path)
    spec = json.loads(inside(root, config).read_text())
    regions = details(spec, link["size"])
    change_rules(spec, "audit")
    dest = inside(root, out)
    if dest.exists():
        raise ValueError("Choose a fresh packet directory")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp) / "packet"
        folder.mkdir()
        mapping = folder / "mapping.json"
        mapping.write_text(json.dumps(spec, indent=2, allow_nan=False) + "\n")
        subprocess.run([blender, "-b", "--factory-startup", "--disable-autoexec",
                        "--python-exit-code", "1", "-P", str(EXPORT), "--",
                        str(source), str(mapping), str(folder)], check=True)
        projection = json.loads((folder / "projection.json").read_text())
        view = projection["view"]
        for key, field in [("camera", "camera"), ("frame_number", "frame")]:
            if key in render.settings and render.settings[key] != view[field]:
                raise ValueError("Saved camera or frame differs from the selected render")
        if projection["size"] != link["size"]:
            raise ValueError("Saved camera dimensions differ from the approved frame")
        if binding(root, scene_id)[0] != link:
            raise ValueError("Approval changed during export")
        # Keep the actual approved image. A Cycles pass render can differ in appearance.
        approved = read_image(reference, link["size"])
        approved.save(folder / "approved.png")
        for i, (x, y, w, h) in enumerate(regions.values(), 1):
            approved.crop((x, y, x+w, y+h)).resize(
                (2*w, 2*h), Image.Resampling.NEAREST).save(folder / f"detail-{i}.png")
        files = {}
        for path in sorted(folder.iterdir()):
            if path.suffix == ".png" and not path.stem.startswith("detail-"):
                read_image(path, link["size"])
            files[path.name] = digest(path)
        packet = dict(version=PACKET_VERSION, binding=link, files=files)
        (folder / "packet.json").write_text(json.dumps(packet, indent=2) + "\n")
        folder.rename(dest)
    after_write(root, [(dest / name, "saved-camera guides") for name in (*files, "packet.json")])
    return dest


def packet_data(root, packet):
    folder = inside(root, packet)
    index = inside(folder, "packet.json")
    data = json.loads(index.read_text())
    link = data["binding"]
    if data["version"] != PACKET_VERSION:
        raise ValueError("Prepare fresh guides with render-time geometry and disabled stamps")
    if binding(root, link["scene"])[0] != link:
        raise ValueError("Stale structure packet. Check the approved version")
    files = data["files"]
    for name in ("mapping.json", "projection.json", "approved.png"):
        if name not in files:
            raise ValueError("Incomplete structure packet")
    for name, sha in files.items():
        path = inside(folder, name)
        if path.parent != folder or path.name != name or digest(path) != sha:
            raise ValueError("Changed guide. Prepare another packet")
    return folder, data, digest(index)


def encode(image):
    stream = BytesIO()
    image.save(stream, format="PNG")
    return "data:image/png;base64," + base64.b64encode(stream.getvalue()).decode("ascii")


def edges(image):
    values = ImageOps.grayscale(image).filter(ImageFilter.GaussianBlur(1))
    return values.filter(ImageFilter.FIND_EDGES).point(lambda v: min(255, v * 5))


def check_review(review, packet_hash, drawing_hash, rules):
    if (not isinstance(review, dict) or review.get("stage") != "structure" or review.get("packet") != packet_hash
            or review.get("drawing") != drawing_hash or review.get("decision") != "keep"
            or not isinstance(review.get("observation"), str) or not review["observation"].strip()):
        raise ValueError("Review this exact structure against the current packet before colour")
    if rules and (review.get("changes") != rules or review.get("checks") != ["pass"] * len(rules)):
        raise ValueError("Resolve every structure change rule before colour")


def require_current_structure(root, source, drawing_hash):
    """A local receipt cannot override a global or pass-specific review."""
    project = load(root)
    path = source.relative_to(root).as_posix()
    part = next((key for key, asset in project.artifacts.items() if asset.path == path), None)
    matched = False
    for key, goal in project.goals.items():
        if key != "structure" and not key.startswith("structure_"):
            continue
        if part not in goal.parts and key != "structure":
            continue
        info = status(root, key)
        if info["revision"] != project.revision:
            raise StateError("revision_changed", key, "Recheck the current project revision.")
        if info["state"] != "keep":
            raise StateError("structure_review_required", key,
                             f"Resolve the current structure decision ({info['state']}) before colour.")
        if part in goal.parts:
            decisions = info["current_decisions"]
            visual = decisions.get("human") or decisions["agent"]
            if project.artifacts[part].sha256 != drawing_hash or part not in visual["request"]["evidence"]:
                raise StateError("structure_evidence_required", key, "Review and cite this exact drawing.")
            matched = True
    if not matched:
        raise StateError("unregistered_structure", "structure",
                         "Use a registered structure drawing from the current review.")


def checked_structure(root, structure, review, size, packet_hash, spec):
    source = inside(root, structure)
    raw = source.read_bytes()
    drawing_hash = hashlib.sha256(raw).hexdigest()
    check_review(json.loads(inside(root, review).read_text()), packet_hash, drawing_hash,
                 change_rules(spec, "structure"))
    require_current_structure(root, source, drawing_hash)
    return read_image(BytesIO(raw), size), drawing_hash


def verify(root, packet, structure, review):
    """Read-only check before starting colour. Does not record an approval."""
    folder, data, packet_hash = packet_data(root, packet)
    spec = json.loads((folder / "mapping.json").read_text())
    return checked_structure(root, structure, review, data["binding"]["size"], packet_hash, spec)[1]


def compare(root, packet, drawing, out, stage, structure=None, review=None):
    if stage not in ("structure", "colour", "audit"):
        raise ValueError("Invalid comparison stage")
    folder, data, packet_hash = packet_data(root, packet)
    link = data["binding"]
    spec = json.loads((folder / "mapping.json").read_text())
    projection = json.loads((folder / "projection.json").read_text())
    size = link["size"]
    candidate = inside(root, drawing)
    images = {}
    for name in data["files"]:
        if name.endswith(".png") and name != "render.png" and not name.startswith("detail-"):
            images[Path(name).stem] = read_image(folder / name, size)
    if stage == "colour":
        if not structure or not review:
            raise ValueError("Colour requires --structure and --review")
        images["structure"], structure_hash = checked_structure(root, structure, review, size, packet_hash, spec)
    drawing_hash = digest(candidate)
    images["drawing"] = read_image(candidate, size)
    if digest(candidate) != drawing_hash:
        raise ValueError("Drawing changed during inspection")
    if stage == "colour" and not ImageChops.difference(images["structure"], images["drawing"]).getbbox():
        raise ValueError("Use the separate colour pass. The displayed pixels are identical.")
    for name, colour in (("approved", "cyan"), ("drawing", "red")):
        images[name + "-edges"] = ImageOps.colorize(edges(images[name]), "black", colour)
    payload = dict(size=size, stage=stage, render=link["render"], revision=link["render_revision"],
                   changes=change_rules(spec, stage),
                   packet=packet_hash, drawing=drawing_hash, details=details(spec, size),
                   points=projection["points"], links=projection["links"],
                   images={k: encode(v) for k, v in images.items()})
    if stage == "colour":
        payload["structure"] = structure_hash
    template = Path(__file__).with_suffix(".html").read_text()
    text = json.dumps(payload, allow_nan=False).replace("<", r"\u003c")
    dest = inside(root, out)
    if dest.suffix != ".html":
        raise ValueError("Choose a new .html file")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("x", encoding="utf-8") as stream:
        stream.write(template.replace("/*STAGE*/", stage).replace("/*PAYLOAD*/", text))
    files = [(dest, f"{stage} comparison"), (candidate, f"{stage} drawing")]
    if stage == "colour":
        files.extend([(inside(root, structure), "structure drawing"),
                      (inside(root, review), "structure review")])
    after_write(root, files)
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    create = actions.add_parser("prepare")
    create.add_argument("--scene", required=True, dest="scene_id")
    create.add_argument("--config", required=True)
    create.add_argument("--blender", default="blender")
    show = actions.add_parser("compare")
    show.add_argument("--packet", required=True)
    show.add_argument("--drawing", required=True)
    show.add_argument("--stage", choices=["structure", "colour", "audit"], required=True)
    show.add_argument("--structure")
    show.add_argument("--review")
    confirm = actions.add_parser("verify")
    confirm.add_argument("root", type=Path)
    for key in ("packet", "structure", "review"):
        confirm.add_argument("--" + key, required=True)
    for command in (create, show):
        command.add_argument("root", type=Path)
        command.add_argument("--out", required=True)
    args = vars(parser.parse_args())
    args["root"] = args["root"].resolve()
    action = args.pop("action")
    try:
        print({"prepare": prepare, "compare": compare, "verify": verify}[action](**args))
    except (StateError, OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
