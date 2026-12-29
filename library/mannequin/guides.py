"""Blender background script. See README.md for commands and coordinate conventions."""
import argparse
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def demo():
    """An original lathed head block. Dimensions are illustrative."""
    vertices, faces = [], []
    rings = [(-.86, .06, .08, -.34), (-.69, .39, .48, -.10),
             (-.49, .56, .63, -.04), (-.31, .64, .67, 0),
             (-.19, .68, .70, 0), (0, .71, .70, 0),
             (.26, .73, .72, 0), (.54, .66, .66, .02),
             (.76, .47, .48, .04), (.9, .19, .20, .04)]
    for row, (z, width, depth, offset) in enumerate(rings):
        for j in range(48):
            t = math.tau * j / 48
            y = offset - depth * math.cos(t)
            if row == 4 and j == 0:
                y -= .14
            vertices.append((width * math.sin(t), y, z))
            if row:
                i, k = row * 48 + j, row * 48 + (j + 1) % 48
                faces.append((i-48, k-48, k, i))
    faces += [list(reversed(range(48))), list(range(432, 480))]
    mesh = bpy.data.meshes.new("Block")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Block", mesh)
    bpy.context.scene.collection.objects.link(obj)


def load(args):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if args.vrm or args.addon:
        bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.vrm")
    if args.blend:
        bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()), use_scripts=False)
    elif args.vrm:
        result = bpy.ops.import_scene.vrm(filepath=str(args.vrm.resolve()),
                                         use_addon_preferences=False,
                                         extract_textures_into_folder=False,
                                         enable_mtoon_outline_preview=False)
        if result != {'FINISHED'}:
            raise RuntimeError(f"VRM import failed: {result}")
    else:
        demo()
    bpy.context.view_layer.update()


def geometry(scene, config):
    # Replace the local XYZ rotation in degrees. Constraints may override it.
    for rig, name, angles in config.get("rotations", []):
        bone = scene.objects[rig].pose.bones[name]
        bone.rotation_mode = 'XYZ'
        bone.rotation_euler = tuple(math.radians(n) for n in angles)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    points = evaluated_points(scene, config, deps)
    masks = []
    for name in config.get("occluders", []):
        obj = scene.objects[name].evaluated_get(deps)
        mesh = obj.data
        masks.append(BVHTree.FromPolygons(
            [obj.matrix_world @ v.co for v in mesh.vertices],
            [p.vertices[:] for p in mesh.polygons]))
    return points, masks


def evaluated_points(scene, config, deps):
    points = {}
    for label, spec in config["points"].items():
        obj = scene.objects[spec["object"]].evaluated_get(deps)
        if not obj.is_evaluated:
            raise ValueError(f"Missing evaluated object for {label}")
        if "bone" in spec and "vertex" in spec:
            raise ValueError(f"Ambiguous anchor: {label}")
        if "bone" in spec:
            local = obj.pose.bones[spec["bone"]].head
        elif "vertex" in spec:
            i = spec["vertex"]
            if type(i) is not int or not 0 <= i < len(obj.data.vertices):
                raise ValueError(f"Invalid vertex for {label}: {i}")
            local = obj.data.vertices[i].co
        else:
            local = Vector((0, 0, 0))
        points[label] = obj.matrix_world @ local
    return points


def disable_stamps(render):
    # Burn-in and PNG metadata are independent. Disable both in this process.
    render.use_stamp = False
    for name in dir(render):
        if name.startswith("use_stamp_"):
            setattr(render, name, False)


def camera(scene, config):
    data = bpy.data.cameras.new("Guide")
    cam = bpy.data.objects.new("Guide", data)
    scene.collection.objects.link(cam)
    # Rendering re-evaluates camera cuts even after scene.camera is assigned.
    for marker in scene.timeline_markers:
        if marker.camera is not None:
            marker.camera = None
    scene.camera = cam
    data.lens = config["lens_mm"]
    if not math.isclose(data.lens, config["lens_mm"], rel_tol=1e-6):
        raise ValueError("Lens outside Blender limits")
    data.sensor_width = 36
    data.sensor_fit = 'HORIZONTAL'
    data.clip_start = .001
    data.clip_end = max(100, config["distance"] * 10)
    r = scene.render
    r.resolution_x, r.resolution_y = config["size"]
    r.resolution_percentage = 100
    r.pixel_aspect_x = r.pixel_aspect_y = 1
    r.use_border = r.use_compositing = r.use_sequencer = False
    r.use_multiview = False
    disable_stamps(r)
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    return cam


def project(scene, cam, world, masks, tolerance, *, size=None):
    u, v, depth = world_to_camera_view(scene, cam, world)
    r = scene.render
    width, height = size or (r.resolution_x, r.resolution_y)
    xy = [round(u * width, 3), round((1 - v) * height, 3)]
    if not (cam.data.clip_start <= depth <= cam.data.clip_end and
            0 <= u <= 1 and 0 <= v <= 1):
        state = "outside"
    elif not masks:
        state = "unchecked"
    else:
        start = cam.matrix_world.translation
        ray = world - start
        blocked = any(tree.ray_cast(start, ray.normalized(),
                      max(0, ray.length - tolerance))[0] is not None for tree in masks)
        state = "occluded" if blocked else "clear"
    return dict(xyz=list(world), xy=xy, depth=depth, state=state)


def svg(path, points, config):
    w, h = config["size"]
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(w),
                      height=str(h), viewBox=f"0 0 {w} {h}")
    groups = {key: ET.SubElement(root, "g", id=key)
              for key in ("links", "clear", "unchecked", "occluded", "outside")}
    for key in ("occluded", "outside"):
        groups[key].set("display", "none")
    for a, b in config.get("links", []):
        pair = [points[a], points[b]]
        if all(p["state"] in ("clear", "unchecked") for p in pair):
            coords = " ".join("%s,%s" % tuple(p["xy"]) for p in pair)
            ET.SubElement(groups["links"], "polyline", points=coords, fill="none",
                          stroke="#d67837", **{"stroke-width": "2.2"})
    for key, p in points.items():
        x, y = p["xy"]
        dot = ET.SubElement(groups[p["state"]], "circle", cx=str(x), cy=str(y),
                            r="4.5", fill="#42dece" if p["state"] == "clear" else "#ffbd68",
                            stroke="#122942", **{"stroke-width": "1.8", "data-name": key})
        ET.SubElement(dot, "title").text = key
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8")


def block_shapes(scene, cam):
    """Flat shading for the convex demo block only. No imported models."""
    mesh = scene.objects["Block"].data
    r = scene.render
    sun = Vector((-.6, -.8, 1)).normalized()
    shapes = []
    for face in mesh.polygons:
        if face.normal.dot(cam.location - face.center) <= 0:
            continue
        t = max(0, face.normal.dot(sun))
        color = "#%02x%02x%02x" % (int(58+139*t), int(90+135*t), int(112+119*t))
        points = []
        for i in face.vertices:
            u, v, _ = world_to_camera_view(scene, cam, mesh.vertices[i].co)
            points.append(f"{u*r.resolution_x:.1f},{(1-v)*r.resolution_y:.1f}")
        shapes.append(((cam.location-face.center).length, color, " ".join(points)))
    return sorted(shapes, reverse=True)


def contact_sheet(views, size, path):
    w, h = size
    width = w * len(views)
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      viewBox=f"0 0 {width} {h+94}", width=str(width), height=str(h+94))
    ET.SubElement(root, "rect", width="100%", height="100%", fill="#102439")
    for i, (yaw, pitch, polygons, output) in enumerate(views):
        panel = ET.SubElement(root, "g", transform=f"translate({i*w} 0)")
        if i % 2:
            ET.SubElement(panel, "rect", width=str(w), height=str(h+94), fill="#172f46")
        for _, color, coords in polygons:
            ET.SubElement(panel, "polygon", points=coords, fill=color, stroke=color)
        overlay = ET.SubElement(panel, "g")
        for e in ET.parse(output.with_suffix(".svg")).getroot().iter():
            tag = e.tag.split("}")[-1]
            if tag == "g":
                layer = ET.SubElement(overlay, "g", id=f"v{i}-{e.get('id')}")
                if e.get("display"):
                    layer.set("display", "none")
            elif tag in ("circle", "polyline"):
                node = ET.SubElement(layer, tag, e.attrib)
                if tag == "circle":
                    node.set("r", "8")
                    ET.SubElement(node, "title").text = e.get("data-name")
                else:
                    node.set("stroke", "#ffbd68")
                    node.set("stroke-width", "4")
        title = f"{yaw:g}° turn" if not pitch else f"{yaw:g}° turn  /  {pitch:g}° elevation"
        ET.SubElement(panel, "text", x=str(w/2), y=str(h+45), fill="#ffdc9e",
                      **{"font-family": "sans-serif", "font-size": "30",
                         "text-anchor": "middle"}).text = title
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--blend", type=Path)
    mode.add_argument("--vrm", type=Path)
    parser.add_argument("--addon", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not bpy.app.background:
        raise RuntimeError("Run in a fresh background process")
    load(args)
    scene = bpy.context.scene
    if args.inspect:
        for obj in scene.objects:
            print(obj.type, obj.name)
            if obj.type == 'ARMATURE':
                print(list(obj.pose.bones.keys()))
            elif obj.type == 'MESH':
                print(len(obj.data.vertices), "base vertices")
        return
    if not args.out or not (args.config or args.demo):
        parser.error("Supply --out and a model-specific --config (built in for --demo)")
    config = json.loads((args.config or Path(__file__).with_name("block.json")).read_text())
    tolerance = config.get("tolerance", .001)
    if (not config["points"] or not config["views"] or config["distance"] <= 0
            or config["lens_mm"] < 1 or tolerance <= 0
            or any(type(n) is not int or n < 4 for n in config["size"])):
        raise ValueError("Check points, views, distance, lens, size and tolerance")
    if args.demo or args.vrm:
        scene.world = bpy.data.worlds.new("Sky")
        scene.world.color = (.22, .30, .42)
        bpy.ops.object.light_add(type='AREA', location=(-2, -3, 4))
        light = bpy.context.object
        light.rotation_euler = (-light.location).to_track_quat('-Z', 'Y').to_euler()
        light.data.energy, light.data.size = 420, 3
    cam = camera(scene, config)
    if list(config["size"]) != [scene.render.resolution_x, scene.render.resolution_y]:
        raise ValueError("Resolution outside Blender limits")
    if args.render:
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 8
        scene.cycles.use_denoising = True
    points, masks = geometry(scene, config)
    if args.demo:
        preview = []
    args.out.mkdir(parents=True, exist_ok=False)
    for index, (yaw, pitch) in enumerate(config["views"]):
        if not -90 < pitch < 90:
            raise ValueError("Elevation must be strictly between -90 and 90 degrees")
        a, e = map(math.radians, (yaw, pitch))
        direction = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
        cam.location = Vector(config["target"]) + direction * config["distance"]
        cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        records = {}
        for k, p in points.items():
            use_masks = config["points"][k].get("surface", "vertex" in config["points"][k])
            records[k] = project(scene, cam, p, masks if use_masks else [], tolerance)
        output = args.out / f"view-{index:02d}"
        meta = dict(azimuth=yaw, elevation=pitch, size=config["size"],
                    lens_mm=cam.data.lens, target=config["target"], distance=config["distance"],
                    points=records)
        output.with_suffix(".json").write_text(json.dumps(meta, indent=2, allow_nan=False))
        svg(output.with_suffix(".svg"), records, config)
        if args.demo:
            preview.append((yaw, pitch, block_shapes(scene, cam), output))
        if args.render:
            scene.render.filepath = str(output.resolve().with_suffix(".png"))
            bpy.ops.render.render(write_still=True)
    if args.demo:
        contact_sheet(preview, config["size"], args.out / "preview.svg")


if __name__ == "__main__":
    main()
