# Interactive posing and surface contact

Use [pose_tools.py](pose_tools.py) from Blender's Python or [pose_panel.py](pose_panel.py) for a Japanese sidebar in the 3D Viewport. Both edit the same native IK targets on a prepared static rig. The sidebar runs for one Blender session. It requires no installation, embedded scripts or account. Tested in Blender 5.3.1.

## Start a session

Follow the [standard mannequin setup](../../techniques/3d-reference.md#start-from-the-standard-mannequin). Use the editor variant listed in the local reference index when available. Keep a baseline copy. On resume, confirm the user saved the intended working file. Never overwrite a master or use an autosave. Use a trusted project file and the associated profile. An arbitrary armature will need the preparation below.

From the repository root, set `root` to the registered project directory and `blender_path` to the Blender executable. Check the [layout gate](../project_state/README.md#check-user-approval) before opening the working copy for layout.

```sh
uv run --locked python -B -m library.project_state gate "${root:?Set the project root}" layout &&
  "$blender_path" --factory-startup --disable-autoexec "$root/layout/working.blend" \
    -P library/mannequin/pose_panel.py
```

1. Select the prepared rig. Open **N → Pose** if the sidebar is hidden. Use **記録** to bookmark a pose before experimenting. The bookmark holds one set of local bone transforms. **復元** restores it. **初期姿勢** restores the profile's starting pose. Both preserve the camera and palette. Use a separate file for each version worth keeping.
2. Use the figure's own left and right. Select the hips (**骨盤**), chest (**胸郭**) or head (**頭**) first. Select a hand or foot and drag the arrows. Use **肘の向き** and **膝の向き** for elbow and knee poles. G moves and R rotates. The axis buttons step in world coordinates. They always rotate the spine, chest, neck and head and always translate the poles. Select a body part from the panel to switch gizmos.
3. Set the horizontal support height (**高さ**) in millimetres. Choose the intended contact patch and press **合わせる**. **両足を合わせる** uses the lowest point of each foot. Reset height to zero after aligning a seated pelvis to an elevated surface. **傾きも補正** allows up to 20° of additional rotation for a specific hand or foot patch. Leave it off to preserve the angle.
4. Check **距離** for signed gaps and IK errors. **自己交差** also samples intersections within the evaluated body. Inspect the support from another angle. **操作枠** hides the controls. The view buttons change the viewport. Check the actual saved camera separately.
5. Save manually. Reopen the saved pose and verify the intended edit and contacts before relying on it. If the edit is missing or unsaved, pause and ask for a save. Show the [delivery-camera render for approval](../../techniques/3d-reference.md#production-sequence) as usual.

### Fit several contacts together

Use **記録** before a trial. Expand **接触をまとめて補正**, select the hands and feet that should touch the floor (world Z = 0), and enable **座面** for a seated pose. Set the seat height in millimetres, using zero for sitting on the floor. Optionally choose one pair under **近づける**. The pair takes precedence over its floor switches. Click **一括補正** to apply once and read the largest remaining error.

The solver can move the whole figure, slide a limb within reach and swing a seated knee clear of the floor. Moving the whole figure requires the standard editor's unlocked `CTRL_Root` bone. If a required control is locked, the operation restores the previous pose. It aims for 0.5 mm clearance at each selected region's lowest point. The pair uses the nearest sampled vertices. Check both views for bent limbs, intersections, sole angle and actual finger placement. Use **復元** if the silhouette suffers, or refine individual patches with **合わせる**.

In Blender Python, `contacts.fit_contacts(pose, supports=("R.hand", "R.foot"), pair=("L.hand", "L.foot"))` returns a pose report with `contact_error_mm`. Plane errors are signed and the pair distance is unsigned. Pass `seat_mm=0` for floor sitting. Run [check_contacts.py](check_contacts.py) on a standard editor copy using the background command for [pose transfer](#estimate-a-pose-from-one-image).

## Choose a pose from thumbnails

For a fresh layout, copy a compatible library template from the local reference index after the layout gate passes. Keep an existing working scene intact. Use the closest support pattern as a starting point. Check the agreed variation and contacts before refining the camera.

- In **Pose Mode**, open **N → Pose** and choose a category to filter the thumbnails in the current viewport and the **全身ポーズ** picker. **すべて** clears the shelf search. The buttons appear when the template contains categorized poses. Filtering leaves the current pose and bone selection intact.
- In **Pose Mode**, deselect all bones with **Alt A** in the viewport, then click a thumbnail in the **Asset Shelf**. Show the shelf from **View** if needed. With bones selected, Blender can apply only part of a pose.
- With the session panel, use **N → Pose → 全身ポーズ** and click the name below a thumbnail to switch the whole body while keeping the selected controls. Use **記録** before switching if you want to retrieve an edit later.
- The pose changes local bone transforms, including the root control. The camera, lights, object placement and materials stay in the scene. A preview can use a different view. Recheck support height, intersections, framing and the saved camera. A shelf selection grants no approval.

### Build a library

Use [pose_assets.py](pose_assets.py) in Blender's Python after the same layout check. Use trusted local files and keep sources, licence notices, records, previews and derived scenes together in their permitted workspace. Run with automatic scripts disabled. Use a static, unkeyed rig with matching rest skeleton, constraints and rotation modes.

1. To import a compatible PoseLoom v2 pose, call `extract(rig, path, identifier=code, title=name, tags=tags, url=url, sha256=digest)`. Supply the expected source hash. This reads only the embedded `rig.json` text, checks the skeleton and evaluated pose, then restores the prior transforms. Use `apply(rig, record)` to try it. Refit contact patches on the actual mesh.
2. Capture the adjusted result with a distinct ID for each variant. Keep the source record and record any changes. For a local pose, supply its own provenance. Contact labels describe intended supports. Verify them with `Pose.inspect()` and another view.
3. Save a square PNG of that pose on the target figure in a separate preview session. Give it the JSON file's stem. Keep one pair per pose in a dedicated folder. Install the assets into a fresh template copy, enable the shelf in Pose Mode and save under a new name. Each action contains one frame and a custom preview. The working file needs no external asset path.

```python
import pose_assets as assets

record = assets.capture(rig, identifier="reach-01", title="Reach", category="Standing",
                        tags=["standing", "reach"], source={"origin": "local study"},
                        contacts=["L.foot", "R.foot"], notes="Both feet on the floor")
assets.save(folder / "reach-01.json", record)
assets.apply(rig, assets.read(folder / "reach-01.json"))
# After rendering reach-01.png, in the template copy
actions = assets.install(rig, folder)
```

Use one short optional `category` per record with either `capture` or `extract`. Keep secondary descriptions in `tags`. The installer adds a category tag and appends a searchable token such as `【Standing】` to the Blender action name. In Blender 5.3 the category can use up to 57 UTF-8 bytes, leaving six bytes for the brackets. Use `assets.asset_name(record)` to look up that action. Older records keep their original names and appear under **すべて**. The shelf also works without the panel script by searching for the token in Pose Mode.

The installer rejects blank or duplicate IDs and action names, checks that Blender decoded each preview and rolls back additions on failure. To test pose exchange, categories, rollback, previews and full application without downloaded assets, run the background command at the end of this page with [check_pose_assets.py](check_pose_assets.py).

## Estimate a pose from one image

Use this optional route after the layout gate when the agreed reference permits local pose estimation. Use a tightly framed image of one person with the whole body visible. Keep the image, overlay, landmarks and resulting assets in the permitted workspace. The overlay contains the source image. The estimator accepts local model files and runs outside Blender. Check the model's provenance and terms before use.

Set `root` and `blender_path` as above. The example uses a fresh working copy of the standard static editor with the rig active, a permitted `reference.png`, and either a [MediaPipe Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) Heavy task in `heavy` or an [RTMW3D-x](https://huggingface.co/Soykaf/RTMW3D-x) 384 × 288 ONNX file in `rtmw`. Choose one or run both. The optional dependencies were tested with Python 3.12.

```sh
uv run --locked python -B -m library.project_state gate "${root:?Set the project root}" layout || exit 1
out="$root/layout/estimates"
input="$root/layout/reference.png"
uv run --locked --with mediapipe==0.10.35 python -B -m library.mannequin.estimate_pose \
  mediapipe "$heavy" "$out" "$input" --overlay
uv run --locked --with onnxruntime==1.23.2 python -B -m library.mannequin.estimate_pose \
  rtmw3d "$rtmw" "$out" "$input" --overlay
```

Inspect the matching JPEG before transfer. Turquoise marks the person's left, orange their right. White points have a score below 0.5. Scores are model-specific. RTMW3D assumes the crop contains a person. As a guard against empty crops, the decoder requires at least six of the twelve shoulder, elbow, wrist, hip, knee and ankle points to score 0.5 or higher. This heuristic can reject occluded figures and cannot verify that a person is present.

Check for two limbs assigned to one visible limb, even at high scores. Use a different crop or a library pose when detection fails. Choose fresh output names for retries. For repeatable comparisons, keep the same runtime and OpenCV versions. Changes in image resampling can shift the predicted coordinates.

```sh
method=mediapipe  # or rtmw3d
uv run --locked python -B -m library.project_state gate "$root" layout &&
  "$blender_path" --factory-startup --disable-autoexec --python-exit-code 1 \
    "$root/layout/working.blend" -P library/mannequin/transfer_pose.py \
    -P library/mannequin/pose_panel.py -- "$out/reference-$method.json" "$out/pose-$method.json"
```

This resets the rig to its prepared starting pose, applies the candidate, and writes a new [pose record](pose_assets.py). The scene remains unsaved. Use a fresh copy for each candidate. To write only the record, add `-b` before the scene path and omit the panel script. The default view looks along Blender +Y with +Z up. Append `--camera` only when the active camera rotation matches the source. No focal length or camera position is recovered.

- [estimate_pose.py](estimate_pose.py) stores image and model hashes, normalized image coordinates from the upper left, and hip-centred 3D points with X right, Y up and Z towards the viewer. MediaPipe supplies world landmarks. RTMW3D treats the full image as one padded person box. Its [SimCC decoding convention](https://github.com/Tau-J/rtmlib/blob/main/rtmlib/tools/pose_estimation/rtmpose3d.py) supplies relative depth. Typical limb lengths give an approximate image scale under weak perspective. Neither route measures the subject's actual dimensions.
- [transfer_pose.py](transfer_pose.py) uses the standard editor's named bones and neutral snapshot. It estimates torso orientation, limits head rotation and fits limb directions to the rig's lengths using hand, foot and pole controls. It places the lowest body point 0.5 mm above world Z = 0. Inspect the clearance report, flagged joints and overlapping ankles. A small IK residual only confirms that the rig reached its targets.
- Inspect the input view and a second angle. [Fit agreed contacts together](#fit-several-contacts-together) if useful. Correct depth, hand and foot orientation, overlaps and remaining gaps with the [pose panel](#start-a-session). Never infer approval from a detection. Save the adjusted scene separately and verify the saved pose.

Run `uv run --locked python -B -m unittest discover -s library/mannequin/tests` to test landmark decoding without weights. To test the transfer, run `"$blender_path" -b --factory-startup --disable-autoexec --python-exit-code 1 "$root/layout/working.blend" -P library/mannequin/check_transfer.py` on an approved standard editor copy. It checks two camera frames, limb directions, IK reach, floor clearance and rollback on invalid input or failed saves.

## Scripted adjustments

In a fresh Blender process, check the project gate before editing. For a custom production script use `require_layout_approval(project_root)` from [approval.py](approval.py). Add this module directory to the Python path. Example for a working figure already close to the support plane:

```python
import bpy
from mathutils import Vector
from pose_tools import Pose, snapshot, restore

pose = Pose(bpy.context.object)
before = snapshot(pose.rig)
pose.move({"L.hand": pose.position("L.hand") + Vector((0, 0, 10 / pose.mm))})
pose.rotate("head", "Z", 5)
pose.fit(["L.foot", "R.foot"], height=0, gap_mm=0.5)
print(pose.inspect(collisions=True))
restore(pose.rig, before)  # omit to keep the edits in memory
```

- Positions and plane heights are world coordinates in Blender units. Angles are degrees. `pose.mm` is millimetres per Blender unit. Move interacting targets and poles in one `move` call. The rig must keep the targets independent of the pelvis to hold them while moving the torso.
- `fit` takes one region per control at a common height. Use separate calls for different heights. It translates along world Z. Optional `tilt=True` rotates the control to raise an obstructing edge first. It does not articulate fingers. A requested patch may touch while another part lifts. Inspect each required patch separately.
- Each library adjustment rolls back its own transform changes on failure. The default reach tolerance is 1 mm. The fit tolerance is 0.25 mm around the requested gap. The default gap of 0.5 mm leaves a small margin above the surface. The guard rejects penetration beyond tolerance on the corresponding hand, foot or seat. Native Blender dragging bypasses these checks. If a target is out of reach, move it closer or adjust the pelvis before fitting.
- `inspect` reports the lowest body vertex and minimum patch distances. A negative value indicates penetration of the specified horizontal plane. A desk or seat has finite extent, so verify overlaps separately. The check does not estimate weight or pressure. Optional [BVH](https://docs.blender.org/api/current/mathutils.bvhtree.html?highlight=bvh) sampling finds up to eight separated examples of crossing triangles on the body. Coordinates are near the crossing. Existing folds can register too. Props, hair, clothing on separate meshes and automatic collision repair are outside this check.

## Prepare another rig

Use a static, unkeyed pose, unlocked IK controls and a single body mesh parented to the armature. Keep the existing [IK constraints](https://docs.blender.org/manual/en/latest/animation/constraints/tracking/ik_solver.html) active. Each chain must end at its same-armature target. Use a rotation control that drives the end part for tilt. Validate viewport and render modifier settings against each other.

- Set `rig[PROFILE]` to a JSON string with three maps. `controls` maps logical keys to pose bone names. `chains` maps IK control keys to the constrained bones whose tails should reach those controls. `regions` maps each patch name to its `control` key and a `guard` region covering the surrounding surface.
- Set `body[PROFILE] = True`. For each region add a float point attribute named `contact.<region>` to the body. Mark vertices in the original mesh with 1 inside and 0 outside. Samples at or above 0.5 after evaluation count towards the distance. Use surface patches appropriate to the rig. Review boundaries after smoothing and subdivision.
- For the sidebar include controls `hips`, `spine`, `chest`, `neck`, `head` and both `L.` and `R.` variants of `hand`, `elbow`, `foot`, `knee`. Define `seat` and both sides of `hand`, `palm`, `tips`, `foot`, `heel`, `sole`, `toes`, `instep`. Set `rig[START] = json.dumps(snapshot(rig))` to define the reset pose. Import the constants from `pose_tools`. Store the adapter and asset in their permitted workspace.

Run the generated test rig without private files. [check_pose.py](check_pose.py) covers reach, rollback, unit conversion, transforms, tilt and intersections.

```sh
"$blender_path" -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P library/mannequin/check_pose.py
```
