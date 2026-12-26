# Finish Board

[Workflow](../WORKFLOW.md#standard-route) · 07–11 · Choose a finish with the user

The [Mood Board](visual-brief.md) records what the user wanted. The **Finish Board** shows what the actual candidates deliver. Keep the original board and Visual Brief intact. The **working SVG** holds the reversible assembly. A board card points to a saved version of that SVG or to a source image.

## When to use it

After the first cleanup or during final review, listen for a specific choice. “I like A's face, but the fabric feels flat” can call for a comparison of the jacket alone. “Can we keep this cuff?” may need only a smaller clip. Use existing returns first. Offer [another base model](model-assisted-cleanup.md#another-base-model) when a different treatment would answer the question. The user may also request it directly.

A single satisfactory image can go straight to review and delivery. A model comparison, a layered SVG and a Finish Board are independent options. A comparison can end with A unchanged. Once the user has selected a passing result, reopen only what they ask to reconsider.

## Compare with the user

After independent review, label consequential [brief checks](visual-brief.md#priorities-and-visible-evidence) beside the candidates. For figures, compare the face, anatomy and pose, hair and clothing in that order. Keep unresolved or failed requirements visible even when a version is appealing. Compare the palette among passing candidates. Leave incidental background details free. If showing a text-only comparison, label its mode and keep it outside the production choices and layer sources.

For an [optional finishing pass](model-assisted-cleanup.md#optional-finishing-pass), place the intact Stage 1 selection beside its Stage 2 candidate. Label the source and the proposed improvement. Use the same display scale and crop bounds for both columns. Include the intended change and a sensitive detail that should stay fixed. Ask which whole image to keep. Record the selected revision separately from any later request to mix regions.

1. Judge each candidate independently at delivery size. Check it against its submitted guide. Keep rejected whole images out of the final choices. A usable detail from one still needs a separate check in context.
2. When the user requests a board or visual comparison would help, use [the same editor order and safeguards as at 00](visual-brief.md#editor-order-and-stop-condition). Try Obsidian Tldraw Bridge first, then tldraw Offline. If neither is usable, notify the user and stop **at the current decision**. Preserve the working files. Never substitute another board or silently proceed. Use a separate page or board. If the new images have tighter sharing limits, use a separate file in an authorized destination.
3. Place movable, labelled previews of A, B and any further candidates at the same scale. Line up a tight crop and a wider view for the disputed detail. Include the last accepted version and any working mix. Use [Reference Board](../library/reference_board/README.md) for permitted supporting material and [Visual Review](../library/visual_review/README.md) for matched registered views. Never embed the working SVG or its hidden sources in a board that may receive only the visible preview.
4. Ask a concrete question in the user's language. “B's weave is clearer, but its folds change the elbow. Keep the whole sleeve, only the cuff, or A throughout?” Let the user rearrange or annotate the options. Inspect their edits before updating the mix. Show the result in the whole picture and record the user's actual choice separately from the lead's recommendation. Wait for the requested selection when a choice is pending.
5. After standalone review, optionally bring back the agreed Mood Board snapshot beside the selected image or mix. Compare it with the original intent, required cues and exclusions. Identify useful departures and accidental drift. Record accepted changes in a new brief revision. A major change of direction reopens 00 and any affected 3D approval.

Use the [selection badges](visual-brief.md#selection-badges) on this board too. Label whole images and detail crops with their source versions. A check on whole A and another on B's cuff suggests A as the base with B's cuff. Confirm the scope before mixing. Keep the original Stage 1 intact and show the resulting assembly for review. Leave badges out of the artwork, model inputs and delivery files.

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

## Record and deliver

Record the selected image, its source revision and the user's choice in the [finish record](../templates/study.md). For a mix, include regions, SVG layer and boundary IDs, order, registration and visibility. In Project State, include all embedded inputs in the working SVG's dependencies. Keep the board revision and chosen result identifiable across sessions.

A clipped or hidden source remains extractable in full. Keep the working master within the strictest input permissions. Prepare a separate cleared deliverable. Remove unused assets and inspect embedded content, metadata and linked files. If only the visible pixels may be shared, export a permitted flattened preview. For editable mixed media disclose which areas remain raster. For [vector-only delivery](code-reconstruction.md#generated-outputs), rebuild every adopted raster region and remove all bitmap data, including hidden alternatives.
