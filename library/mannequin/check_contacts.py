"""Background checks on a prepared standard editor. No image or trained model needed."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pose_panel
from contacts import fit_contacts, separation
from pose_tools import START, Pose, restore, snapshot


def main():
    if not bpy.app.background:
        raise ValueError("Use a separate background process")
    rig = bpy.context.object
    p = Pose(rig)
    restore(rig, json.loads(rig[START]))
    start = snapshot(rig)
    feet = ("L.foot", "R.foot")
    pair = ("L.hand", "R.hand")
    for options in ({}, {"supports": feet, "pair": feet}, {"seat_mm": -1}, {"pair": pair[:1]}):
        try:
            fit_contacts(p, **options)
        except ValueError:
            assert snapshot(rig) == start
        else:
            raise AssertionError(options)
    p.move({k: p.position(k) + Vector((0, 0, 30 / p.mm)) for k in feet})
    raised = snapshot(rig)
    for bone, options in (
        (p.bones["CTRL_Root"], {"seat_mm": p.measure()["seat"] + 15}),
        # Fail on the second foot after the first foot has already moved.
        (p.bones[p.controls["R.foot"]], {"supports": feet}),
    ):
        locks = tuple(bone.lock_location)
        try:
            bone.lock_location = (True, True, True)
            fit_contacts(p, **options)
        except ValueError as exc:
            assert bone.name in str(exc) or "R.foot" in str(exc)
            assert snapshot(rig) == raised
        else:
            raise AssertionError(f"Moved locked control: {bone.name}")
        finally:
            bone.lock_location = locks
    pose_panel.register()
    scene = bpy.context.scene
    for k in feet:
        setattr(scene, pose_panel.floor_prop(k), True)
    assert bpy.ops.drawing.pose_action(action="batch") == {"FINISHED"}
    assert all(abs(p.measure()[k] - 0.5) < 0.3 for k in feet)
    before = separation(p, pair).length * p.mm
    report = fit_contacts(p, pair=pair)
    after = separation(p, pair).length * p.mm
    assert after < before and abs(after - report["contact_error_mm"]["touch"]) < 0.1
    assert max(p.residuals().values()) < 1
    restore(rig, start)
    height = p.measure()["seat"] + 15
    report = fit_contacts(p, seat_mm=height)
    assert abs(report["clearance_mm"]["seat"] - height - 0.5) < 1
    restore(rig, start)
    print("Batch contact checks passed")


if __name__ == "__main__":
    main()
