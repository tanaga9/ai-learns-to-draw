"""Project a review packet from the saved active camera. Called by visual_review.structure."""
import argparse
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from approval import require_layout_approval
from check_camera import camera_view, matches, saved_view
from guides import evaluated_points, project, svg
from lighting_guides import mask_indices, render_guides


class ProjectionEngine(bpy.types.RenderEngine):
    """Ask Blender for render-time geometry without shading or writing a frame."""
    bl_idname = "STRUCTURE_PROJECTION"
    bl_label = "Structure projection"

    def render(self, depsgraph):
        # The same frame_change_post handler samples both this engine and Cycles.
        pass


def render_points(scene, view, config, dest, size):
    points = {}
    errors = []

    def capture(current, deps):
        # Blender also evaluates the viewport after rendering. Ignore that graph.
        if deps.mode != "RENDER" or current != scene:
            return
        try:
            if not matches(camera_view(current, deps), view):
                raise ValueError("Render camera or frame differs from the saved view")
            camera = current.camera.evaluated_get(deps)
            world = evaluated_points(current, config, deps)
            for name, xyz in world.items():
                # An internal joint need not be visible on the surface.
                points[name] = project(current, camera, xyz, [], 0, size=size)
        except Exception as exc:
            # Blender logs handler exceptions instead of propagating them.
            errors.append(exc)

    handlers = bpy.app.handlers.frame_change_post
    handlers.append(capture)
    try:
        masks = config.get("shadow_masks", {})
        if config.get("passes") or masks:
            render_guides(scene, dest, masks, mask_indices(scene, masks))
        else:
            render = scene.render
            engine = render.engine
            bpy.utils.register_class(ProjectionEngine)
            try:
                render.use_compositing = render.use_sequencer = False
                render.engine = ProjectionEngine.bl_idname
                bpy.ops.render.render(layer=bpy.context.view_layer.name)
            finally:
                render.engine = engine
                bpy.utils.unregister_class(ProjectionEngine)
    finally:
        handlers.remove(capture)
    if errors:
        raise errors[0]
    if points.keys() != config["points"].keys():
        raise ValueError("Missing render-time landmarks for the saved view")
    return points


def export(blend, config, dest):
    if not bpy.app.background:
        raise ValueError("Use an isolated Blender background process")
    require_layout_approval(dest)
    if any(p.name != "mapping.json" for p in dest.iterdir()):
        raise ValueError("Choose a fresh export directory")
    view = saved_view(blend)
    scene = bpy.context.scene
    render = scene.render
    if render.use_border or render.use_multiview:
        raise ValueError("Use a single full frame. Border and multiview projections are unsupported.")
    if set(config) - {"points", "links", "details", "passes", "shadow_masks", "changes"}:
        raise ValueError("Unexpected setting. Camera and pose overrides are forbidden.")
    if not isinstance(config.get("points"), dict) or not config["points"]:
        raise ValueError("Select named landmarks in points")
    if type(config.get("passes", False)) is not bool:
        raise ValueError("passes must be true or false")
    width, height = (n * render.resolution_percentage // 100
                     for n in (render.resolution_x, render.resolution_y))
    for label, spec in config["points"].items():
        if not label.strip() or not isinstance(spec, dict) or set(spec) - {"object", "bone", "vertex"}:
            raise ValueError(f"Invalid point {label}")
    links = config.get("links", [])
    for pair in links:
        if not isinstance(pair, list) or len(pair) != 2 or any(k not in config["points"] for k in pair):
            raise ValueError("Each link needs two mapped point names")
    points = render_points(scene, view, config, dest, (width, height))
    guides = dict(size=[width, height], view=view, points=points, links=links)
    svg(dest / "projection.svg", points, guides)
    (dest / "projection.json").write_text(json.dumps(guides, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blend", type=Path)
    parser.add_argument("config", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    export(args.blend, json.loads(args.config.read_text()), args.dest)
