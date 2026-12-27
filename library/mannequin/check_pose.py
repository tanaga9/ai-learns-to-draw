"""Blender background regression checks using a generated two-link arm."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose_panel import rotation_step
from pose_tools import PREFIX, PROFILE, Pose, intersections, restore, snapshot, surface


def fixture():
    assert bpy.app.background and not bpy.data.filepath, "Run in a fresh background process"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    rig = bpy.data.objects.new("Arm", bpy.data.armatures.new("Test"))
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail in [
        ("upper", (0, 0, 1), (0.2, 0, 0.55)),
        ("lower", (0.2, 0, 0.55), (0, 0, 0.1)),
        ("target", (0, 0, 0.1), (0, 0.1, 0.1)),
    ]:
        b = rig.data.edit_bones.new(name)
        b.head, b.tail = head, tail
        if name == "lower":
            b.parent = rig.data.edit_bones["upper"]
            b.use_connect = True
    bpy.ops.object.mode_set(mode="OBJECT")
    c = rig.pose.bones["lower"].constraints.new("IK")
    c.target = rig
    c.subtarget = "target"
    c.chain_count = 2
    c.use_stretch = False
    rig[PROFILE] = json.dumps(
        {
            "controls": {"tip": "target"},
            "chains": {"tip": "lower"},
            "regions": {k: {"control": "tip", "guard": "pad"} for k in ("pad", "edge")},
        }
    )
    mesh = bpy.data.meshes.new("Pad")
    mesh.from_pydata([(-0.1, 0, 0.02), (0.1, 0, 0.04), (0, 0.1, 0.04)], [], [(0, 1, 2)])
    obj = bpy.data.objects.new("Pad", mesh)
    scene.collection.objects.link(obj)
    obj.parent = rig
    obj[PROFILE] = True
    obj.vertex_groups.new(name="target").add([0, 1, 2], 1.0, "REPLACE")
    obj.modifiers.new("Armature", "ARMATURE").object = rig
    for key, values in (("pad", [1.0, 1.0, 1.0]), ("edge", [0.0, 1.0, 0.0])):
        mesh.attributes.new(PREFIX + key, "FLOAT", "POINT").data.foreach_set("value", values)
    rig.location = (0.12, -0.32, 0.005)
    rig.rotation_euler.z = 0.3
    scene.unit_settings.scale_length = 0.5
    return Pose(rig)


def reject(pose, operation):
    initial = snapshot(pose.rig)
    try:
        operation()
    except ValueError:
        assert snapshot(pose.rig) == initial
    else:
        raise AssertionError("Expected rollback")


def main():
    p = fixture()
    assert rotation_step("head", False)
    assert not rotation_step("L.knee", True)
    assert not rotation_step("L.hand", False) and rotation_step("L.hand", True)
    broken = snapshot(p.rig)
    broken["upper"][0][1] = 0.2
    broken["lower"][2] = "INVALID"
    reject(p, lambda: restore(p.rig, broken))
    broken["lower"] = snapshot(p.rig)["lower"]
    broken["lower"][0][0] = float("nan")
    reject(p, lambda: restore(p.rig, broken))
    assert abs(p.measure()["pad"] - 12.5) < 0.05
    reject(p, lambda: p.fit(["edge"]))
    reject(p, lambda: p.fit(["pad", "edge"]))
    reject(p, lambda: p.move({"tip": (4, 0, 0)}))
    reject(p, lambda: p.fit(["pad"], gap_mm=float("nan")))
    target = p.position("tip") + Vector((0.02, 0.015, 0.04))
    p.move({"tip": target})
    assert (p.position("tip") - target).length < 1e-5
    p.rotate("tip", "Z", 5)
    p.fit(["edge"], tilt=True, height=0.015)
    reading = p.measure(height=0.015)
    assert abs(reading["edge"] - 0.5) <= 0.25 and reading["pad"] >= -0.25, reading
    assert not p.inspect(collisions=True)["crossings"]
    mesh = bpy.data.meshes.new("Crossing")
    mesh.from_pydata(
        [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0.25, 0.25, 1), (0.25, 0.25, -1), (0.75, 0.2, 0)],
        [],
        [(0, 1, 2), (3, 4, 5)],
    )
    obj = bpy.data.objects.new("Crossing", mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    assert intersections(*surface(obj))
    print("Static pose checks passed")


if __name__ == "__main__":
    main()
