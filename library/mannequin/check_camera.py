"""Compare the saved active camera before and after a manual Blender adjustment."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy


def saved_view(path):
    resolved = path.resolve()
    for candidate in (path, resolved):
        if candidate.suffix.lower() != ".blend" or candidate.name.lower().endswith("_autosave.blend"):
            raise ValueError("Use an explicitly saved .blend file, not recovery data.")
    if not resolved.is_file():
        raise ValueError("Missing scene. Ask the user to save or identify the saved file.")
    result = bpy.ops.wm.open_mainfile(filepath=str(resolved), use_scripts=False, load_ui=False)
    if "FINISHED" not in result:
        raise ValueError("Could not open the saved scene.")
    scene = bpy.context.scene
    if not scene.camera or scene.camera.type != "CAMERA":
        raise ValueError("Check the active render camera with the user.")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera.evaluated_get(depsgraph)
    if camera.data.type not in ("PERSP", "ORTHO"):
        raise ValueError("Inspect this camera projection manually.")
    render = scene.render
    projection = camera.calc_matrix_camera(
        depsgraph, x=render.resolution_x, y=render.resolution_y,
        scale_x=render.pixel_aspect_x, scale_y=render.pixel_aspect_y,
    )
    # Clip distances affect depth but do not change the framing.
    return {
        "scene": scene.name, "camera": camera.name, "frame": scene.frame_current,
        "transform": [v for row in camera.matrix_world.normalized() for v in row],
        "projection": [v for i in (0, 1, 3) for v in projection[i]],
        "border": ([render.border_min_x, render.border_min_y, render.border_max_x,
                    render.border_max_y, render.use_crop_to_border] if render.use_border else []),
    }


def main():
    if not bpy.app.background:
        raise RuntimeError("Run in a separate background process to protect unsaved work.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("saved", type=Path)
    parser.add_argument("--viewpoint", action="store_true",
                        help="Require a change in camera position or orientation.")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    before, saved = saved_view(args.before), saved_view(args.saved)
    changed = [key for key in ("transform", "projection", "border")
               if len(before[key]) != len(saved[key]) or any(
                   not math.isclose(a, b, abs_tol=1e-6)
                   for a, b in zip(before[key], saved[key]))]
    print(json.dumps({"changed": changed, "before": before, "saved": saved}))
    if not changed:
        raise ValueError("Saved camera unchanged. Ask the user to save the adjusted camera view.")
    if args.viewpoint and "transform" not in changed:
        raise ValueError("Saved viewpoint unchanged. Ask the user to save the adjusted camera view.")


if __name__ == "__main__":
    main()
