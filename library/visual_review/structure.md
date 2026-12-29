# Compare structure before colour

At 03 the lead checks the full frame and a difficult overlap in each [independent pass](../../techniques/ensemble-rough-sketching.md#check-structure-before-colour). On the 2D route use the agreed layout at matching scale and record the same checks directly. This tool handles the 3D route. Use a partial render only for the features it establishes.

## Prepare one set of guides

Finish the [board review](../../techniques/visual-brief.md#return-to-the-board-at-02) and check sharing permissions. Run from the repository root. Stop if a gate fails. The project needs a current approved render with the saved scene registered as a direct input. Use the scene **artifact ID** for `--scene`. All file arguments after the project, except the Blender executable, are relative to that project. Choose fresh destinations.

```sh
project=artworks/example
structure_review() {
  uv run --locked python -B -m library.visual_review.structure "$@"
}
uv run --locked python -B -m library.project_state gate "$project" rough
```

Create `layout/landmarks.json` under the project. Replace these sample names with names in the saved scene.

```json
{
  "points": {
    "Elbow": {"object": "Rig", "bone": "forearm.L"},
    "Wrist": {"object": "Rig", "bone": "hand.L"},
    "Grip": {"object": "GripTarget"}
  },
  "links": [["Elbow", "Wrist"]],
  "details": {"Hand and handle": [100, 120, 200, 180]},
  "passes": true,
  "shadow_masks": {"handle": {"objects": ["Handle"]}}
}
```

- Choose at least one point. Use the evaluated object origin, a pose bone head or a mesh `vertex` index. Choose a real contact landmark on each side where possible. A target alone cannot establish contact. Links join pairs of point names.
- Each detail is a rectangle in original pixels, measured from the top left as x, y, width, height. Include adjacent forms. The command saves a 2× crop of the approved reference and adds a matched jump to the viewer.
- For complex overlaps or lit roughs use `passes` to include depth, normals, value, direct diffuse light and ambient occlusion. Optional `shadow_masks` selects visible mesh objects or materials and also enables passes. These require [Cycles and OpenEXR in Blender 5.3](../mannequin/scene-builder.md#lighting-guides). Omit both fields for projection alone. Document unavailable evidence and resolve critical uncertainty before continuing.

```sh
structure_review prepare "$project" --scene scene-01 --config layout/landmarks.json \
  --out layout/guides-01 --blender blender
```

The command reads the saved active camera, pose and frame in a separate Blender process. It accepts single, full-frame perspective or orthographic views and forbids pose and camera overrides. It checks approval, scene and render versions, output size and any recorded `camera` and `frame_number` settings. Landmarks use Blender's render evaluation even for projection alone. Choose vertex indices on the render mesh if modifiers change topology. Inspect alignment on the approved image, especially if compositing, lens effects or external assets can change the result. Stop on an unexplained mismatch.

Use a fresh directory and repeat the review for packets created before version 2. Earlier exports used viewport geometry and could carry a scene path or note in PNG metadata. Current exports disable Blender's stamp fields. Keep old evidence local.

Keep `packet.json`, the mapping, `approved.png`, `projection.json`, `projection.svg`, details and optional passes together. The approved display copy flattens transparency on white. A new pass render can differ from the approved image. Projected depth measures distance along the camera axis. The depth image indicates visible surfaces with nearer areas brighter. In-frame landmarks are marked `unchecked` because joints can lie inside or behind forms. Identify hidden points, near and far surfaces, estimates and stand-ins in the [shared brief](../../templates/rough-brief.md).

## Change limits

Copy the relevant [rough brief](../../templates/rough-brief.md) rows into the optional `changes` list in the mapping before running `prepare`. Here is a fragment for the example above.

```json
{
  "changes": [
    {"kind": "fixed", "cue": "Keep the thumb behind the handle.", "detail": "Hand and handle"},
    {"kind": "adapt", "cue": "Fit the cuff to the wrist without hiding the grip.", "stage": "colour"},
    {"kind": "free", "cue": "Choose the spacing of folds.", "stage": "colour"},
    {"kind": "exclude", "cue": "Do not add a bracelet."}
  ]
}
```

Each cue states what a reviewer can see. Use `detail` to jump to a named rectangle. Omit `stage` for both passes or choose `structure` or `colour`. Audit shows all rules. A free choice asks whether the artist stayed within the agreed scope. A change to the approved framing or pose requires reopening that decision.

In **Change limits**, mark each applicable row **Pass** or **Issue**. Leave uncertainty unchecked and describe it in the notes. Saving **Keep** requires every row to pass. A structure receipt must contain the matching ordered `changes` and `checks` arrays when configured. The command checks them again before colour. Changing the rules requires a fresh packet and review.

## Review each artist separately

Use original-size unrotated sRGB PNGs. Keep the lead's comparison files separate from artist inputs. Repeat for every pass with its own files.

```sh
structure_review compare "$project" --packet layout/guides-01 \
  --stage structure --drawing rough/a/structure.png --out review/a-structure.html
```

1. Open the offline HTML. Read the whole unassisted first. Use **Side by side** and the detail buttons to inspect the same region on both images. Drag or zoom either pane. Trace each attachment through occlusion and check both contact surfaces.
2. Use **Overlay** and the opacity control, **Projected joints**, or **Edges** (approved cyan, drawing red). Edges include shading. Use **Reference** to inspect depth and masks. Under **Measure**, choose a landmark and click its estimated location on the drawing. The viewer reports signed x and y offsets and distance in original pixels. Leave unverifiable points unmarked.
3. Hide the guides, return to **Fit** and judge the action again. Under **Record visual review**, note the whole, critical overlap, support and unresolved issues. Save the JSON in the project, here as `review/a-structure.json`. A consequential uncertainty or failure goes back to that artist. Retain prior evidence and compare the revision in a fresh file.
4. Register each construction PNG as an artifact in [Project State](../project_state/README.md). Include its ID in the `parts` of the shared `structure` goal or a per-pass goal such as `structure_a`. The lead records the visual decision with the reviewed drawing IDs in `evidence`. An agent review suffices unless a human judgment takes precedence. A human rejection remains in force until resolved for that version.
5. After all required structures hold, verify each immediately before colour and on resume. The shared goal, when present, and each matching per-pass goal must have a current `keep`. A local JSON file cannot override Project State. Neither command writes decisions.

**Difference** computes absolute RGB differences at the original resolution before zooming or fitting the result. Small changes can still be hard to see at reduced scale. Move over either pane for the original RGB pair and the change in weighted sRGB brightness at the same source pixel. These readings exclude overlays and joints. They help locate shifts in lighting but do not score anatomy or decide whether a change is permitted.

If the [production log](../project_state/production-log.md) is enabled, successful exports and comparisons update its local inventory. Keep the review JSON in the project for the colour comparison.

```sh
structure_review verify "$project" --packet layout/guides-01 \
  --structure rough/a/structure.png --review review/a-structure.json
```

Verification checks current approval, packet contents, image size and the exact review. The JSON requires `stage` equal to `structure`, `packet` and `drawing` equal to the SHA-256 digests of `packet.json` and the construction image, a `keep` decision and a nonempty `observation`. The reviewer judges the picture. These checks cannot authenticate the reviewer or grant user approval. Changed guides or construction require a fresh comparison and review.

## Recheck colour

```sh
structure_review compare "$project" --packet layout/guides-01 \
  --stage colour --structure rough/a/structure.png --review review/a-structure.json \
  --drawing rough/a/colour.png --out review/a-colour.html
```

The tool rejects a colour pass with identical visible pixels after flattening on white, even if PNG compression, metadata or colour mode differs. Switch **Reference** between the approved image and the checked structure. Inspect the whole and the same contacts after fitting hair, clothing and lighting. Use **Grayscale** to check how shadows and highlights change the apparent form. Reopen the earliest affected drawing if the action or depth order is lost.

For retrospective analysis use `--stage audit` in the first comparison command. An audit cannot qualify a structure for colour. Keep all derived files within the source's sharing limits. HTML embeds the reference and drawing. Never send the packet, constructions or comparisons to the mixer or cleanup model.
