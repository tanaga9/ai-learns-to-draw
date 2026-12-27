# Blender Scene Builder

Phase 2 provides a headless entry point for choosing a pose, cameras and lighting for a shared scene. It exports construction guides for decisions such as reach, scale and occlusion. Start with the two-figure example or point it at a trusted Blender scene with named bones, meshes and anchors.

For outputs in `artworks/<title>` or `private/artworks/<title>`, the builder runs the [layout gate](../project_state/README.md#check-user-approval) before resetting Blender or creating output. Registered studies with a manifest also run this check. Make `uv` available on Blender's PATH. In custom Blender scripts, call `scene_builder.require_layout_approval(project_root)` before creating or changing a scene. Keep production outputs inside their project. The standalone scratch demo needs no project.

## Run the example

From the repository root, choose a fresh output directory. Set `blender_path` to your Blender executable.

```sh
blender_path=/Applications/Blender.app/Contents/MacOS/Blender
scene_guide() {
  "$blender_path" -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P library/mannequin/scene_builder.py -- "$@"
}
scene_guide --demo --pose shoulder-touch --light window-left \
  --out scratch/shoulder-contact --render
scene_guide --demo --pose hand-lifted --light window-left --camera oblique \
  --out scratch/shoulder-raised --render
```

Open the root `index.json` for the relative output paths. Each view has its own numbered directory under `views/`, with an SVG overlay and a landmarks JSON giving pixel positions, world positions and visibility. Add `--render` for a PNG in the same frame, with the selected lighting and cast shadows. Layer the SVG at the same origin and scale as the PNG. Repeat `--camera` to choose several views, or omit it to render every configured view.

Inspect contact in more than one view. The named check reports the distance between two anchors in scene units and compares it with the named tolerance. A `within_tolerance` result describes the registered points. It cannot establish that surrounding surfaces meet without gaps or intersections. A link remains visible when two visible anchors separate, so consult the reported distance before interpreting the link.

The demo also exports the friend's elbow, wrist and two temple guides for the [SVG placement example](../python-svg/drawing/README.md#place-marks-from-anchors). These are unchecked construction points. Supply equivalent anchors on a production rig using its own bone, object or vertex names.

## Prepare a scene and presets

Use [scene_presets.json](scene_presets.json) as a starting point. Select a saved scene with `--blend scene.blend --config presets.json`. Use a trusted saved rig with assets already loaded, and add `--addon` when its VRM extension is needed. To start from a standalone VRM file, import it in Blender and save the intended scene. The builder reads saved scenes with scripts disabled and confines changes to the working process.

| Preset field | Meaning |
| --- | --- |
| `size` | Shared native width and height in pixels. |
| `poses` | Named selections of local object locations and XYZ Euler rotations in degrees. Use `rotations` triples of rig name, bone name and XYZ angles for joints. Existing constraints can affect the evaluated pose. |
| `cameras` | Named world-space locations and targets, with focal length in millimetres. Uses the shared projection helper's 36 mm sensor and square pixels. |
| `lighting` | Named ambient strength and area lights, with world-space location and target, power and size. The chosen preset replaces the loaded scene's world and disables its existing lights for rendering. |
| `points` | Label and object name, with optional bone or evaluated mesh vertex. With neither, the object origin is used. |
| `contacts` | Two anchor labels and a positive distance tolerance in scene units. |
| `occluders` | Explicit evaluated mesh names for ray checks. Set `surface` on a landmark to opt into these checks. Vertex anchors opt in by default. |

Visibility is `clear` or `occluded` only with a ray test against the listed meshes. With no applicable test, the result is `unchecked`. A point outside the view is `outside`. The ray test uses mesh geometry, including faces that might be transparent in a material. Select the meshes that matter to the decision and verify the guide against the render. Missing objects, joints and occluders stop the export with a diagnostic.

For illustration work, use `--render` and [obtain user approval of the chosen view](../../techniques/3d-reference.md#production-sequence) before roughs or cleanup. [Check the decision on resume](../project_state/README.md#check-user-approval). When recording it in [Project State](../project_state/README.md), keep its frame, actual inputs and chosen presets with the artifact revision. Use [Visual Review Toolkit](../visual_review/README.md) to compare registered guides that share the same camera and frame. Preserve private assets and derived views inside the owning private project.

## Lighting guides

Use these construction references to [plan the shadows](../../techniques/materials-and-lighting.md#shadows-in-the-rough) for a lit rough. Tested in background Blender 5.3.1 with Cycles, NumPy and the bundled OpenEXR Python module. Use a fresh directory inside the project. For the two-figure demo, run the helper above with `--lighting-guides` (includes `--render`).

```sh
scene_guide --demo --pose shoulder-touch --light window-left \
  --out scratch/shoulder-light --lighting-guides
```

For a posed mannequin with a [verified saved camera](#check-a-saved-camera-edit), preserve the saved scene setup. Run the standalone exporter on the trusted working file in a fresh process. It uses the saved active camera, frame, view layer and Cycles settings, skips compositing, stamps and sequencing, and never saves the scene. Disable multiview. Omit `--config` if no masks are needed.

```sh
"$blender_path" -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P library/mannequin/lighting_guides.py -- --blend "$scene" \
  --config "$mask_file" --out "$project/scratch/lighting-v1"
```

Use actual mesh and material names in the preset or a standalone JSON file. For example, two fabrics can share a mesh.

```json
{
  "shadow_masks": {
    "sleeves": {"objects": ["Left sleeve", "Right sleeve"]},
    "skirt": {"objects": ["Outfit"], "materials": ["Skirt cloth"]}
  }
}
```

Each list matches any listed name. When both lists are present, a pixel must match both. Unknown names stop export. A fully hidden selection produces an empty mask. The exporter assigns temporary pass indices in memory. Omit masks if shaders depend on those indices. Check the uncomposited render against the approved setup before sharing the guides. A changed layout needs fresh approval.

Each view's `lighting.json` lists the camera, frame, layer, size, files, depth range and visible pixel counts. All PNGs come from one render. The temporary multilayer EXR is discarded.

| File | Use |
| --- | --- |
| `render.png`, `value.png` | Compare the scene with a greyscale reading of combined linear light. The guide uses its own tone curve and can differ from the displayed render. |
| `direct.png` | Inspect direct diffuse lighting before surface colour. Includes all contributing lights. Both the surface angle and blockers affect the result. |
| `ao.png` | Locate occluded recesses. Open areas are bright. Low sample counts can leave grain. |
| `depth.png` | Check overlap. Near is bright, distant is dark, empty is black. Inverse depth is stretched per view between the 1st and 99th percentiles when distinct. |
| `normal.png` | Inspect surface turns. World X, Y and Z map to red, green and blue, with zero at mid-grey. |
| `mask-*.png` | Locate the visible part in white. Index passes have hard pixel edges. Redraw the final silhouette. |

Treat these as visual aids. Keep them out of the three-pass mean and cleanup input.

## Check a saved camera edit

For a [manual camera handoff](../../techniques/3d-reference.md#user-adjusted-blender-camera), keep a baseline copy before the user edits the working scene. Run this read-only check on the two trusted files in a fresh background process. Replace the example paths with those in the project.

```sh
"$blender_path" -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P library/mannequin/check_camera.py -- before.blend working.blend --viewpoint
```

Use `--viewpoint` for a reported change in camera angle or position. Omit it for framing edits such as lens shift or a render crop. The check compares the evaluated active camera's world transform, projection and render border (including Crop to Render Region) for perspective and orthographic views. It prints both views and which fields changed. Check the reported scene, frame and camera against the intended selection.

An unchanged view, missing file or absent requested viewpoint change stops the check. Ask the user to save if an expected edit is missing. If the user confirms saving, check the chosen path and whether navigation actually moved the render camera. A change in projection alone can reflect a shift or aspect change.

The check cannot see unsaved changes in another process or establish approval. Render the verified saved scene directly. The preset builder above replaces the scene camera and lighting for its own guides.

## Compare a figure revision

When changing the [figure](../../techniques/3d-reference.md#decide-what-the-figure-establishes) in an otherwise fixed scene, compare the saved original and the revised copy before evaluating the pose.

```sh
"$blender_path" -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P library/mannequin/check_camera.py -- selected.blend revised.blend --match-setup
```

This mode expects the same camera transform, projection, render border, render engine, output dimensions, scale and pixel aspect. It compares named light objects, their transforms, basic settings and render visibility in the active view layer. It checks the plain world background used by that layer, including a world override. It compares view transform, look, exposure, gamma and white balance for the scene and any image output override. A difference stops the check. Inspect the reported groups and the two saved values. A custom world shader requires manual review.

Check the intended scene and frame yourself. Light nodes, instancing, emissive materials, compositing and changes in occlusion can affect the result independently of these settings. Inspect both renders at the same scale for lighting, silhouette, contacts and margins. Obtain approval of the new render before using it.

## Check changes

```sh
uv run --locked python -B library/mannequin/check_scene.py "$blender_path"
```

The check compares saved camera edits and fixed setups, builds the two poses, verifies the PNG/SVG/JSON frames and the changed projection, exercises occlusion and a missing joint, and loads a saved test rig. It also checks the lighting passes, masks and saved-camera export.
