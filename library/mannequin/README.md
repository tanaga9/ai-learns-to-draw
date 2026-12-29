# Blender drawing guides

For an approved camera at 03, use [saved-camera structure guides](../visual_review/structure.md). The command checks Project State, projects the evaluated pose through the saved camera and keeps the approved image with the guides. The orbit examples below create new views for exploration.

For a prepared figure, use [interactive posing and surface contact](posing.md) to adjust IK targets and check the deformed mesh. For a shared scene with named pose, camera and lighting presets, use the [Blender Scene Builder](scene-builder.md).

For lit roughs, [export lighting guides](scene-builder.md#lighting-guides) from the saved Cycles camera or a Scene Builder preset. Inspect value, direct diffuse light, occlusion, depth, normals and selected parts in the same frame.

Project a few chosen points into transparent SVGs and JSON. Optionally render a PNG from each camera. Start with the [drawing decisions](../../techniques/3d-reference.md) if you are deciding which parts of a pose to keep.

[![Editable projection demo](preview.svg)](preview.svg)

The demo uses an original faceted block. Its eight points are construction marks. The flat preview is drawn from the demo polygons, with simple depth sorting and different lighting from the optional Cycles PNGs. The exporter never converts an imported model into finished contours.

## Try it without a model

Run from the repository root using a POSIX shell. Set `B=blender` if Blender is on PATH. No Python packages or extensions are required for the demo. [Blender background scripting](https://docs.blender.org/api/main/info_tips_and_tricks.html) runs the script with Blender's own Python.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
guide() {
  "$B" -b --factory-startup --disable-autoexec --python-exit-code 1 \
    -P library/mannequin/guides.py -- "$@"
}
guide --demo --render --out scratch/head-01
```

Open `scratch/head-01/preview.svg`. Compare `view-01.svg` with `view-01.png` by placing both at (0, 0) at their original size. The JSON contains the same point centres. The output directory must be new. Use another name for each run. To get guides only, omit `--render`.

Edit a copy of [block.json](block.json) to try another view. Keep the size for the demo comparison sheet. A positive azimuth moves the camera toward world +X from −Y. Positive elevation looks down. Commands below reuse the shell function above.

```sh
cp library/mannequin/block.json scratch/my-block.json
# Change views in the copy, for instance to [[-30, 0], [30, 0]].
guide --demo --config scratch/my-block.json --out scratch/head-02
```

## Use a rig or mesh

Use trusted files and keep restricted outputs local. The script resets its own background scene. It never saves over a source scene. For VRM, install the [VRM extension](https://vrm-addon-for-blender.info/) from Blender's extension repository. The [extension's scripting examples](https://vrm-addon-for-blender.info/en-us/scripting-api/) describe the importer. The script enables `bl_ext.blender_org.vrm` in the process. A different installation namespace needs adjustment. Stop if import requires licence confirmation and review the asset in Blender.

1. **Inspect names.** Substitute your paths. Choose one input mode. For a saved scene that depends on the extension add `--addon` with `--blend`.

   ```sh
   guide --vrm scratch/figure.vrm --inspect
   guide --blend scratch/figure.blend --inspect
   ```

2. **Map the required points.** Create `scratch/figure.json`. The names, vertex number and framing below are placeholders. Use the exact object names from inspection. In Pose Mode identify which bones start at the desired joints. For a first pass delete the tip and occluders and use just the bones. For facial work, select a vertex on the corresponding surface and verify it in two angles before adding more.

   ```json
   {
     "size": [800, 1000],
     "target": [0, 0, 1.2],
     "distance": 3,
     "lens_mm": 65,
     "views": [[0, 0], [45, 0], [90, 0], [0, 20]],
     "points": {
       "elbow": {"object": "Rig", "bone": "forearm.L"},
       "wrist": {"object": "Rig", "bone": "hand.L"},
       "tip": {"object": "HeadMesh", "vertex": 42}
     },
     "links": [["elbow", "wrist"]],
     "occluders": ["HeadMesh", "HairMesh"],
     "tolerance": 0.001
   }
   ```

   To see selected base indices in Blender's Python console, select vertices in Edit Mode, return to Object Mode and run the following with that mesh active.

   ```python
   [v.index for v in bpy.context.object.data.vertices if v.select]
   ```

   Base indices only transfer when evaluation preserves vertex order. Subdivision, remeshing and some modifiers can invalidate them. When uncertain, use named Empty objects positioned at the landmarks, with a point such as `{"object":"NoseMarker","surface":true}`. Parent the Empty to the correct moving part and verify that it follows the pose. Object origins do not automatically track a deformed surface.

3. **Pose.** Prefer a saved pose in a working scene for constrained rigs. For a direct FK test add a top-level field such as `"rotations": [["Rig","forearm.L",[0,0,25]]]`. This replaces the local XYZ Euler rotation in degrees relative to the parent/rest setup. Check the rig's axes. Animation, drivers or constraints can alter the evaluated result. Compare outputs with and without the field.

4. **Export and inspect.** Run the command matching your source.

   ```sh
   guide --blend scratch/figure.blend --config scratch/figure.json --render --out scratch/pose-01
   guide --vrm scratch/figure.vrm --config scratch/figure.json --render --out scratch/pose-02
   ```

   A VRM import starts from its initial pose. Opening a blend file uses its saved frame and lights. Demo and direct VRM imports receive a basic light. An off-centre or very large asset may need a custom setup. All modes create a new perspective camera, with horizontal 36 mm sensor fit, square pixels, no render border and 100% output. Input distances use Blender units. Set target and distance to fit your model. Elevation must be strictly between −90° and 90°. The script assumes a static pose with no camera-dependent geometry changes. It does not reproduce the source camera, compositor, rig UI or final shader appearance.

Camera cuts in the source timeline are detached in memory so each PNG uses the same camera as its SVG. The script disables visible render stamps and stamp metadata, including the source filename and custom note. It does not save these changes to the input scene. Check the image and remaining metadata before sharing.

## Read the result

[guides.py](guides.py) samples world positions from evaluated objects. A bone uses its head, a vertex uses its evaluated mesh position and a bare object uses its origin. The camera orbits while the pose stays fixed. [Blender's camera projection](https://docs.blender.org/api/main/bpy_extras.object_utils.html) gives normalized coordinates. SVG uses `x = u × width` and `y = (1 − v) × height`, with the origin at top left.

| SVG group / JSON state | Meaning |
| --- | --- |
| clear | No listed occluder blocked the ray before the point, allowing the configured tolerance in scene units. |
| unchecked | No masks supplied or surface checking off. Internal bone markers default to this state. |
| occluded | A listed mesh intersected the ray first. Hidden by default. |
| outside | Outside the frame or depth range. Hidden by default. |
| links | Straight construction segments between displayed endpoints. The segment interior is not tested. |

Vertex points default to surface checks. Override with `"surface": false` for a construction point or true for a surface marker. The test treats every triangle of a listed mesh as opaque, including lashes and hair cards. It ignores material alpha, unlisted objects and render-only modifiers. A clear ray does not certify an anatomically correct feature. Inspect the actual render. Show hidden markers by removing the group's display attribute. SVG circles carry the point name in `data-name` and `title`. JSON retains all points, including hidden ones. Keep the mapping beside the results.

## Check changes

```sh
python3 library/mannequin/check.py "$B"
```

[check.py](check.py) uses temporary directories, Blender and standard Python. It checks the perspective calculation against known geometry, Y direction, stable world anchors, profile occlusion, off-frame and unchecked states, SVG grouping, XML escaping, invalid indices and refusal to overwrite an output directory. It needs no downloaded assets. Review the rendered overlay separately after changes. These checks do not assess artistic quality.

The checks also render a temporary scene with a camera cut and stamps enabled. They compare the centre of a sphere in two PNGs against its projected coordinates within one pixel, check the transparent margins and look for the source filename and custom note in the PNG files. The saved-camera tests require Blender 5.3 with Cycles and OpenEXR. They exercise opposite viewport and render displacements, compare projected vertices with the visible mask and check that projection alone gives the same coordinates.

Tested locally with Blender 5.3.1 on Apple Silicon. The optional VRM path was exercised with extension 4.10.5. Model-specific bone names, indices, poses and visual quality are outside the demo's guarantees.
