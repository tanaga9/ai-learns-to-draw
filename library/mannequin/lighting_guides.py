"""Export lighting references from one Cycles frame in a fresh background process."""
import argparse
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from approval import require_layout_approval
from check_camera import saved_view
from guides import disable_stamps


def mask_indices(scene, masks):
    """Map named selections to separate visible object and material ID passes."""
    if not isinstance(masks, dict):
        raise ValueError("Expected a shadow_masks object")
    selections = {}
    sources = {"objects": scene.objects, "materials": bpy.data.materials}
    for label, spec in masks.items():
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", label):
            raise ValueError("Use lowercase ASCII mask names starting with a letter")
        if not isinstance(spec, dict) or not spec or spec.keys() - sources.keys():
            raise ValueError(f"Specify objects or materials for mask {label}")
        selections[label] = {}
        for kind, names in spec.items():
            if not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
                raise ValueError(f"Expected a nonempty list of {kind} for mask {label}")
            for name in names:
                item = sources[kind].get(name)
                if item is None or (kind == "objects" and item.type != 'MESH'):
                    raise ValueError(f"Missing {kind} entry for mask {label}: {name}")
            selections[label][kind] = names

    indices = {}
    for kind, items in sources.items():
        names = sorted({n for spec in selections.values() for n in spec.get(kind, [])})
        occupied = {item.pass_index for item in items}
        free = (i for i in range(1, 32768) if i not in occupied)
        indices[kind] = {}
        for name in names:
            value = next(free, None)
            if value is None:
                raise ValueError("Too many mask indices")
            items[name].pass_index = value
            indices[kind][name] = value
    return {label: {k: [indices[k][n] for n in names] for k, names in spec.items()}
            for label, spec in selections.items()}


def png(path, data):
    """Save untransformed display values. OpenEXR rows start at the top."""
    h, w = data.shape[:2]
    image = bpy.data.images.new("Construction pass", width=w, height=h, alpha=False)
    try:
        image.colorspace_settings.name = 'Non-Color'
        rgba = np.ones((h, w, 4), dtype=np.float32)
        rgba[:, :, :3] = data[::-1, :, None] if data.ndim == 2 else data[::-1]
        image.pixels.foreach_set(rgba.ravel())
        image.file_format = 'PNG'
        image.filepath_raw = str(path)
        image.save()
    finally:
        bpy.data.images.remove(image)


def display(folder, channels, layer, indices):
    def channel(name):
        return channels[f"{layer}.{name}"].pixels

    def rgb(name):
        return np.stack([channel(name + "." + c) for c in "RGB"], axis=2)

    def tone(light):
        light = np.maximum(light, 0)
        return (light / (1 + light)) ** (1 / 2.2)

    z = channel("Depth.Z")
    valid = np.isfinite(z) & (z > 0) & (z < 1e10)
    if not valid.any():
        raise ValueError("No visible depth in this view")
    files = {}
    for label, selection in indices.items():
        mask = valid.copy()
        for kind, ids in selection.items():
            name = "Object Index.X" if kind == "objects" else "Material Index.X"
            mask &= np.isin(channel(name), ids)
        filename = f"mask-{label}.png"
        png(folder / filename, mask)
        files[label] = {"file": filename, "visible_pixels": int(mask.sum())}

    near, far = map(float, np.percentile(z[valid], [1, 99]))
    if near == far:
        near, far = float(z[valid].min()), float(z[valid].max())
    depth = np.zeros_like(z)
    # A long floor can stretch to the horizon. Give nearby surfaces more range.
    if near < far:
        disparity = 1 / np.clip(z[valid], near, far)
        depth[valid] = .1 + .9 * (disparity - 1 / far) / (1 / near - 1 / far)
    else:
        depth[valid] = 1
    png(folder / "depth.png", depth)
    normal = np.stack([channel("Normal." + c) for c in "XYZ"], axis=2)
    png(folder / "normal.png", np.where(valid[:, :, None], .5 + .5 * normal, 0))
    weights = np.array([.2126, .7152, .0722], dtype=np.float32)
    png(folder / "value.png", tone(rgb("Combined") @ weights))
    png(folder / "direct.png", tone(rgb("Diffuse Direct")))
    png(folder / "ao.png", np.clip(rgb("Ambient Occlusion") @ weights, 0, 1))
    return {"size": list(reversed(z.shape)), "depth_range": [near, far], "masks": files}


def render_guides(scene, folder, masks, indices):
    """Use only in a disposable Blender process. Never save the modified scene."""
    try:
        import OpenEXR
    except ImportError as exc:
        raise ValueError("Lighting guides require Blender with the OpenEXR Python module") from exc

    if not bpy.app.background or scene != bpy.context.scene or scene.render.engine != 'CYCLES':
        raise ValueError("Lighting guides require the active Cycles scene in background Blender")
    if not hasattr(scene.render.image_settings, "media_type") or not hasattr(OpenEXR, "File"):
        raise ValueError("Use Blender 5.3 with multilayer image settings and OpenEXR.File")
    layer = bpy.context.view_layer
    if not scene.camera or not layer.use or scene.render.use_multiview:
        raise ValueError("Use one active camera and an enabled view layer without multiview")
    layer.use_pass_combined = layer.use_pass_z = layer.use_pass_normal = True
    layer.use_pass_diffuse_direct = layer.use_pass_ambient_occlusion = True
    layer.use_pass_material_index = layer.use_pass_object_index = True
    layer.update_render_passes()
    render = scene.render
    render.use_compositing = render.use_sequencer = False
    disable_stamps(render)
    settings = render.image_settings
    settings.media_type = 'IMAGE'
    settings.file_format = 'PNG'
    settings.color_mode = 'RGBA'
    render.filepath = str(folder / "render.png")
    render.use_file_extension = True
    bpy.ops.render.render(write_still=True, layer=layer.name)
    with TemporaryDirectory(dir=folder) as work:
        raw = str(Path(work) / "passes.exr")
        settings.media_type = 'MULTI_LAYER_IMAGE'
        settings.file_format = 'OPEN_EXR_MULTILAYER'
        settings.color_depth = '32'
        settings.exr_codec = 'ZIP'
        bpy.data.images["Render Result"].save_render(raw, scene=scene)
        with OpenEXR.File(raw, separate_channels=True) as image:
            channels = {k: c for part in image.parts for k, c in part.channels.items()}
            meta = display(folder, channels, layer.name, indices)
    meta.update(camera=scene.camera.name, frame=scene.frame_current, layer=layer.name,
                selection=masks, passes={key: key + ".png" for key in
                                         ("render", "value", "direct", "ao", "depth", "normal")})
    (folder / "lighting.json").write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blend", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if not bpy.app.background:
        parser.error("Use a saved .blend in background Blender")
    if args.out.exists() or args.out.is_symlink():
        parser.error("Choose a new output directory")
    require_layout_approval(args.out)
    masks = json.loads(args.config.read_text())["shadow_masks"] if args.config else {}
    saved_view(args.blend)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out.parent) as tmp:
        dest = Path(tmp) / "guides"
        dest.mkdir()
        scene = bpy.context.scene
        render_guides(scene, dest, masks, mask_indices(scene, masks))
        dest.rename(args.out)


if __name__ == "__main__":
    main()
