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
