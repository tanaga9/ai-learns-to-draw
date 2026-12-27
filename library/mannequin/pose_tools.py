"""Static poses on an existing Blender IK rig. Run in Blender's Python."""

import json
import math
from contextlib import contextmanager

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

PROFILE = "drawing_pose_v1"
START = "drawing_pose_start"
MARK = "drawing_pose_bookmark"
PREFIX = "contact."


def snapshot(rig):
    """Keep the actual transform channels, including nonzero initial IK offsets."""
    return {
        b.name: [
            list(b.location),
            list(b.scale),
            b.rotation_mode,
            list(b.rotation_quaternion),
            list(b.rotation_euler),
            list(b.rotation_axis_angle),
        ]
        for b in rig.pose.bones
    }


def restore(rig, state):
    """Reject incomplete bookmarks without leaving a partially restored rig."""
    if not isinstance(state, dict) or set(rig.pose.bones.keys()) != set(state):
        raise ValueError("Pose and skeleton differ")
    before = snapshot(rig)
    try:
        _apply(rig, state)
    except (TypeError, ValueError, OverflowError, RuntimeError) as exc:
        _apply(rig, before)
        raise ValueError(f"Cannot restore pose: {exc}") from exc


def _apply(rig, state):
    for name, (position, scale, mode, quat, euler, axis) in state.items():
        if not all(
            math.isfinite(v) for channel in (position, scale, quat, euler, axis) for v in channel
        ):
            raise ValueError(f"Non-finite transform: {name}")
        bone = rig.pose.bones[name]
        bone.rotation_mode = mode
        bone.location, bone.scale = position, scale
        bone.rotation_quaternion, bone.rotation_euler, bone.rotation_axis_angle = quat, euler, axis
    bpy.context.view_layer.update()


def surface(mesh):
    """Sample the deformed, subdivided surface in world coordinates."""
    obj = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data = obj.data
    xyz = np.empty((len(data.vertices), 3), dtype=np.float32)
    data.vertices.foreach_get("co", xyz.ravel())
    world = np.asarray(obj.matrix_world)
    return data, xyz @ world[:3, :3].T + world[:3, 3]


def masks(data, names):
    weights = np.empty(len(data.vertices), dtype=np.float32)
    for name in names:
        attr = data.attributes.get(PREFIX + name)
        if not attr or attr.domain != "POINT" or attr.data_type != "FLOAT":
            raise ValueError(f"Missing contact mask: {name}")
        attr.data.foreach_get("value", weights)
        if not (weights >= 0.5).any():
            raise ValueError(f"Empty contact mask: {name}")
        yield name, weights >= 0.5


def intersections(data, xyz, limit=8):
    """Sample intersecting non-neighbour triangles, excluding shared vertices."""
    triangles = np.empty((len(data.loop_triangles), 3), dtype=np.int32)
    data.loop_triangles.foreach_get("vertices", triangles.ravel())
    tree = BVHTree.FromPolygons(xyz.tolist(), triangles.tolist(), all_triangles=True)
    pairs = tree.overlap(tree)
    hits = []
    for i, j in pairs:
        if i >= j or not set(triangles[i]).isdisjoint(triangles[j]):
            continue
        near = xyz[triangles[i]].mean(0)
        # Many neighbouring triangles can cross in a single fold.
        if any(np.linalg.norm(near - hit["near"]) < 0.05 for hit in hits):
            continue
        hits.append({"triangles": [i, j], "near": near.tolist()})
        if len(hits) >= limit:
            break
    return hits


class Pose:
    """World-space controls in Blender units. Distances and clearances in mm."""

    def __init__(self, rig):
        if not rig or rig.type != "ARMATURE" or PROFILE not in rig:
            raise ValueError("Select a prepared armature")
        self.rig = rig
        self.profile = json.loads(rig[PROFILE])
        self.controls = self.profile["controls"]
        self.regions = self.profile["regions"]
        self.mm = 1000 * bpy.context.scene.unit_settings.scale_length
        bodies = [o for o in rig.children if o.type == "MESH" and o.get(PROFILE)]
        if len(bodies) != 1:
            raise ValueError("Expected one marked body mesh parented to the rig")
        self.body = bodies[0]
        self.bones = rig.pose.bones
        for name in self.controls.values():
            if name not in self.bones:
                raise ValueError(f"Missing control: {name}")
        if rig.data.pose_position != "POSE":
            raise ValueError("Enable Pose Position")
        bpy.context.view_layer.update()

    def position(self, key):
        return self.rig.matrix_world @ self.bones[self.controls[key]].head

    def residuals(self):
        """Distance from each evaluated chain tip to its IK target."""
        errors = {}
        for key, joint in self.profile["chains"].items():
            b = self.bones[joint]
            if not any(
                c.type == "IK"
                and c.target == self.rig
                and c.subtarget == self.controls[key]
                and not c.mute
                and c.is_valid
                and c.influence > 0.999
                for c in b.constraints
            ):
                raise ValueError(f"Inactive IK: {key}")
            errors[key] = (self.rig.matrix_world @ b.tail - self.position(key)).length * self.mm
        return errors

    def measure(self, names=None, height=0.0):
        """Signed minimum clearance to a horizontal plane at world Z = height."""
        if not math.isfinite(height):
            raise ValueError("Non-finite plane height")
        data, xyz = surface(self.body)
        z = (xyz[:, 2] - height) * self.mm
        return {
            key: float(z[mask].min())
            for key, mask in masks(data, self.regions if names is None else names)
        }

    def inspect(self, floor=0.0, collisions=False):
        data, xyz = surface(self.body)
        result = {
            "clearance_mm": self.measure(height=floor),
            "lowest_mm": float((xyz[:, 2].min() - floor) * self.mm),
            "ik_error_mm": self.residuals(),
        }
        if collisions:
            result["crossings"] = intersections(data, xyz)
        return result

    @contextmanager
    def _transaction(self, tolerance):
        if not math.isfinite(tolerance) or tolerance <= 0:
            raise ValueError("Use a positive tolerance in mm")
        state = snapshot(self.rig)
        try:
            yield
            for key, error in self.residuals().items():
                if not math.isfinite(error) or error > tolerance:
                    raise ValueError(f"{key}: IK target missed by {error:.2f} mm")
        except Exception:
            restore(self.rig, state)
            raise

    def _translate(self, key, delta):
        bone = self.bones[self.controls[key]]
        if any(bone.lock_location) or bone.bone.use_connect:
            raise ValueError(f"Location locked: {key}")
        matrix = bone.matrix.copy()
        matrix.translation += self.rig.matrix_world.to_3x3().inverted() @ Vector(delta)
        bone.matrix = matrix
        bpy.context.view_layer.update()

    def move(self, targets, tolerance=1.0):
        """Place pelvis, IK targets and poles together before testing reach."""
        with self._transaction(tolerance):
            for key, target in targets.items():
                if len(target) != 3 or not all(map(math.isfinite, target)):
                    raise ValueError(f"Invalid coordinates: {key}")
                self._translate(key, Vector(target) - self.position(key))
            for key, target in targets.items():
                if (self.position(key) - Vector(target)).length * self.mm > tolerance:
                    raise ValueError(f"Control did not reach target: {key}")

    def rotate(self, key, axis, degrees, tolerance=1.0):
        """Rotate a free control around a world axis through its own origin."""
        with self._transaction(tolerance):
            if not math.isfinite(degrees) or axis not in ("X", "Y", "Z"):
                raise ValueError("Expected X/Y/Z and finite degrees")
            self._rotate(key, axis, math.radians(degrees))

    def _rotate(self, key, axis, angle):
        b = self.bones[self.controls[key]]
        if any(b.lock_rotation):
            raise ValueError(f"Rotation locked: {key}")
        world = self.rig.matrix_world
        matrix = world @ b.matrix
        result = Matrix.Rotation(angle, 4, axis) @ matrix
        result.translation = matrix.translation
        b.matrix = world.inverted() @ result
        bpy.context.view_layer.update()

    def _tilt(self, region, guard, gap_mm, tolerance):
        """Lift an obstructing edge relative to the desired contact patch."""
        remaining = math.radians(20)
        for _ in range(6):
            data, xyz = surface(self.body)
            low = {}
            for k, mask in masks(data, [region, guard]):
                points = xyz[mask]
                low[k] = points[points[:, 2].argmin()]
            delta = Vector(low[guard] - low[region])
            if -delta.z * self.mm <= gap_mm + tolerance / 2:
                return
            axis = delta.cross(Vector((0, 0, 1)))
            if axis.length < 1e-6 or remaining < 1e-6:
                break
            angle = min(math.atan2(-delta.z, axis.length), remaining)
            self._rotate(self.regions[region]["control"], axis.normalized(), angle)
            remaining -= angle
        # The guard in fit() checks the final clearance after translation.

    def fit(self, names, height=0.0, gap_mm=0.5, tolerance=0.25, reach_mm=1.0, tilt=False):
        """Optionally tilt first, then align one surface per independent control."""
        names = list(names)
        if (
            not names
            or not math.isfinite(gap_mm)
            or gap_mm < 0
            or not math.isfinite(tolerance)
            or tolerance <= 0
        ):
            raise ValueError("Select contacts, a nonnegative gap and a positive tolerance")
        controls = [self.regions[k]["control"] for k in names]
        if len(set(controls)) != len(names):
            raise ValueError("Choose only one contact per control")
        guards = [self.regions[k]["guard"] for k in names]
        with self._transaction(reach_mm):
            if tilt:
                for k, guard in zip(names, guards):
                    if k != guard:
                        self._tilt(k, guard, gap_mm, tolerance)
            for step in range(9):
                values = self.measure(set(names + guards), height)
                if all(abs(values[k] - gap_mm) <= tolerance for k in names):
                    for guard in guards:
                        if values[guard] < -tolerance:
                            raise ValueError(
                                f"{guard}: penetration {-values[guard]:.2f} mm. Rotate first"
                            )
                    return values
                if step == 8:
                    break
                for k, key in zip(names, controls):
                    dz = gap_mm - values[k]
                    if abs(dz) > tolerance:
                        self._translate(key, (0, 0, dz / self.mm))
            raise ValueError("Contact unreachable. Check height, pelvis and joint angles")
