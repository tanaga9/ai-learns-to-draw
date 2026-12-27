"""Transfer camera-space joint directions to the standard static IK editor."""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pose_assets
from approval import require_layout_approval
from pose_tools import START, Pose, restore, snapshot

FRONT = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
SIDES = ("Left", "Right")


def unit(v):
    if not all(math.isfinite(x) for x in v) or v.length < 1e-6:
        raise ValueError("Missing or coincident joint directions")
    return v.normalized()


def frame(across, up):
    z = unit(up)
    y = unit(z.cross(across))
    return Matrix((y.cross(z), y, z)).transposed()


def turn(bone, delta):
    m = bone.matrix.copy()
    result = delta.to_4x4() @ m
    result.translation = m.translation
    bone.matrix = result
    bpy.context.view_layer.update()


def place(bone, position):
    m = bone.matrix.copy()
    m.translation = position
    bone.matrix = m
    bpy.context.view_layer.update()


def chain(p, side, arm, first, second):
    """Match two segment directions, preserving bone lengths and pole conventions."""
    a, b, target, bend = (
        ("Arm", "ForeArm", "hand", "elbow") if arm else ("UpLeg", "Leg", "foot", "knee")
    )
    upper = p.bones[side + a]
    lower = p.bones[side + b]
    tip = p.bones[p.controls[side[0] + "." + target]]
    pole = p.bones[p.controls[side[0] + "." + bend]]
    start = upper.head.copy()
    joint = start + unit(first) * upper.length
    end = joint + unit(second) * lower.length
    axis = unit(end - start)
    centre = start + axis * axis.dot(joint - start)
    radial = joint - centre
    if radial.length < 0.001:
        radial = axis.orthogonal()
    direction = unit(radial)
    # Leave a small bend at full extension to avoid an unstable pole.
    reach = upper.length + lower.length
    place(tip, start + axis * min((end - start).length, reach * 0.998))
    place(pole, centre + direction * reach * 0.65)
    # Read Blender's actual response to account for the rig-specific pole angle.
    for _ in range(2):
        v = lower.head - start
        actual = v - axis * axis.dot(v)
        if actual.length < 1e-6:
            break
        angle = math.atan2(axis.dot(actual.cross(direction)), actual.dot(direction))
        if abs(angle) < 0.001:
            break
        place(pole, centre + Quaternion(axis, angle) @ (pole.head - centre))


def ground(p):
    """Move the whole pose without asserting which surfaces support the subject."""
    root = p.bones["CTRL_Root"]
    offset = (0.5 - p.inspect()["lowest_mm"]) / p.mm
    place(root, root.head + p.rig.matrix_world.to_3x3().inverted() @ Vector((0, 0, offset)))


def solve(p, pts):
    bones = p.bones

    def centre(part):
        return (pts["Left" + part] + pts["Right" + part]) * 0.5

    def across(part):
        return pts["Left" + part] - pts["Right" + part]

    up = centre("Arm") - centre("UpLeg")
    pelvis = frame(across("UpLeg"), up)
    chest = frame(across("Arm"), up)
    neutral = frame(
        bones["LeftUpLeg"].head - bones["RightUpLeg"].head,
        bones["LeftArm"].head
        + bones["RightArm"].head
        - bones["LeftUpLeg"].head
        - bones["RightUpLeg"].head,
    )
    turn(bones["CTRL_Root"], pelvis @ neutral.transposed())
    turn(bones["Spine1"], chest @ pelvis.transposed())
    if {"LeftEar", "RightEar", "Nose"} <= pts.keys():
        forward = pts["Nose"] - centre("Ear")
        normal = forward.cross(across("Ear"))
        if normal.length > 1e-5:
            head = frame(across("Ear"), normal)
            # Ears and nose are unreliable in profile and under occlusion.
            delta = (head @ chest.transposed()).to_quaternion()
            if delta.w < 0:
                delta.negate()
            if delta.angle > math.radians(55):
                delta = Quaternion(delta.axis, math.radians(55))
            turn(bones["Head"], delta.to_matrix())
    for side in SIDES:
        for arm in (True, False):
            a, b, c = ("Arm", "ForeArm", "Hand") if arm else ("UpLeg", "Leg", "Foot")
            first = pts[side + b] - pts[side + a]
            second = pts[side + c] - pts[side + b]
            chain(p, side, arm, first, second)
            ctrl = bones[p.controls[side[0] + "." + c.lower()]]
            bone = bones[side + c]
            end = side + ("Index" if arm else "Toe")
            vec = pts.get(end, pts[side + c] + second) - pts[side + c]
            if vec.length < 0.01:
                vec = second
            base = bone.tail if arm else bones[side + "ToeBase"].tail
            turn(ctrl, unit(base - bone.head).rotation_difference(unit(vec)).to_matrix())
    ground(p)


def transfer(rig, record, rotation=FRONT):
    """Use a camera-to-world rotation only. Never read a reference rig or a matching pose."""
    if record.get("schema") != "camera-pose/1":
        raise ValueError("Unsupported landmark schema")
    p = Pose(rig)
    if rig.animation_data and rig.animation_data.action:
        raise ValueError("Use an unkeyed editor copy")
    to_local = rig.matrix_world.to_quaternion().inverted().to_matrix() @ rotation
    required = {s + k for s in SIDES for k in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot")}
    points = record["points"]
    if not required.issubset(points):
        raise ValueError("Missing body landmarks")
    pts = {}
    for name, point in points.items():
        v = Vector(point["xyz"])
        if len(v) != 3 or not all(math.isfinite(x) for x in v):
            raise ValueError("Invalid landmark")
        pts[name] = to_local @ v
    with p._transaction(1.0):
        restore(rig, json.loads(rig[START]))
        solve(p, pts)
        report = p.inspect()
        if not all(math.isfinite(n) for n in [report["lowest_mm"], *report["ik_error_mm"].values()]):
            raise ValueError("Non-finite IK solution")
        report["review_joints"] = [k for k, v in points.items() if v.get("score", 0) < 0.5]
        report["overlapping_ankles"] = (pts["LeftFoot"] - pts["RightFoot"]).length < 0.06
        return report


def transfer_and_save(rig, data, rotation, output):
    """Keep the candidate in the editor only if its pose record was saved."""
    require_layout_approval(output)
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Choose a new pose record path: {output}")
    source = {k: data[k] for k in ("backend", "image_sha256", "model_sha256")}
    source["rotation"] = [list(row) for row in rotation]
    before = snapshot(rig)
    report = transfer(rig, data, rotation)
    try:
        record = pose_assets.capture(
            rig,
            identifier=output.stem,
            title=output.stem,
            tags=["estimated", data["backend"]],
            source=source,
            notes="Candidate only. Inspect depth, intersections and contacts.",
        )
        record["checks"] = report
        pose_assets.save(output, record)
    except Exception:
        restore(rig, before)
        raise
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("estimation", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--camera", action="store_true", help="Use the active camera rotation")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if args.output.suffix.lower() != ".json":
        parser.error("Supply a new .json pose asset path")
    if bpy.data.filepath:
        require_layout_approval(bpy.data.filepath)
    if args.camera and not bpy.context.scene.camera:
        parser.error("The scene has no active camera")
    data = json.loads(args.estimation.read_text(encoding="utf-8"))
    rig = bpy.context.object
    rotation = (
        bpy.context.scene.camera.matrix_world.to_quaternion().to_matrix() if args.camera else FRONT
    )
    report = transfer_and_save(rig, data, rotation, args.output)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
