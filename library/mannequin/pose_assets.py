"""Pose exchange and native one-frame assets for prepared Blender figures."""

import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Matrix
from pose_tools import restore, snapshot

SCHEMA = "drawing-pose/1"
IDENTIFIER = "drawing_pose_id"
SIGNATURE = "drawing_pose_rig"
CATEGORY = "drawing_pose_category"


def skeleton(rig):
    """Identify the rest skeleton independently of object name and placement."""
    return {
        b.name: [
            b.parent.name if b.parent else None,
            [round(x, 6) for row in b.matrix_local for x in row],
        ]
        for b in rig.data.bones
    }


def signature(rig):
    modes = {b.name: b.rotation_mode for b in rig.pose.bones}
    data = json.dumps([skeleton(rig), modes], sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()


def _check_identity(identifier, title):
    if not all(isinstance(s, str) and s.strip() and "\x00" not in s for s in (identifier, title)):
        raise ValueError("Supply a non-empty pose ID and title")


def category_filter(category):
    """Use a delimited token because the Blender shelf searches action names."""
    if (
        not isinstance(category, str)
        or any(c in category for c in "【】\n\r\x00")
        or category != category.strip()
    ):
        raise ValueError("Invalid pose category")
    token = f"【{category}】" if category else ""
    # The shelf's fixed UTF-8 buffer includes its terminating NUL.
    limit = bpy.types.AssetShelf.bl_rna.properties["search_filter"].length_max
    if limit and len(token.encode("utf-8")) >= limit:
        raise ValueError("Pose category is too long for the Blender shelf search")
    return token


def asset_name(record):
    token = category_filter(record.get("category", ""))
    return record["title"] + (f" {token}" if token else "")


def capture(rig, *, identifier, title, tags, source, contacts=(), notes="", category=""):
    """Capture the full static pose. Camera, materials and rig placement stay local."""
    _check_identity(identifier, title)
    category_filter(category)
    if isinstance(tags, str):
        raise TypeError("Supply a list of tags")
    return {
        "schema": SCHEMA,
        "id": identifier,
        "title": title,
        "category": category,
        "tags": list(tags),
        "source": source,
        "contacts": list(contacts),
        "notes": notes,
        "skeleton": skeleton(rig),
        "bones": snapshot(rig),
    }


def save(path, record):
    """Write a new revision. Never replace an existing pose."""
    data = json.dumps(record, ensure_ascii=False, allow_nan=False, indent=2)
    with Path(path).open("x", encoding="utf-8") as out:
        out.write(data + "\n")


def read(path):
    record = json.loads(Path(path).read_text(encoding="utf-8"))
    if record.get("schema") != SCHEMA:
        raise ValueError("Unsupported pose file")
    return record


def apply(rig, record):
    if record.get("schema") != SCHEMA or record["skeleton"] != skeleton(rig):
        raise ValueError("Pose schema or rest skeleton mismatch")
    restore(rig, record["bones"])


def extract(rig, path, *, identifier, title, tags, url, sha256, person=0, category=""):
    """Read embedded PoseLoom rig.json only. Validate before returning a pose."""
    path = Path(path).resolve()
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise ValueError("Source digest mismatch")
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        if "rig.json" not in src.texts:
            raise ValueError("No embedded rig.json")
        dst.texts = ["rig.json"]
    text = dst.texts[0]
    try:
        meta = json.loads(text.as_string())
    finally:
        bpy.data.texts.remove(text)
    if (
        meta["id"] != identifier
        or meta["units"] != "metres"
        or meta["up_axis"] != "Z"
        or meta["forward_axis"] != "-Y"
        or meta["schema_version"] != 2
    ):
        raise ValueError("Unexpected identity, schema or coordinate system")
    src = meta["rigs"][person]
    bones = {b["name"]: b for b in src["bones"]}
    if len(bones) != len(src["bones"]) or set(bones) != set(rig.pose.bones.keys()):
        raise ValueError("Different bone set")

    def matrix(rows):
        value = Matrix(rows)
        if (
            len(value) != 4
            or len(value[0]) != 4
            or not all(math.isfinite(x) for row in value for x in row)
        ):
            raise ValueError("Invalid bone matrix")
        return value

    for b in rig.data.bones:
        entry = bones[b.name]
        rest = matrix(entry["rest_matrix_local"])
        if entry["parent"] != (b.parent.name if b.parent else None) or any(
            abs(x) > 1e-5 for row in rest - b.matrix_local for x in row
        ):
            raise ValueError(f"Different rest skeleton at {b.name}")
    original = snapshot(rig)
    try:
        for name, entry in bones.items():
            rig.pose.bones[name].matrix_basis = matrix(entry["matrix_basis"])
        bpy.context.view_layer.update()
        # Compare evaluated rig-space transforms, including driven bones.
        for b in rig.pose.bones:
            delta = b.matrix - matrix(bones[b.name]["pose_matrix"])
            if max(abs(x) for row in delta for x in row) > 0.001:
                raise ValueError(f"Different evaluated pose at {b.name}")
        return capture(
            rig,
            identifier=identifier,
            title=title,
            category=category,
            tags=tags,
            source={
                "url": url,
                "sha256": sha256,
                "person": person,
                "license": meta["license"],
                "title": meta["name_ja"],
                "rig_version": src["rig_version"],
            },
        )
    finally:
        restore(rig, original)


def make_asset(rig, record, preview):
    """Create a pose action with a custom thumbnail, without binding it to the rig."""
    _check_identity(record.get("id"), record.get("title"))
    title = asset_name(record)
    preview = Path(preview).resolve(strict=True)
    if bpy.data.actions.get(title) or any(a.get(IDENTIFIER) == record["id"] for a in bpy.data.actions):
        raise ValueError(f"Duplicate pose: {title}")
    before = snapshot(rig)
    action = bpy.data.actions.new(title)
    try:
        if action.name != title:
            raise ValueError("Blender shortened or renamed the pose title")
        apply(rig, record)
        slot = action.slots.new("OBJECT", rig.name)
        layer = action.layers.new("Pose")
        bag = layer.strips.new(type="KEYFRAME").channelbag(slot, ensure=True)
        for b in rig.pose.bones:
            if b.rotation_mode != before[b.name][2]:
                raise ValueError(f"Rotation mode mismatch: {b.name}")
            rotation = {"QUATERNION": "rotation_quaternion", "AXIS_ANGLE": "rotation_axis_angle"}.get(
                b.rotation_mode, "rotation_euler"
            )
            for prop in ("location", rotation, "scale"):
                for i, value in enumerate(getattr(b, prop)):
                    curve = bag.fcurves.new(b.path_from_id(prop), index=i, group_name=b.name)
                    curve.keyframe_points.insert(1, value)
        action[IDENTIFIER] = record["id"]
        action[SIGNATURE] = signature(rig)
        action.asset_mark()
        info = action.asset_data
        info.description = record["notes"]
        tags = list(record["tags"])
        if category := record.get("category"):
            action[CATEGORY] = category
            if category not in tags:
                tags.append(category)
        for tag in tags:
            info.tags.new(tag)
        with bpy.context.temp_override(id=action):
            result = bpy.ops.ed.lib_id_load_custom_preview(filepath=str(preview))
        # Blender can report FINISHED even when decoding left an empty preview.
        if result != {"FINISHED"} or not action.preview or min(action.preview.image_size) <= 0:
            raise ValueError(f"Thumbnail failed to load: {preview.name}")
        return action
    except Exception:
        bpy.data.actions.remove(action)
        raise
    finally:
        restore(rig, before)


def apply_full(rig, action):
    """Ignore transient selection and preserve the artist's viewport controls."""
    if not action.asset_data or not action.get(IDENTIFIER):
        raise ValueError("Expected a prepared pose asset")
    if action.get(SIGNATURE) != signature(rig):
        raise ValueError("Pose skeleton or rotation modes differ")
    selected = [b for b in rig.pose.bones if b.select]
    before = snapshot(rig)
    try:
        for b in selected:
            b.select = False
        rig.pose.apply_pose_from_action(action, evaluation_time=1)
        bpy.context.view_layer.update()
    except Exception:
        restore(rig, before)
        raise
    finally:
        for b in selected:
            b.select = True


def install(rig, directory):
    """Install paired JSON/PNG files from a dedicated folder into the current scene."""
    files = sorted(Path(directory).glob("*.json"))
    if not files:
        raise ValueError("No pose records")
    added = []
    try:
        for path in files:
            added.append(make_asset(rig, read(path), path.with_suffix(".png")))
    except Exception:
        for action in added:
            bpy.data.actions.remove(action)
        raise
    return added
