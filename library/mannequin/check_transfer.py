"""Exercise a prepared static editor in background mode, without a trained model."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pose_tools import START, Pose, restore, snapshot
from transfer_pose import FRONT, SIDES, transfer, transfer_and_save


def main():
    if not bpy.app.background:
        raise ValueError("Run on an approved editor copy in background mode")
    rig = bpy.context.object
    p = Pose(rig)
    restore(rig, json.loads(rig[START]))
    initial = snapshot(rig)
    camera = Matrix.Rotation(0.47, 3, "Z") @ FRONT

    def heads():
        return {
            side + k: rig.matrix_world @ p.bones[side + k].head
            for side in SIDES
            for k in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot")
        }

    positions = heads()
    # Express the same asymmetric body in two camera frames.
    positions["LeftHand"] += Vector((0.12, -0.15, 0.21))

    def observation(rot):
        return {
            "schema": "camera-pose/1",
            "points": {
                k: {"xyz": list(rot.transposed() @ v), "score": 1} for k, v in positions.items()
            },
        }

    report = transfer(rig, observation(camera), camera)
    first = heads()
    assert max(report["ik_error_mm"].values()) < 1
    assert abs(report["lowest_mm"] - 0.5) < 0.1
    assert not report["review_joints"]
    for side in SIDES:
        for start, end in (("Arm", "ForeArm"), ("ForeArm", "Hand"), ("UpLeg", "Leg"), ("Leg", "Foot")):
            a, b = side + start, side + end
            intended = positions[b] - positions[a]
            actual = first[b] - first[a]
            assert intended.angle(actual) < 0.12, (a, intended, actual)
    transfer(rig, observation(FRONT))
    assert max((first[k] - v).length for k, v in heads().items()) < 0.0001
    before = snapshot(rig)
    for kind in ("absent", "coincident", "nonfinite"):
        data = observation(FRONT)
        points = data["points"]
        if kind == "absent":
            del points["LeftArm"]
        elif kind == "coincident":
            points["RightFoot"] = points["RightLeg"]
        else:
            points["LeftHand"]["xyz"][1] = float("nan")
        try:
            transfer(rig, data)
        except ValueError:
            assert before == snapshot(rig)
        else:
            raise AssertionError(kind)
    restore(rig, initial)
    data = observation(FRONT)
    data.update(backend="test", image_sha256="0" * 64, model_sha256="1" * 64)
    with TemporaryDirectory() as directory:
        existing = Path(directory) / "existing.json"
        existing.write_text("keep", encoding="utf-8")
        for path in (existing, Path(directory) / "missing" / "candidate.json"):
            try:
                transfer_and_save(rig, data, FRONT, path)
            except (FileExistsError, FileNotFoundError):
                assert snapshot(rig) == initial
                assert existing.read_text(encoding="utf-8") == "keep"
            else:
                raise AssertionError("Expected a failed save")
    print("Pose transfer checks passed")


if __name__ == "__main__":
    main()
