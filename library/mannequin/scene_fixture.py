"""Original low-detail construction figures for the scene builder example."""
import bpy
from mathutils import Vector


def _material(name, color):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    material.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1)
    return material


def _ball(name, location, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12)
    obj = bpy.context.object
    obj.name, obj.parent = name, parent
    obj.location, obj.scale = location, scale
    obj.data.materials.append(material)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def _anchor(name, where, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent, obj.location = parent, where
    return obj


def _limb(name, start, end, width, material, parent=None):
    axis = Vector(end) - Vector(start)
    obj = _ball(name, (Vector(start) + Vector(end)) / 2,
                (width, width, axis.length / 2 + width * .55), material, parent)
    obj.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    return obj


def figures():
    teal = _material("Teal jacket", (.075, .29, .32))
    ochre = _material("Ochre jacket", (.56, .26, .09))
    head = _material("Warm clay", (.70, .44, .29))
    floor = _material("Stage", (.29, .32, .36))
    for prefix, x, coat in (("Friend", -.72, teal), ("Lead", .50, ochre)):
        _ball(f"{prefix} torso", (x, 0, 1.18), (.27, .17, .38), coat)
        _ball(f"{prefix} head", (x, 0, 1.76), (.155, .135, .19), head)
        _anchor(f"{prefix} crown", (x, -.035, 1.94))
        for side in (-1, 1):
            _limb(f"{prefix} leg {side}", (x + side * .12, 0, .99),
                  (x + side * .14, 0, .10), .102, coat)
            if prefix == "Friend" and side == 1:
                continue
            _limb(f"{prefix} sleeve {side}", (x + side * .20, -.01, 1.41),
                  (x + side * .33, -.045, .98), .07, coat)

    pivot = _anchor("Friend arm pivot", (-.53, -.055, 1.44))
    elbow = (.36, -.23, -.12)
    wrist = (.79, -.06, -.034)
    _anchor("Friend elbow", elbow, pivot)
    _anchor("Friend wrist", wrist, pivot)
    _anchor("Friend temple A", (-.85, -.06, 1.77))
    _anchor("Friend temple B", (-.59, -.06, 1.77))
    _limb("Friend upper sleeve", (0, 0, 0), elbow, .064, teal, pivot)
    _limb("Friend forearm", elbow, wrist, .059, teal, pivot)
    _ball("Friend palm", (.84, -.05, -.04), (.063, .041, .032), head, pivot)
    _anchor("Friend palm contact", (.84, -.015, -.04), pivot)
    _anchor("Lead shoulder contact", (.31, -.07, 1.40))
    bpy.ops.mesh.primitive_plane_add(size=200)
    bpy.context.object.data.materials.append(floor)
