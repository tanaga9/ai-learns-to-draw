"""Batch support and touch adjustments for the prepared static Blender figure."""

import math

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.kdtree import KDTree
from pose_tools import masks, surface

ENDS = ("L.hand", "R.hand", "L.foot", "R.foot")


def separation(pose, pair):
    """Vector between the closest sampled vertices of two end regions, in world units."""
    data, xyz = surface(pose.body)
    a, b = (xyz[mask] for _, mask in masks(data, pair))
    tree = KDTree(len(b))
    for i, point in enumerate(b):
        tree.insert(point, i)
    tree.balance()
    delta = min((tree.find(point)[0] - Vector(point) for point in a), key=lambda v: v.length_squared)
    return delta


def _reach(pose, key):
    lower = pose.bones[pose.profile["chains"][key]]
    upper = lower.parent
    world = pose.rig.matrix_world
    start = world @ upper.head
    length = (world @ lower.head - start).length + (world @ lower.tail - world @ lower.head).length
    return start, length * 0.998


def _shift(pose, dz):
    root = pose.bones.get("CTRL_Root")
    if root is None or any(root.lock_location) or root.bone.use_connect:
        raise ValueError("Moving the whole figure requires an unlocked CTRL_Root")
    matrix = root.matrix.copy()
    matrix.translation += pose.rig.matrix_world.to_3x3().inverted() @ Vector((0, 0, dz))
    root.matrix = matrix
    bpy.context.view_layer.update()


def _support(pose, keys, height):
    """Move vertically first. Slide towards the joint only if the limb cannot reach."""
    gaps = pose.measure(keys, height)
    for key in keys:
        delta = (0.5 - gaps[key]) / pose.mm
        if abs(delta) * pose.mm <= 0.25:
            continue
        start, reach = _reach(pose, key)
        origin = pose.position(key)
        target = origin - start
        target.z = max(-reach, min(reach, target.z + delta))
        radius = math.sqrt(max(0, reach**2 - target.z**2))
        horizontal = math.hypot(target.x, target.y)
        if horizontal > radius:
            target.x *= radius / horizontal
            target.y *= radius / horizontal
        pose._translate(key, start + target - origin)


def _clear_knees(pose, floor):
    """Swing a low knee about the hip-ankle axis without moving the foot."""
    _, xyz = surface(pose.body)
    low = xyz[xyz[:, 2] < floor]
    if not len(low):
        return
    for side in ("L.", "R."):
        start, _ = _reach(pose, side + "foot")
        knee = pose.rig.matrix_world @ pose.bones[pose.profile["chains"][side + "foot"]].head
        near = low[np.linalg.norm(low - np.array(knee), axis=1) * pose.mm < 180]
        if not len(near):
            continue
        axis = (pose.position(side + "foot") - start).normalized()
        radial = knee - start - axis * axis.dot(knee - start)
        amplitude = radial.length * math.hypot(axis.x, axis.y)
        if amplitude < 1e-6:
            continue
        rise = floor - float(near[:, 2].min()) + 0.5 / pose.mm
        angle = math.acos(max(-1, min(1, radial.z / amplitude)))
        goal = math.acos(max(-1, min(1, (radial.z + rise) / amplitude)))
        turn = math.copysign(angle - goal, axis.cross(radial).z)
        pole = pose.position(side + "knee") - start
        pose._translate(side + "knee", Quaternion(axis, turn) @ pole - pole)


def fit_contacts(pose, supports=(), *, seat_mm=None, pair=(), floor_mm=0):
    """Fit independent floor, seat and optional touch targets. Report remaining gaps."""
    supports = tuple(supports)
    pair = tuple(pair)
    if not supports and seat_mm is None and not pair:
        raise ValueError("Select at least one contact")
    if len(pair) not in (0, 2) or len(set(supports + pair)) != len(supports + pair):
        raise ValueError("Use each hand or foot in only one condition")
    if not set(supports + pair) <= set(ENDS) or not math.isfinite(floor_mm):
        raise ValueError("Invalid contact or floor height")
    if seat_mm is not None and (not math.isfinite(seat_mm) or seat_mm < floor_mm):
        raise ValueError("Seat must be at or above the floor")
    floor = floor_mm / pose.mm
    with pose._transaction(1.0):
        for _ in range(6):
            gaps = pose.measure(height=floor)
            if seat_mm is not None:
                dz = (seat_mm - floor_mm + 0.5 - gaps["seat"]) / pose.mm
            else:
                # Lower the root just enough to put a high shoulder/hip in reach.
                dz = 0.0
                for key in supports:
                    start, reach = _reach(pose, key)
                    desired = pose.position(key).z + (0.5 - gaps[key]) / pose.mm
                    dz = min(dz, desired + reach - start.z)
            if abs(dz) * pose.mm > 0.25:
                _shift(pose, dz)
            # Moving the seat can take another extremity through the floor.
            heights = pose.measure(ENDS, floor)
            keys = [k for k in ENDS if k in supports or heights[k] < 0]
            if keys:
                _support(pose, keys, floor)
            if seat_mm is not None:
                _clear_knees(pose, floor)
            if pair:
                delta = separation(pose, pair)
                if delta.length * pose.mm > 2:
                    for key, sign in zip(pair, (1, -1)):
                        start, reach = _reach(pose, key)
                        origin = pose.position(key)
                        offset = origin + sign * 0.49 * delta - start
                        offset.length = min(offset.length, reach)
                        pose._translate(key, start + offset - origin)
            report = pose.inspect(floor=floor)
            current = report["clearance_mm"]
            errors = {key: current[key] - 0.5 for key in supports}
            if seat_mm is not None:
                errors["seat"] = current["seat"] - (seat_mm - floor_mm) - 0.5
            if pair:
                errors["touch"] = separation(pose, pair).length * pose.mm
            if max(map(abs, errors.values())) <= 2:
                break
        if report["lowest_mm"] < -0.25:
            _shift(pose, (0.5 - report["lowest_mm"]) / pose.mm)
            report = pose.inspect(floor=floor)
            for key in errors:
                if key != "touch":
                    errors[key] += report["clearance_mm"][key] - current[key]
        report["contact_error_mm"] = errors
        return report
