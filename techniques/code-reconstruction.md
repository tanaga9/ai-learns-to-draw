# Code Reconstruction (CR)

[Standard workflow](../WORKFLOW.md) · 08 · Rebuild adopted forms before assembly

**Code Reconstruction is a production method within [Drawing as Code](../DRAWING_AS_CODE.md).** Use a permitted image as a visible reference and redraw the chosen forms as editable drawing operations. Define success by what the viewer still sees and what the next artist can change.

The reference may be a drawing, a render or a [Model-Assisted Cleanup (MAC)](model-assisted-cleanup.md) result. Keep the source's restrictions and provenance even when the finished file contains no source pixels.

## ImageGen outputs

Redraw every part of an ImageGen raster that you carry into further production or finished artwork. Use the image as a visual reference and construct editable marks in code, including backgrounds, shadows and effects. Work region by region if helpful. Discarded alternatives need no redraw.

The only exception is a standalone experiment that ends with the raster result. Label it as such and record its limits. If the result later becomes a production input, reconstruct the adopted parts before continuing.

Keep the original separately for comparison. Embedding, linking, masking, filtering or encoding a PNG in code leaves its forms uneditable. Remove the generated raster from the deliverable, render without the source available and check the entire composition against the reference. Test a local edit to the rebuilt marks. A PNG exported from the reconstructed artwork is a valid deliverable.

When [ERS](ensemble-rough-sketching.md) precedes cleanup, record which proposal or cleanup result defines the intended form. Compare the reconstruction with that reference. Check earlier alternatives separately if you need to understand where the design changed.

After [specialist assistance](specialist-model-delegation.md), check the chosen reference against the brief before reconstructing it. Record any corrected faults. A faithful redraw demonstrates reconstruction under those conditions and can reproduce a flaw in the source.

## Choose the scope by the next edit

| Intended change | What to keep editable | How to check it |
| --- | --- | --- |
| Move a subject against the background | Placement, mask and stacking order | Use a provisional composite to test placement. Check the exposed background. |
| Change where a character looks | Eye openings, irises, pupils and reflections | Move the irises and pupils together. Inspect both eyes and check clipping at the lids. |
| Revise a face without disturbing the costume | Facial landmarks, expression, overlapping locks and contact edges | Compare the isolated face and the assembled portrait. Inspect the hairline, ear and jaw. |
| Deliver a fully vector illustration | Every visible layer, including effects and masks | Render without the reference and inspect all linked and embedded assets. |

**Selective Code Reconstruction** rebuilds only the regions where those controls matter. For ImageGen, selective passes must together cover every adopted part. Other permitted raster sources may remain when the brief allows. State the scope precisely. A vector eye in a raster portrait supports a vector claim for the eye alone.

## Reconstruct a part

1. **Register the reference.** Record the source version, dimensions, crop origin and scale. Compare like stages of lighting and colour grading. For a grid enlarged by a factor of four, divide local coordinates by four before adding the crop origin. Keep the same frame for each revision.
2. **Mark relationships.** Use the [sensitivity map](perceptual-sensitivity-map.md) to choose what must survive. For a face, place both pupils, lid corners, nose, mouth corners and chin together. Check the gaze, head turn and expression. Identify any suspected fault in the reference and plan corrections separately from deliberate simplifications.
3. **Build the large forms.** Draw the silhouette and local colours first. Clip shadows and internal details to the shapes that own them. Use gradients where a gradual change matters. Separate neighbouring forms that may move independently. Colour sampling and automatic tracing can supply guides. Inspect the resulting paths and group them by the edit they serve.
4. **Draw the marks.** Preserve pen lifts, taper and intentional gaps. Use [selective line weight](linework.md) for fine marks. A broad lash mass can have its own silhouette with tapered strokes at its edge. Skip curve fitting where a simple curve already holds the landmarks.
5. **Return to context.** Reuse only the marks that belong to the part. An eye study may include skin and stray hair for comparison. Leave those with the face when transferring the eye. Check transforms, unique IDs and clip references after import. Construct the far eye against its own visible width, tilt and iris coverage. Mirroring the near eye can flatten the turn.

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
- **Control.** Make one intended edit, render it, check for unintended changes elsewhere and restore the chosen version. A file full of paths can still be hard to edit. Report controls you did not test.
- **Format.** For vector-only delivery, inspect nested assets, patterns, masks and linked files for bitmap dependencies. An SVG can contain an embedded PNG. Keep the editable artwork, preview and any required assets together.
- **Evidence.** Record manual measurement, tracing, sampled colours, reused components, generated references and retained raster regions. Keep private sources and derivatives private. Reference-based reconstruction, independent construction and human acceptance are separate claims. Follow the [review standard](production-planning.md#review-the-result).
