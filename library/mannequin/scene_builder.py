"""Build construction guides from a trusted scene and a JSON preset file."""
import argparse
import json
import math
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guides
from approval import require_layout_approval
from scene_fixture import figures


def number(value, name, minimum=None, maximum=None):
    if (type(value) not in (int, float) or not math.isfinite(value)
            or (minimum is not None and value < minimum)
            or (maximum is not None and value > maximum)):
        raise ValueError(f"Invalid {name}")
    return value


def vector(values, name):
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError(f"Expected three coordinates for {name}")
    return tuple(number(value, name) for value in values)


def apply_pose(scene, pose):
    for name, transform in pose.get("objects", {}).items():
        obj = scene.objects.get(name)
        if obj is None:
            raise ValueError(f"Missing pose object: {name}")
        if "location" in transform:
            obj.location = vector(transform["location"], f"{name} location")
        if "rotation" in transform:
            obj.rotation_mode = 'XYZ'
            obj.rotation_euler = tuple(map(math.radians, vector(transform["rotation"], name)))
    for rig, bone, rotation in pose.get("rotations", []):
        obj = scene.objects.get(rig)
        if obj is None or obj.type != 'ARMATURE' or bone not in obj.pose.bones:
            raise ValueError(f"Missing joint: {rig}/{bone}")
        vector(rotation, bone)


def anchors(scene, config, pose):
    for label, spec in config["points"].items():
        obj = scene.objects.get(spec["object"])
        if obj is None:
            raise ValueError(f"Missing anchor object for {label}: {spec['object']}")
        if "bone" in spec and (obj.type != 'ARMATURE' or spec["bone"] not in obj.pose.bones):
            raise ValueError(f"Missing joint for {label}: {spec['object']}/{spec['bone']}")
        if "vertex" in spec and obj.type != 'MESH':
            raise ValueError(f"Expected a mesh for vertex anchor {label}")
    for name in config.get("occluders", []):
        obj = scene.objects.get(name)
        if obj is None or obj.type != 'MESH':
            raise ValueError(f"Missing occluder mesh: {name}")
    return guides.geometry(scene, {**config, "rotations": pose.get("rotations", [])})


def light_scene(scene, lights):
    world = bpy.data.worlds.new("Guide environment")
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Strength"].default_value = number(lights.get("ambient", .35), "ambient", 0)
    scene.world = world
    # Keep the named lighting preset independent of lamps in the loaded scene.
    for obj in scene.objects:
        if obj.type == 'LIGHT':
            obj.hide_render = True
    for name, spec in lights.get("areas", {}).items():
        position = Vector(vector(spec["location"], name))
        direction = Vector(vector(spec["target"], name)) - position
        if direction.length == 0:
            raise ValueError(f"Light and target coincide: {name}")
        data = bpy.data.lights.new(name, 'AREA')
        data.energy = number(spec["power"], "light power", 0)
        data.size = number(spec["size"], "light size", .001)
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = position
        obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


def cameras(scene, config, selected):
    width, height = config["size"]
    if any(type(n) is not int or not 4 <= n <= 4096 for n in (width, height)):
        raise ValueError("Use integer frame dimensions between 4 and 4096")
    views = []
    for name in selected:
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", name):
            raise ValueError("Use a simple name for each camera preset")
        spec = config["cameras"][name]
        location = Vector(vector(spec["location"], "camera location"))
        target = Vector(vector(spec["target"], "camera target"))
        distance = (location - target).length
        if not distance > .001:
            raise ValueError(f"Camera and target coincide: {name}")
        lens = number(spec["lens_mm"], "lens", 1, 500)
        cam = guides.camera(scene, {"size": (width, height), "distance": distance, "lens_mm": lens})
        cam.location = location
        cam.rotation_euler = (target - location).to_track_quat('-Z', 'Y').to_euler()
        views.append((name, cam, spec))
    return views


def contact_checks(config, points):
    checks = {}
    for name, spec in config.get("contacts", {}).items():
        a, b = spec["anchors"]
        if a == b or a not in points or b not in points:
            raise ValueError(f"Contact needs two distinct known anchors: {name}")
        tolerance = number(spec["tolerance"], "contact tolerance", .000001)
        distance = (points[a] - points[b]).length
        checks[name] = {"anchors": [a, b], "distance": distance, "tolerance": tolerance,
                        "state": "within_tolerance" if distance <= tolerance else "separated"}
    return checks


def build(config, args):
    require_layout_approval(args.out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if args.blend:
        if args.addon:
            bpy.ops.preferences.addon_enable(module="bl_ext.blender_org.vrm")
        bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()), use_scripts=False)
    else:
        figures()
    scene = bpy.context.scene
    pose = config["poses"][args.pose]
    apply_pose(scene, pose)
    points, meshes = anchors(scene, config, pose)
    checks = contact_checks(config, points)
    if not points:
        raise ValueError("Register at least one anchor")
    light_scene(scene, config["lighting"][args.light])
    selected = args.camera or list(config["cameras"])
    if not selected or len(set(selected)) != len(selected):
        raise ValueError("Select at least one camera without duplicates")
    views = cameras(scene, config, selected)
    if args.render:
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 8
        scene.cycles.use_denoising = True
        scene.render.film_transparent = False
    if args.lighting_guides:
        from lighting_guides import mask_indices, render_guides
        masks = config.get("shadow_masks", {})
        indices = mask_indices(scene, masks)
    config = {**config, "links": [entry["anchors"] for entry in checks.values()]}
    ray_tolerance = number(config.get("ray_tolerance", .002), "ray tolerance", .000001)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".scene-", dir=args.out.parent) as temp:
        output = Path(temp) / "guides"
        output.mkdir()
        catalog = {}
        for position, (name, cam, spec) in enumerate(views, start=1):
            view_dir = output / "views" / f"{position:02d}-{name}"
            view_dir.mkdir(parents=True)
            scene.camera = cam
            bpy.context.view_layer.update()
            projection = {}
            for key, point in points.items():
                anchor = config["points"][key]
                surface = anchor.get("surface", "vertex" in anchor)
                projection[key] = guides.project(scene, cam, point,
                                                 meshes if surface else [], ray_tolerance)
            meta = {"camera": name, "camera_spec": spec, "size": config["size"],
                    "pose": args.pose, "lighting": args.light, "points": projection,
                    "contacts": checks}
            points_path = view_dir / "landmarks.json"
            overlay_path = view_dir / "overlay.svg"
            points_path.write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n")
            guides.svg(overlay_path, projection, config)
            files = {"points": points_path.relative_to(output).as_posix(),
                     "overlay": overlay_path.relative_to(output).as_posix()}
            if args.render:
                render_path = view_dir / "render.png"
                if args.lighting_guides:
                    render_guides(scene, view_dir, masks, indices)
                    files["lighting"] = (view_dir / "lighting.json").relative_to(output).as_posix()
                else:
                    scene.render.filepath = str(render_path)
                    bpy.ops.render.render(write_still=True)
                files["render"] = render_path.relative_to(output).as_posix()
            catalog[name] = files
        (output / "index.json").write_text(json.dumps({"views": catalog}, indent=2) + "\n")
        if args.out.exists() or args.out.is_symlink():
            raise FileExistsError("Choose a new output directory")
        output.rename(args.out)
    print(json.dumps({"views": catalog}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--demo", action="store_true")
    source.add_argument("--blend", type=Path)
    parser.add_argument("--addon", action="store_true")
    parser.add_argument("--config", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pose", required=True)
    parser.add_argument("--light", required=True)
    parser.add_argument("--camera", action="append")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--lighting-guides", action="store_true",
                        help="Include a render, lighting passes and configured part masks")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.render = args.render or args.lighting_guides
    if not bpy.app.background:
        parser.error("Use a fresh background Blender process")
    if args.blend and not args.config:
        parser.error("Supply a preset file for the scene")
    if args.out.exists() or args.out.is_symlink():
        parser.error("Choose a new output directory")
    preset = args.config or Path(__file__).with_name("scene_presets.json")
    try:
        build(json.loads(preset.read_text()), args)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Scene guide failed: {exc}\n")


if __name__ == "__main__":
    main()
