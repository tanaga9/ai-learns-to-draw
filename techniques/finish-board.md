# Finish Board

[Workflow](../WORKFLOW.md#standard-route) · 07–11 · Choose a finish with the user

The [Visual Development Board](visual-brief.md) preserves the initial Mood Board and any design refinements agreed after 3D layout. The **Finish Board** shows what the actual candidates deliver. Keep the original board and Visual Brief intact. The **working SVG** holds the reversible assembly. A board card points to a saved version of that SVG or to a source image.

## When to use it

After the first cleanup or during final review, listen for a specific choice. “I like A's face, but the fabric feels flat” can call for a comparison of the jacket alone. “Can we keep this cuff?” may need only a smaller clip. Use existing returns first. Offer [another base model](model-assisted-cleanup.md#another-base-model) when a different treatment would answer the question. The user may also request it directly.

A single satisfactory image can go straight to review and delivery. A model comparison, a layered SVG and a Finish Board are independent options. A comparison can end with A unchanged. Once the user has selected a passing result, reopen only what they ask to reconsider.

## Compare with the user

For a large batch, [shortlist candidates](model-assisted-cleanup.md#shortlist-with-the-user) before arranging the board. Carry over the candidate IDs and distinguish tentative marks from confirmed decisions. The viewer, board and [finish panel](#choose-parts) each keep their own state. Use the viewer to compare whole returns, the board to discuss options and the panel to try a mix on the working SVG.

After independent review, label consequential [brief checks](visual-brief.md#priorities-and-visible-evidence) beside the candidates. For figures, compare the face, anatomy and pose, hair and clothing in that order. Keep unresolved or failed requirements visible even when a version is appealing. Compare the palette among passing candidates. Leave incidental background details free. If showing a text-only comparison, label its mode and keep it outside the production choices and layer sources.

For an [optional finishing pass](model-assisted-cleanup.md#optional-finishing-pass), place the intact Stage 1 selection beside its Stage 2 candidate. Label the source and the proposed improvement. Use the same display scale and crop bounds for both columns. Include the intended change and a sensitive detail that should stay fixed. Ask which whole image to keep. Record the selected revision separately from any later request to mix regions.

1. Judge each candidate independently at delivery size. Check it against its submitted guide. Keep rejected whole images out of the final choices. A usable detail from one still needs a separate check in context.
2. When the user requests a board or visual comparison would help, use [the same editor order and safeguards as at 00](visual-brief.md#editor-order-and-stop-condition). Try Obsidian Tldraw Bridge first, then tldraw Offline. If neither is usable, notify the user and stop **at the current decision**. Preserve the working files. Never substitute another board or silently proceed. Use a separate page or board. If the new images have tighter sharing limits, use a separate file in an authorized destination.
3. Place movable, labelled previews of A, B and any further candidates at the same scale. Line up a tight crop and a wider view for the disputed detail. Include the last accepted version and any working mix. Use [Reference Board](../library/reference_board/README.md) for permitted supporting material and [Visual Review](../library/visual_review/README.md) for matched registered views. Never embed the working SVG or its hidden sources in a board that may receive only the visible preview.
4. Ask a concrete question in the user's language. “B's weave is clearer, but its folds change the elbow. Keep the whole sleeve, only the cuff, or A throughout?” Let the user rearrange or annotate the options. Inspect their edits before updating the mix. Show the result in the whole picture and record the user's actual choice separately from the lead's recommendation. Wait for the requested selection when a choice is pending.
5. After standalone review, optionally bring back the relevant Visual Development Board snapshot beside the selected image or mix. Compare it with the original intent, required cues and exclusions. Identify useful departures and accidental drift. Record accepted changes in a new brief revision. A major change of direction reopens 00 and any affected 3D approval.

Use the [selection badges](visual-brief.md#selection-badges) on this board too. Label whole images and detail crops with their source versions. A check on whole A and another on B's cuff suggests A as the base with B's cuff. Confirm the scope before mixing. Keep the original Stage 1 intact and show the resulting assembly for review. Leave badges out of the artwork, model inputs and delivery files.

## Decide what to keep

Record the decision for each candidate and region. One image can supply a patch in one area and a lighting idea in another. Preserve the selected whole cleanup before editing. Check the permitted uses of each source, including use as a visual reference. Keep preview-only and text-only comparisons outside the production choices.

| Use | What enters the artwork | Check |
| --- | --- | --- |
| Whole image | The intact passing return, either as the finish or the base for later work | Record the stage, revision and reason for the choice. |
| Region | An aligned raster patch or vector part, including a traced contour | Identify retained pixels or geometry, the mask and shared edges. Test the join with the part on and off. |
| Treatment only | New marks guided by an observation about colour, light or material, with no pixels or geometry transferred from that candidate | Name the observed effect and the drawing operation. Check the result with the reference closed. |
| Unused | Nothing from this candidate or region | Keep the reason with the comparison. Leave it out of the delivery. |

### Rebuild a treatment

Suppose A has the right gesture and B has better sleeve highlights, but B bends the elbow differently. Keep A's sleeve and describe what works in B, such as a broad, dim band that breaks at the elbow. Draw the band along A's forearm, clip it to A's sleeve and interrupt it at A's folds. Compare against A alone at the same scale. Keep the change only if the fabric reads better and the gesture, silhouette and hand still hold.

On a board, label B as the reference and the new sleeve as a separate proposal. A user can accept the treatment while declining B's pixels. Record the reference and purpose in [Project State](../library/project_state/README.md#maintain-a-manifest) when used. If pixels or geometry were transferred, identify the actual inputs and any [reconstruction](code-reconstruction.md#reconstruct-a-part). Keep all applicable sharing restrictions.

## Assemble in one SVG

Keep the original returns and a copy of the first assembly. Use named, independently switchable groups in a [self-contained working SVG](../library/python-svg/drawing/README.md#combine-cleanup-images). Embed each registered raster once. Keep full-image comparison layers hidden when judging the mix. Use the smallest region that achieves the requested effect.

| Layer, back to front | Source and boundary | Check |
| --- | --- | --- |
| Setting | Editable vector shapes | Hide the subject. Check coverage and light direction. |
| Figure | A clipped to the subject silhouette | Remove A's opaque background from view. Check hair gaps, fingers and ground contact. |
| Jacket | B clipped to visible cloth inside the figure | Keep A's face, hand and overlapping locks. Preserve the silhouette and directional light. |
| Cuff | A smaller area of B or C, clipped inside the sleeve | Keep the wrist contact and seam. Check the weave at delivery size. |
| Comparison only | Full A, B, C, normally hidden | Show one at a time. Restore the selected mix before export. |

Match the camera, crop, scale and landmarks before clipping. Equal pixel dimensions alone cannot align a shifted elbow. Register the source beneath a fixed boundary, record the transform and inspect both sides of the join. Keep occluders above the patch or cut them out. A clip replaces pixels, including their shading. If only texture should transfer, isolate that effect or choose a smaller patch. If the structure still conflicts, keep A or reconstruct the affected marks at 08.

Toggle each change off and on. Compare identical bounds, surrounding forms and the whole. Inspect halos, doubled contours, shadows and texture scale. Check for changes outside the intended area and verify that undo restores the prior view. Review the resulting composite again at 11 even when all parts passed separately.

## Choose parts

The board helps discuss the candidates. A [local finish panel](../library/python-svg/drawing/README.md#interactive-finish-controls) lets the user try combinations on the actual SVG. These are separate files. Board marks and panel settings do not synchronize. Keep the selection and source revisions together. If the two disagree, resolve the affected choice with the user.

1. Start from the last accepted whole image. Preserve the intact cleanup and the first assembly. Name the parts in the user's language. Include only useful alternatives, such as the base, a registered patch or a vector redraw. A region may be as small as a highlight.
2. Test whether the parts can move independently. Check the silhouette, landmarks on both sides of each join, overlaps and contact shadows. If two versions turn the head differently, try face and hair together. A change in sleeve length may require the whole arm and hand. If neither substitution works, keep the accepted region and use the other treatment as a reference for a local redraw when permitted.
3. Put each viable alternative behind a switch. Explain what showing the base means and label any derived vector version. Check every switch at matching bounds and in context. Make the current mix easy to recover after viewing a whole source. A user's explicit list of exceptions to a named default can settle all parts at once.
4. If a switch brings in an unwanted strip of the previous setting, inspect the mask at native size. Shared contour geometry can protect a background. Test a small feather only where the edges agree. Fix significant registration errors before offering finer controls.

## Tune the effect

When several corrections overlap, [compare each edit with its prerequisites in place](corrections.md#compare-correction-layers) before offering sliders. Save the starting view, useful individual edits and combined proposals under distinct names. Identify the opening mix as a trial unless the user has accepted it.

Offer direct adjustment when the structure works and the remaining choice concerns the amount, position or extent of an effect. Start with a small number of independent controls. For [materials and lighting](materials-and-lighting.md), establish how the surface turns and where a highlight should break before tuning its strength. Keep accepted settings, the silhouette, other materials and contact shadows fixed. A change in structure belongs back at the relevant drawing or assembly step.

- Name the effect, affected part, unit, baseline, range and step. Explain the reference for percentages. Omit settled controls when opening a more local question. For procedural marks keep the seed and the reference geometry fixed.
- Recompute from the saved master on every change. Include a full view, a useful detail, the last accepted appearance and a reversible proposal. Allow a return to the user's mix after comparison. A source preview or crop must never replace the selected full frame on export.
- Try the low and high ends, intermediate values, interacting limits and a return to the start. Check the result at delivery size. If a range produces seams or implausible changes, narrow it or rework the affected marks.

### When a slider reaches its limit

An endpoint can mean “enough”, “as far as I could go” or simply “untouched”. Preserve the current result. If the user wants more room, [widen the range](../library/python-svg/drawing/STUDIO.md#slider-ranges) without moving the value or changing the step. Keep fine control near the current choice. Test the old endpoint, one value beyond it and a return to the saved choice. Check whether the extra movement still changes the picture.

At zero opacity the added paint is gone. To reduce a feature already present in the source, offer a separate, reversible correction to that feature within the agreed mask. At full opacity inspect the underlying shape and colour before adding more paint. Explain any physical or technical limit. Rebuild a sampled control on a new revision when its mapping needs to change.

### Reuse the adjustment page

Generate [Finish Studio](../library/python-svg/drawing/STUDIO.md) from the current master. Keep the initial view available as A. Give the user a full view and a useful detail at the same scale for both versions.

- For alternatives, save named versions of B and compare with a hold or split view. Keep one change per trial when diagnosing its effect.
- For tone and texture, choose the whole frame or an existing region. Check the effect with its switch off and on. Test overlapping selections together.
- For placement, paint or erase the mask, move an ellipse or gradient, or pin a change for discussion. To reduce an existing highlight, mask its paint group. Check that the base material survives. A pin records a request and makes no edit.

Preserve the page and session JSON together. A saved mask can be reused on that revision. Restore the proposed version to B and check it without the tint or pins before asking for a decision.

## Apply the selection

Give the user the local page and a short explanation of what to adjust. Provide a copyable selection with the revision, region choices and exact numbers for their next message. A clear chat instruction is sufficient. A copied state, stored browser draft or downloaded file alone does not establish approval.

Replay the confirmed choices using the same source, control definitions and mapping as the preview. For a partial instruction, start from the last agreed state and change only the named settings. For a different revision, recover the matching files or resolve changed choices before applying them. Never silently clamp an unsupported value, substitute a preset or transfer an old adjustment to a new mask.

Preserve the selected SVG and a fresh full-frame render. Compare it with the intended preview and the prior version, check for changes outside the target and repeat 11. Record what the user chose, which choices remain open and whether they want to stop. Keep a request for a trial distinct from a decision to finish.

## Learn from a user's adjustments

Keep personal settings and interpretations in the private project. Record the exact revision, starting state, final state, viewing size, region and the user's own words. Identify controls that stayed at their defaults, were bypassed or hit a boundary. A saved state alone cannot reveal the order of edits or which controls the viewer tried.

1. **Observe.** Compare the two renders. For example, a viewer kept a bright centre and reduced the number of outlying points. Check what changed with both layers on.
2. **Propose a narrow explanation.** The viewer might prefer attention concentrated near that centre. An alternative is that the outliers obscured a particular edge. Keep both explanations separate from any reason the viewer supplied.
3. **Test the distinction.** Within the agreed scope, hold the centre fixed. Compare moving the points inward with removing only the points over the edge. Preserve the last choice, allow a tie or rejection and check the whole at the intended size.
4. **Limit the conclusion.** Record which result the viewer chose and what remains open in the [study](../templates/study.md#adjustment-review-optional). Test on another subject before treating it as a broader preference. Follow the [evidence rules](../CAPABILITIES.md#maintaining-the-register).

## Record and deliver

Record the selected image, its source revision and the user's choice in the [finish record](../templates/study.md). For a mix, include regions, SVG layer and boundary IDs, order, registration and visibility. In Project State, include all embedded inputs in the working SVG's dependencies. Keep the board revision and chosen result identifiable across sessions.

A clipped or hidden source remains extractable in full. Keep the working master, interactive HTML, copied settings and downloaded SVG within the strictest input permissions. Prepare a separate cleared deliverable. Remove unused assets and inspect embedded content, metadata and linked files. If only the visible pixels may be shared, export a permitted flattened preview. For editable mixed media disclose which areas remain raster. For [vector-only delivery](code-reconstruction.md#generated-outputs), rebuild every adopted raster region and remove all bitmap data, including hidden alternatives.
