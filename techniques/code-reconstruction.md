# Code Reconstruction (CR)

[Standard workflow](../WORKFLOW.md) · 08 · Rebuild adopted forms before assembly

**Code Reconstruction is a production method within [Drawing as Code](../DRAWING_AS_CODE.md).** Use a permitted image as a visible reference and redraw the chosen forms as editable drawing operations. Define success by what the viewer still sees and what the next artist can change.

The reference may be a drawing, a render or a [Model-Assisted Cleanup (MAC)](model-assisted-cleanup.md) result. Keep the source's restrictions and provenance even when the finished file contains no source pixels.

## Redraw from 00a

For [Early txt2img](../WORKFLOW.md#00a-early-txt2img), check `early-redraw` before starting or resuming 08. Match the selected ID, revision and hash to the saved original. Work on a copy. Record the correction, the features to preserve and the original as a pinned input of the new artifact. Keep the source out of the independent rough and cleanup routes.

Compare source and redraw at matching bounds, including the corrected area in context. Verify editability where requested. For vector-only delivery inspect the complete render without raster support. Record retained pixels, redraw operations and remaining issues. Show the revised whole for its own decision at 11–12. If the user returns to the untouched original, obtain explicit delivery approval for that use.

## Generated outputs

A reviewed ImageGen or Forge Neo raster can be delivered as finished artwork when it meets the brief and format requirements. Keep the original as a quality reference. Choose CR when a region needs editable marks or a redraw serves a specific visual purpose.

For a fully vector deliverable, reconstruct every adopted raster region, including backgrounds, shadows and effects. Render without the source available and check the entire composition. A mixed-media deliverable can keep permitted raster regions. Embedding, linking, masking or filtering a PNG preserves its raster content and leaves individual marks inside that image uneditable. Record the source and scope, and test a local edit to the rebuilt marks.

When comparing a cleanup with a redraw, judge each whole image first and compare sensitive details at matching scale. Record which version best meets the brief and any user preference. Preserve the cleaner raster as the deliverable if it is selected and editability is optional.

When [ERS](ensemble-rough-sketching.md) precedes cleanup, record which proposal or cleanup result defines the intended form. Compare the reconstruction with that reference. Check earlier alternatives separately if you need to understand where the design changed.

After [specialist assistance](specialist-model-delegation.md), check the chosen reference against the brief before reconstructing it. Record any corrected faults. A faithful redraw demonstrates reconstruction under those conditions and can reproduce a flaw in the source.

## Keep improvements by part

1. Freeze the approved source. For each independent control name the intended gain, the nearby relationship to protect and the source value that restores it. Keep coupled marks such as a hand and its contact edge together. Choose direct drawing for shape changes, lighting controls for tone or a permitted local model edit with separate authorization. Keep 00a sources out of MAC.
2. Inspect both whole images independently at delivery size. Compare matched crops, context and any changes outside the intended region. Use the same [review criteria](../library/visual_review/quality.md) on both versions. Test the requested control and its undo.
3. Try a change only if it improves the intended effect and passes the protection check. Restore the original value for a weaker, neutral or damaging edit. Show both versions for uncertainty. Keep required repairs open if restoring the source also restores a defect.
4. Use [FinishPanel or Finish Studio](../library/visual_review/quality.md#test-a-partial-redraw) for a reversible mix. Start with the source settings, retain gains by part, save a new revision and repeat the whole review at 11. Check seams, lighting continuity, overlaps and all Musts. A successful patch can weaken the assembled picture. Preserve both alternatives and await the user's decision.

## Choose the scope by the next edit

| Intended change | What to keep editable | How to check it |
| --- | --- | --- |
| Move a subject against the background | Placement, mask and stacking order | Use a provisional composite to test placement. Check the exposed background. |
| Change where a character looks | Eye openings, irises, pupils and reflections | Move the irises and pupils together. Inspect both eyes and check clipping at the lids. |
| Revise a face without disturbing the costume | Facial landmarks, expression, overlapping locks and contact edges | Compare the isolated face and the assembled portrait. Inspect the hairline, ear and jaw. |
| Deliver a fully vector illustration | Every visible layer, including effects and masks | Render without the reference and inspect all linked and embedded assets. |

**Selective Code Reconstruction** rebuilds the regions where those controls matter. The rest can stay raster when the brief allows it. State the scope precisely. A vector eye in a raster portrait supports a vector claim for the eye alone.

## Reconstruct a part

1. **Register the reference.** Record the source version, dimensions, crop origin and scale. Compare like stages of lighting and colour grading. For a grid enlarged by a factor of four, divide local coordinates by four before adding the crop origin. Keep the same frame for each revision.
2. **Mark relationships.** Use the [sensitivity map](perceptual-sensitivity-map.md) to choose what must survive. For a face, place both pupils, lid corners, nose, mouth corners and chin together. Check the gaze, head turn and expression. Identify any suspected fault in the reference and plan corrections separately from deliberate simplifications.
3. **Build the large forms.** Draw the silhouette and local colours first. Clip shadows and internal details to the shapes that own them. Use gradients where a gradual change matters. Separate neighbouring forms that may move independently. Colour sampling and automatic tracing can supply guides. Inspect the resulting paths and group them by the edit they serve.
4. **Draw the marks.** Preserve pen lifts, taper and intentional gaps. Use [selective line weight](linework.md) for fine marks. A broad lash mass can have its own silhouette with tapered strokes at its edge. Skip curve fitting where a simple curve already holds the landmarks.
5. **Return to context.** Reuse only the marks that belong to the part. An eye study may include skin and stray hair for comparison. Leave those with the face when transferring the eye. Check transforms, unique IDs and clip references after import. Construct the far eye against its own visible width, tilt and iris coverage. Mirroring the near eye can flatten the turn.

## Locate a change

A redraw can preserve the landmarks and still change the expression. Start with a standalone judgment at delivery size. For each important difference, identify the earliest pair that shows it. Note deliberate corrections separately from losses.

| Compare | What to look for | What to try |
| --- | --- | --- |
| Guide and cleanup | The framing holds, but the gaze, apparent age or silhouette changes. | Check the fixed cues and permitted changes before selecting a reference. |
| Cleanup and redraw | The corners of a mouth align, but the smile looks stronger. | Hold the curve still. Test a shorter visible stroke or lower contrast, one change at a time. |
| Redraw and assembly | A shadow ends abruptly at a layer boundary. | Inspect the owning shape, clip and overlap at the join. |
| Native render and delivery preview | A faint edge disappears or develops a halo after resizing. | Match the renderer and resampling method before revising the marks. |

### Preserve edge softness

For a sensitive crop, mark which boundaries are [hard, soft, lost or broken](edges-and-focus.md#choose-a-boundary). Check geometry first. A dark continuous outline can add a boundary that the source only suggests through colour. Test adjacent fills, a short low-contrast stroke or a narrow gradient clipped inside the form. Keep nearby sharp accents intact. Compare at matched scale, then return to the whole picture to check where attention falls. A softer edge is useful only if it preserves the intended form.

## Compare before blending

Open the complete render at delivery size before inspecting details. Show the reference and redraw side by side at the same bounds and scale. Label which is which and identify any original pixels retained in the comparison.

| View | Question | If it fails |
| --- | --- | --- |
| Enlarged crop | Where do the paths depart from the source? | Check endpoints, lid overlap and intentional breaks. An enlarged raster has limited edge detail. |
| Native reference size | Does the new edge weight change the expression? | Compare the same geometry under matched resizing. Adjust the mark if the difference persists. |
| Wider view | Do the gaze and smile still work together? | Review both eyes, brows and mouth corners before adding texture. |
| Composite at delivery size | Can you see a join or a double contour? | Check registration, overlap and mask edges. Keep a plain assembly for comparison. |

If only edge softness differs, try a local adjustment on the composite and compare again. Keep the editable geometry intact. Record the renderer, export scale and any softening that affects the comparison. A blur radius depends on output size. A softer join cannot correct a misplaced pupil.

## Verify the handoff

- **Appearance.** Render the reconstructed region with the reference hidden or removed. Save the [matched views](../templates/study.md) and describe losses in shape, colour or texture. Identify what remains uncertain.
- **Control.** Make one intended edit, render it, check for unintended changes elsewhere and restore the chosen version. For SVG, check unique IDs and resolved clip and paint references. Compare the [changed area](../library/python-svg/drawing/README.md#compare-local-changes) against the intended region and verify that undo restores the original render. A small difference region alone cannot establish that the edit looks right. Report controls you did not test.
- **Format.** For vector-only delivery, inspect nested assets, patterns, masks and linked files for bitmap dependencies. An SVG can contain an embedded PNG. Keep the editable artwork, preview and any required assets together.
- **Evidence.** Record manual measurement, tracing, sampled colours, reused components, generated references and retained raster regions. Keep private sources and derivatives private. Reference-based reconstruction, independent construction and human acceptance are separate claims. Follow the [review standard](production-planning.md#review-the-result).
