# Using 3D as a drawing mannequin

**Decide what the model is for before posing it.** A small block can answer a question about a turn. A posed rig can establish a chain of joints. Neither settles how a character should look. Judge the drawing with the guide hidden.

[Figure drawing research](figure-drawing.md) · [Runnable Blender example](../library/mannequin/README.md) · [Editable comparison](../library/mannequin/preview.svg)

![A faceted construction block with projected guides in four views](../library/mannequin/preview.svg)

The gold centre line connects selected surface points. A missing segment means one endpoint is hidden. In the profile, the nose still projects clearly while the far eye marker disappears. In the last view the two lower central marks nearly coincide. Preserve the turn but decide how to separate nose and mouth in the rough. The block was designed for this projection experiment. Its proportions have no authority as a head model.

## When to use 3D

Name the spatial question in the intended crop. Would a wrong answer change the action, depth or support? Can the agreed 2D guide already answer it? Follow explicit requirements in the brief. Otherwise use the smallest check that settles the question.

| What remains uncertain | Useful scope |
| --- | --- |
| Expression, the sweep of hair, clothing design, an abstract background or coloured light | Usually stay in 2D. A portrait or overhead crop can be clear even when very few joints show. |
| One head turn, a foreshortened hand or the angle of a prop | Check just that part and the adjacent forms needed to read its orientation or contact. Keep the agreed 2D layout elsewhere. |
| A complex pose, strong foreshortening across limbs, contact between people or support from furniture | Stage the connected forms together. Include the full body when the weight depends on it. |
| An unusual viewpoint or a cast shadow whose projection affects the action | Test camera, occlusion or the caster and receiving surface together if their relationship is unclear in 2D. |

Record what the test establishes in the plan. If 3D becomes useful later, set up or reuse the Visual Development Board before building. The [production sequence](#production-sequence) also applies to a partial blockout. Identify its limits when showing the render. Approval of a hand study establishes only the agreed hand relationship.

## Pick the least complicated useful reference

| Need | Practical choice | What remains to draw |
| --- | --- | --- |
| A quick check in a drawing application | [CLIP STUDIO PAINT](https://www.clipstudio.net/ja/functions/02.html) offers poseable figures and hand input. Its [head model](https://www.clipstudio.net/ja/news/202303/14_01/) allows adjustment of the features. | Gesture, identity, expression and line design |
| A new figure blockout | Start with the [standard mannequin](#start-from-the-standard-mannequin) when its proportions and controls fit the brief. | Character design, clothing and soft contours |
| A recurring character with a specific design | Create a character in [VRoid Studio](https://vroid.com/en/studio) and export VRM. Check the model and asset terms before use. | A design sheet showing what the artist accepts in several views |
| Several versions of one camera setup | Use Blender, a rigged scene and optionally the [VRM extension](https://vrm-addon-for-blender.info/). A few primitives can stand in for props. | Storytelling, overlaps, contact and intentional shape changes |
| A tense grip or soft tissue pressed against an object | Observe a real hand with a similar prop or take a permitted photo. Use 3D for camera and scale if needed. | Pressure, compression and a readable finger grouping |

A physical doll is quick to reposition and inspect in the hand. A virtual one makes it practical to save the camera, revisit a pose, hide clothing and compare projections. Both can show a physically unsupported stance. Check contacts from the side.

## Start from the standard mannequin

For a new 3D figure, check the local index in `private/README.md` if present. Use the listed standard base when it fits the agreed subject, proportions and required movement. Follow its setup notes for the current version, controls and usage terms. If unavailable or unsuitable, select another permitted reference that meets the brief. Check with the user before changing an agreed model or direction.

After the [layout gate](../library/project_state/README.md#check-user-approval) passes, copy the neutral scene or append just the rigged figure collection to a copy of an existing set. For a private base, keep the working scene and derived guides in the project's [private workspace](../WORKFLOW.md#private-workspace) even when the final illustration will be public. Share only cleared files.

Preserve the rig controls, materials and attachments. Record the source version and adaptations locally. On resume, continue from the project's saved scene. Follow the [replacement procedure](#decide-what-the-figure-establishes) for a change of figure.

For a prepared rig, start from a [pose thumbnail](../library/mannequin/posing.md#choose-a-pose-from-thumbnails) when its supports match the agreed pose. A permitted full-body reference can also provide an [estimated pose](../library/mannequin/posing.md#estimate-a-pose-from-one-image). Check left and right on the overlay, then inspect depth from a second view before relying on the estimate.

Use the [Blender pose panel or IK library](../library/mannequin/posing.md) to place the pelvis, hands and feet. After transfer, optionally [fit agreed contacts together](../library/mannequin/posing.md#fit-several-contacts-together) and compare the silhouette with the original pose. Choose the surface the brief calls for, such as fingertips or palm. Recheck other contact points after a tilt. If the user adjusts the pose, wait for a save and verify the intended change in the saved scene before rendering.

- **Appearance.** Keep simple face and hair guides when they clarify head turn or overlap. Hide distracting guides in both viewport and render. Use distinct garment colours to test colour placement or a skin-matched opaque palette to suppress temporary boundaries. Block in any clothing volume that affects the silhouette or contact. A garment can bridge adjacent forms while retaining their volume. Recheck the silhouette where the torso bends or a limb bears weight.
- **Pose.** Check proportions from front, oblique and side views. Test the hardest bend with the rig's controls. Inspect the ankle joins, toe direction and actual contact surfaces after posing. If toes move as a group, check any required individual placement separately. [Preset views](../library/mannequin/scene-builder.md#prepare-a-scene-and-presets) help with inspection. Use the intended scene camera and lights for the approval render.
- **Handoff.** At 03, give every rough artist the agreed face, hair, outfit and palette alongside the fixed pose and contacts. Identify any stand-ins to redraw, especially garments whose boundaries are hidden. Check the rough mean at 05 and the cleanup at 07 for lost design cues or unintended details copied from the mannequin.

## Decide what the figure establishes

At 02, state which cues the roughs must preserve and which they should redraw. A useful test is to ask what would go wrong if all three artists copied the same contour.

| Decision | Establish in the blockout | Leave open when the brief allows |
| --- | --- | --- |
| Head and gaze | Head turn, eye line and enough hair mass to test what it hides. Add simple eye or mouth cues if direction is ambiguous. | Facial details, expression nuances and individual locks |
| Clothed figure | Rib cage, pelvis, bend and enough volume to read the silhouette through the garment. Check the side view for exaggerated projection or pinching. | Soft contours, seams, folds and shading |
| Support | Which surface bears weight, its orientation and the space around it. Check how the hand or foot joins the limb. | Fine detail that does not change the contact |

Test the hardest bend on the intended rig early. Inspect the deformed surface from a second angle. A wrist near a table can still leave the palm floating. If a simplified extremity hides a required contact, refine it locally or try a better suited rig. Record separate parts, disabled controls and pose-specific corrections. Recheck their joins after any pose edit.

**When the user flags a shape**, preserve their observation and check the surrounding structure before adding detail. If the fault is visible in 3D, correct it there and show the revised view. If the user wants the final contour decided in drawing, agree on a plausible provisional shape and name the later check. Carry that distinction into the rough brief and cleanup instructions. A camera choice alone leaves a disputed shape open.

**When replacing a figure**, work on a copy of the selected scene. Keep the agreed camera, crop, lighting and supports fixed unless the user wants those changed. [Compare the saved setups](../library/mannequin/scene-builder.md#compare-a-figure-revision), then compare both renders at matched scale. Check the new silhouette, contacts and margins even when the camera matches. Within the same direction, [reopen 02](../WORKFLOW.md#who-decides) and register the new render for approval. Keep earlier roughs and cleanups attached to their original guide.

## Production sequence

At [00](visual-brief.md#00b--gather-references), distinguish exploratory renders on the Mood Board from the production setup. Agree on the scope of any new exploratory views first. At 02, present the chosen production view for approval even if it uses the same camera.

When a [Refined Anime composition](../styles/refined-anime/README.md#share-the-selected-image) was selected, open the exact approved image before staging the scene. Use its framing, gesture and placement as targets. Verify the actual support and depth in 3D. Show the chosen render beside that image at matched size and explain any corrections. State [which features each reference governs](../styles/refined-anime/README.md#reference-priorities-by-feature). Mark temporary hair, clothing, colours and lighting explicitly. After the board review, pass both images and the same decisions to every rough artist.

1. **Agree on direction.** Follow the [brief and pose checks](../WORKFLOW.md#from-brief-to-delivery) before production. When a real-world technique matters and the variation is open, show permitted sourced options and agree on the variation and contacts before posing. Identify the horizon, crop and gaze target. Identify the uncertain connection. Keep the character sheet nearby. Revisit a weak pose with the user.
2. **Set up a working copy.** For figures, [check the standard mannequin](#start-from-the-standard-mannequin) first. Use a trusted local asset. Keep its source, terms, attribution, allowed outputs and any distribution limits with the study. Permission to show an illustration does not establish permission to share a model or a scene that contains it. Keep source scenes, textures and derived guides local unless cleared.
3. **Block the ground and props.** Match seat height, handle thickness and supporting surfaces. Place the pelvis and rib cage before limbs. Inspect the silhouette, then orbit to check penetration, floating feet, shoulder attachment and whether each hand reaches the object.
4. **Pose on the intended rig.** In Blender Pose Mode, use the rig's controls when available. Move an IK target for contact and check the bend direction. With forward kinematics, rotate parent joints before children and recheck the wrist. Test the near and far limbs separately. A constrained or driven bone may ignore a direct rotation. Save the working pose before experiments.
5. **Choose the camera.** For perspective, choose the viewing position first. Moving the camera changes relative near and far sizes. At a fixed position, changing focal length primarily changes framing. Moving back and lengthening the lens to recover the crop reduces near/far size differences. Compare with a neighbouring view and inspect the chosen frame again. See [Blender's camera manual](https://docs.blender.org/manual/en/latest/render/cameras.html?highlight=lens+type).
6. **Show the chosen render.** As soon as the blockout is ready, show the delivery-camera render and explain the pose, contacts, framing and lighting it establishes. Add a second view when useful. Record the user's explicit approval of that version and scope before any direct cleanup preview, rough work or production cleanup. If the setup changes substantially, show the revised render and wait for approval again. [Check the approval on resume](../WORKFLOW.md#who-decides).
7. **[Return to the board](visual-brief.md#return-to-the-board-at-02).** Place the approved render beside the original references and user guides on the same Visual Development Board. Show the comparison and settle design differences before preparing the shared rough brief. Repeat after a replacement render is approved.
8. **Preview if useful.** After the board review, use a [direct cleanup preview](#direct-cleanup-preview) if it would change what you ask the roughs to clarify or the user wants to see one.
9. **Take only the guides you need.** For a head, keep the turn, eye band, a few centre points and visible side plane. For a gesture, keep the spine, shoulders, elbows, wrists and contacts. The [exporter](../library/mannequin/README.md) supplies projected points and optional PNGs. For [shadow planning](materials-and-lighting.md#shadows-in-the-rough), compare the approved view with [lighting guides](../library/mannequin/scene-builder.md#lighting-guides) from the same setup. Keep these references out of the blend and model inputs.
10. **Draw the roughs.** For an original composition, follow the [three-pass plan](production-planning.md#starting-from-scratch). Toggle off the model. Lay out the major shapes from memory of the intended action, then compare the hard relationships. Revise the projection where it harms readability. Try a different jaw taper, lid tension, brow asymmetry, hair masses or spacing between fingers. Preserve support and the requested action. Check both views side by side without the guide.
11. **Validate the drawing.** Show the image at use size. Check the face without hair ornaments and the grip without cast shadows. Have a viewer describe the action before offering a diagnosis. Record changes and unresolved concerns. Use the [same review standard](production-planning.md#review-the-result) for assisted and unaided work.

For a documented example, [ハラケン's Blender demonstration as reported by いちあっぷ](https://ichi-up.net/2021/25) changes apparent head size after projection. [Feliwinl's community tutorial](https://tips.clip-studio.com/ja-jp/articles/16801) illustrates switching views and hiding the 3D layer. These are examples of decisions an artist can make, not fixed proportions.

## User-adjusted Blender camera

1. **Prepare a working copy.** Preserve the starting `.blend` and render. Give the user an independent active camera, including its own camera data. Open in camera view with **Camera to View** enabled for navigation. Tell the user which file to save after adjusting the view.
2. **Verify the save before rendering.** If the user reports an adjustment, [compare the saved active camera](../library/mannequin/scene-builder.md#check-a-saved-camera-edit) against the last handoff. Use `--viewpoint` for angle or position changes. Check the intended file, scene, camera and frame. A changed timestamp or viewport alone cannot establish the edit. A separate Blender process sees only saved data. If the latest edit might still be unsaved, verify the live save state or ask the user to save before relying on an intermediate version.
3. **Pause for missing edits.** If Blender shows unsaved changes, the file is missing or the reported camera adjustment is absent, ask the user to save the working scene and wait. For example, “Please save in Blender with Cmd+S on Mac or Ctrl+S on Windows or Linux, then let me know. If you used Save As, which file did you choose?” Never take over the save or use a recovery file, backup or earlier view as the selection. If the saved camera still looks unchanged, check the active camera and Camera to View with the user. Skip the change check when the user explicitly keeps the original view.
4. **Review the exact frame.** Preserve a copy of the user's saved scene. Render its active camera at delivery aspect ratio with the saved shift and crop. Check all four edges, especially fingers, toes and props, along with support and overlaps. For a position-only correction within the picture, try lens shift on a separate copy while keeping camera position, rotation and focal length fixed. Verify the opposite edge too.
5. **Record the user's choice.** Distinguish selecting a viewpoint from accepting the final crop. Show the saved view and any proposed adjustment, then [record approval](../library/project_state/README.md#check-user-approval) against the chosen render. Preserve its matching scene, camera settings and render together.

## Direct cleanup preview

[02a · Optional preview](../WORKFLOW.md#optional-3dcg-preview-before-roughs) tests how an approved blockout might translate into the intended illustration. Use it to settle a question while the rough brief can still change.

1. **Name the question.** Identify what must survive and what the model can suggest. For example, check whether the hand stays distinct from a dark coat or whether the intended light still draws attention to the face.
2. **Check the input.** Verify [approval of the exact production view](../WORKFLOW.md#who-decides) and separately check [backend and sharing permissions](model-assisted-cleanup.md#cleanup-backends). Submit only the approved camera render in its original frame. Keep the scene, reference sheets and other views out of the request. If a requested preview is blocked, explain why and preserve the render.
3. **Run a separate preview.** Use the intended treatment and label the result as a preview. For [img2img](model-assisted-cleanup.md#check-an-img2img-pass), check the actual guide and frame. When comparing strengths, start each trial from the same approved render. Hold prompt, model, seed and framing fixed where supported. If one trial preserves the pose and another improves the drawing, an intermediate strength can test that trade-off. Record the input revision and settings privately.
4. **Inspect and show the comparison.** Judge each preview alone. Show the approved render and labelled results at matched scale, ordered by strength when comparing strengths. Check the silhouette, light and crop, including any mannequin shapes that carried through. For figures, compare matching crops of the face and critical contacts. Include enough of the limb, support and frame edge to see a change in weight or lost margin. Report pose fidelity and drawing quality separately. A more convincing face can accompany a changed action. If the user's choice is pending, wait for it.
5. **Return to the rough brief.** Translate useful evidence into concrete instructions such as “leave a sliver of lit fabric between the fingers and the cuff.” Keep the preview out of the independent drawing sessions and the production guides. Preserve the approved setup when only the preview drifted. For a substantial setup change, show the revised render and regain approval before proceeding.

Save the preview and observations with the project. For a later comparison with Stage 1, match the model, prompt, seed, strength and frame where possible so that only the guide changes. Note any remaining differences. Record user feedback separately from the lead's judgment. Continue with the [three roughs and their mean](production-planning.md#starting-from-scratch). Stage 1 uses the reviewed rough guide. Optional Stage 2 uses the intact Stage 1 selection.

## Worked exercise · one character across views

Use an accepted neutral drawing and a simple character description. Select two identity cues in the face itself, such as the slope of the upper lid and the shape of the cheek. Decide what must stay recognizable before looking at the model.

| Pass | Keep | Redesign or check |
| --- | --- | --- |
| Front | Head height, centre line and approximate eye band | Compare eye openings, lower face and expression with the design sheet. |
| Three-quarter | Direction of turn and which side is nearer | Construct the far eye against the temple. Check where the nose overlaps the cheek. Rebuild the hair part and the visible ear. |
| Profile | Forehead, nose and chin depth order | Draw the negative space beside the nose and lips. Do not reveal a hidden iris to satisfy a two-eye template. |
| Looking down or up | Pitch and overlap of large planes | Resolve the lower lid, jaw edge and neck attachment again. Do not force a mouth marker through the upper lip. |

Save the plain rough and a guide overlay separately. Match head height for review. Ask what changed in identity before revealing camera angles. If two views disagree, first check camera distance and pose, then compare the independent drawing decisions. A target angle describes the reference camera. A drawn face need not be a literal projection.

## What the coordinates can and cannot tell you

- **Bones represent pivots.** A head bone does not locate the mouth. A wrist joint inside a sleeve is useful even when invisible. Draw those guides through the figure when checking construction.
- **Surface anchors require a map.** Choose points on the evaluated mesh and verify them in several views. An iris centre, inner corner and upper lid may be on different material layers. Name left and right from the subject's perspective. Save the mapping with the exact asset revision and pose.
- **A silhouette is view dependent.** A fixed chin point can be hidden in a high view. The apparent contour comes from whichever surface forms the current boundary. Determine that boundary afresh. Connecting jaw markers cannot recover it.
- **Visibility depends on the test.** A ray can pass through an eye opening if the eyeball is omitted. Conversely, opaque tests can hide points behind transparent hair cards. Include relevant surfaces, check against the render, and keep an explicit unknown state when visibility was not tested.
- **Avoid false precision.** Pixel agreement checks projection. It says nothing about a plausible stance, a convincing smile or the quality of the mannequin. A threshold for ray intersections is a numerical tolerance, never a rule for facial proportions.

## What to record

For a short [study](../templates/study.md), record the source and permitted use, pose or frame, viewpoint, distance, lens, crop, anchors consulted, any paths reused or traced, deliberate departures, one visible failure and the next check. If a study forbids references, honor that constraint throughout. Do not substitute earlier guides.
