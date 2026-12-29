"""Verify a saved Blender camera edit or compare a fixed setup across figure revisions."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy


def background(world):
    if world is None:
        return None
    if not world.node_tree or (bpy.app.version < (5, 0, 0) and not world.use_nodes):
        return {"color": list(world.color)}
    outputs = [n for n in world.node_tree.nodes if n.type == "OUTPUT_WORLD" and n.is_active_output]
    if len(outputs) == 1 and not outputs[0].mute:
        output = outputs[0]
        links = output.inputs["Surface"].links
        if len(links) == 1 and not links[0].is_muted and not output.inputs["Volume"].is_linked:
            node = links[0].from_node
            if node.type == "BACKGROUND" and not node.mute and not any(i.is_linked for i in node.inputs):
                return {"color": list(node.inputs["Color"].default_value),
                        "strength": node.inputs["Strength"].default_value}
    raise ValueError("Inspect the custom world lighting manually.")


def visible_light_names(layer):
    """Account for hidden parents and lights linked into more than one collection."""
    if layer.exclude or layer.collection.hide_render:
        return set()
    names = {o.name for o in layer.collection.objects if o.type == "LIGHT"}
    for child in layer.children:
        names.update(visible_light_names(child))
    return names


def light_settings(obj, visible):
    light = obj.data
    fields = ("type", "energy", "exposure", "normalize", "use_shadow", "shape", "size", "size_y",
              "spread", "angle", "shadow_soft_size", "spot_size", "spot_blend",
              "use_temperature", "temperature", "diffuse_factor", "specular_factor")
    return {
        "transform": [v for row in obj.matrix_world for v in row],
        "hidden": obj.hide_render or obj.name not in visible,
        "color": list(light.color),
        **{key: getattr(light, key) for key in fields if hasattr(light, key)},
    }


def display_settings(settings):
    values = [settings.view_transform, settings.look, settings.exposure, settings.gamma]
    if getattr(settings, "use_white_balance", False):
        values.extend([settings.white_balance_temperature, settings.white_balance_tint])
    return values


def saved_view(path, match_setup=False):
    resolved = path.resolve()
    for candidate in (path, resolved):
        if candidate.suffix.lower() != ".blend" or candidate.name.lower().endswith("_autosave.blend"):
            raise ValueError("Use an explicitly saved .blend file, not recovery data.")
    if not resolved.is_file():
        raise ValueError("Missing scene. Ask the user to save or identify the saved file.")
    # The saved window carries the active scene and view layer, even in background mode.
    result = bpy.ops.wm.open_mainfile(filepath=str(resolved), use_scripts=False, load_ui=True)
    if "FINISHED" not in result:
        raise ValueError("Could not open the saved scene.")
    scene = bpy.context.scene
    if not scene.camera or scene.camera.type != "CAMERA":
        raise ValueError("Check the active render camera with the user.")
    return camera_view(scene, bpy.context.evaluated_depsgraph_get(), match_setup)


def camera_view(scene, depsgraph, match_setup=False):
    camera = scene.camera.evaluated_get(depsgraph)
    if camera.data.type not in ("PERSP", "ORTHO"):
        raise ValueError("Inspect this camera projection manually.")
    render = scene.render
    projection = camera.calc_matrix_camera(
        depsgraph, x=render.resolution_x, y=render.resolution_y,
        scale_x=render.pixel_aspect_x, scale_y=render.pixel_aspect_y,
    )
    # Clip distances affect depth but do not change the framing.
    view = {
        "scene": scene.name, "camera": camera.name, "frame": scene.frame_current,
        "transform": [v for row in camera.matrix_world.normalized() for v in row],
        "projection": [v for i in (0, 1, 3) for v in projection[i]],
        "border": ([render.border_min_x, render.border_min_y, render.border_max_x,
                    render.border_max_y, render.use_crop_to_border] if render.use_border else []),
    }
    if match_setup:
        view["output"] = [render.engine, render.resolution_x, render.resolution_y, render.resolution_percentage,
                          render.pixel_aspect_x, render.pixel_aspect_y]
        layer = bpy.context.view_layer
        world = layer.world_override or scene.world
        view["world"] = background(world.evaluated_get(depsgraph) if world else None)
        visible = visible_light_names(layer.layer_collection)
        view["lights"] = {o.name: light_settings(o.evaluated_get(depsgraph), visible)
                          for o in scene.objects if o.type == "LIGHT"}
        view["display"] = {"scene": display_settings(scene.view_settings)}
        image = render.image_settings
        if image.color_management == "OVERRIDE":
            view["display"]["output"] = display_settings(image.view_settings)
    return view


def matches(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(matches(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(matches(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, float):
        return math.isclose(a, b, abs_tol=1e-6)
    return a == b


def main():
    if not bpy.app.background:
        raise RuntimeError("Run in a separate background process to protect unsaved work.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("saved", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--viewpoint", action="store_true",
                      help="Require a change in camera position or orientation.")
    mode.add_argument("--match-setup", action="store_true",
                      help="Require unchanged framing, output size and basic lighting settings.")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    before = saved_view(args.before, args.match_setup)
    saved = saved_view(args.saved, args.match_setup)
    fields = ["transform", "projection", "border"]
    if args.match_setup:
        fields.extend(["output", "world", "lights", "display"])
    changed = [key for key in fields if not matches(before[key], saved[key])]
    print(json.dumps({"changed": changed, "before": before, "saved": saved}))
    if args.match_setup:
        if changed:
            raise ValueError("Saved setup differs in " + ", ".join(changed))
        return
    if not changed:
        raise ValueError("Saved camera unchanged. Ask the user to save the adjusted camera view.")
    if args.viewpoint and "transform" not in changed:
        raise ValueError("Saved viewpoint unchanged. Ask the user to save the adjusted camera view.")


if __name__ == "__main__":
    main()
