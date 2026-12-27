# Ensemble Rough Sketching (ERS)

[Standard workflow](../WORKFLOW.md) · 03–05 · Prepare and select a guide

**Ensemble Rough Sketching is a production method within [Drawing as Code](../DRAWING_AS_CODE.md#production-framework).** Draw the same composition independently several times, then blend the roughs with equal weight. The resulting guide shows where proposals overlap and where several contours remain plausible. The artist or agent still chooses what to keep.

Use ERS when one early drawing might settle a shape prematurely. Use a single rough when a specific silhouette is already approved. If the proposals explore different poses or compositions, compare them side by side and choose a direction before blending.

Use the blend directly or apply [Specialist Model Delegation (SMD)](specialist-model-delegation.md) to a particular open choice. Independent sketch passes and specialist cleanup are separate decisions. Agreement among passes does not qualify them to evaluate the result.

## Choose what to leave open

Use [shape uncertainty](../DRAWING_AS_CODE.md#shape-uncertainty) to decide what the next drawing or cleanup pass should receive.

| Intended choice | Guide |
| --- | --- |
| Preserve a settled design | Keep the single rough and its landmarks. |
| Soften an existing edge | Blur a copy. This adds no independent proposal for where the edge belongs. |
| Show several plausible placements | Use the unblurred equal mean and inspect the individual proposals. |
| Explore softer edges on those proposals | Blur the saved mean separately. Check which alternatives merge or disappear. |
| Reconsider one detail | Keep the surrounding form fixed and compare local variants in context. Disclose any shared geometry. |

Resolve incompatible poses or contacts before blending. A local variant of a shared drawing supplies evidence about the varied part only.

## Design the independent passes

For original work [starting from scratch](production-planning.md#starting-from-scratch), create three independent subagent roughs and save their unblurred equal-weight mean before selecting a guide. Review all four at the same scale. Use the mean as the actual Stage 1 MAC input, including for ImageGen. For separate groups, [prepare layer guides](model-assisted-cleanup.md#prepare-layer-guides) and preserve the full mean. If a required cue is unclear, keep the saved mean and test a local repair on a copy first. Follow the [guide exceptions](../WORKFLOW.md#route-choices-and-exceptions) if the repair fails or the brief restricts the guide. For a focused study, follow its comparison protocol.

| Share before drawing | Leave open to each pass |
| --- | --- |
| Canvas, crop, pose, camera, approximate bounds and a few landmarks | Local proportions, curves and how the forms turn between anchors |
| Intended expression, action, required objects and [style](../styles/README.md) | Exact eyelid shape, hair grouping, folds and line breaks |
| Background, approximate stroke weight and palette if using flats | Minor colour boundaries and the placement of exploratory strokes |
| [Moderate detail for figure colour roughs](figure-drawing.md#default-detail-for-colour-roughs) and any required small features, shared across all three passes | How to describe each form with contours and colour |
| [Lit roughs](materials-and-lighting.md#shadows-in-the-rough) · Key direction and softness, main shaded planes, which forms cast onto which surfaces and where contact begins and ends | Draw the form, cast and contact shadows to fit each pass. Choose the exact edges and transitions. |

Use the same permitted references for every pass. A shared [3D guide](3d-reference.md) can constrain the viewpoint. Label the guided features when interpreting agreement. Sharing final contours would remove the choice under study.

Freeze the [common rough brief](../templates/rough-brief.md) before the first pass. For figures, [separate fixed design cues from pose-dependent changes](figure-drawing.md#carry-a-design-into-the-roughs). Share attachment points and required overlaps while leaving the exact contours to each artist.

For independent agent drawings, use separate sessions without inherited conversation, peer files or critiques. Assign distinct output paths. Each artist may inspect their own drawing. Collect the results before showing anyone the other versions. Record shared models, guides or other dependencies. If earlier drawings were visible, label the results as informed variations. Jittering or blurring one drawing does not produce independent proposals.

## Blend without losing the originals

1. Check canvas dimensions, framing and the intended action. If the whole subject shifted, document any registration transform and keep the unaligned inputs. Avoid warping away the local variation you want to study.
2. Render the roughs at the same resolution in a common colour space. Flatten each separately over the same opaque background. For a simple colour rough, average corresponding sRGB channel values, including the fills. For three inputs each channel becomes `(a + b + c) / 3`. Stacking identical opacity settings with ordinary source-over blending gives later layers more weight.
3. Save the unblurred mean. Keep optional blur as a separate variant and record its radius or sigma in pixels at the working resolution. A blur spreads each mark. The mean can retain distinct candidate contours.

Average pixels when you want traces of competing contours. Averaging landmark coordinates first would place a single mark between the proposals. Different drawings can produce the same pixel mean, so the blend cannot uniquely recover the originals. Keep the source geometry for [landmark comparisons](perceptual-sensitivity-map.md#compare-landmarks).

For three matching sRGB inputs with white paper, ImageMagick can produce the guide directly.

```sh
magick r1.png r2.png r3.png -colorspace sRGB -background white -alpha remove -alpha off -evaluate-sequence mean -depth 8 ensemble.png
```

A quick check is to reverse the input order and compare the pixels. With black lines on white, a pixel covered by one of three opaque lines is light grey. Three matching black marks stay black. Different colours, stroke widths and antialiasing also change the result. Darkness is an unreliable measure of anatomical correctness.

## Decide what to pass on

Inspect the whole at delivery size, then use the [sensitivity map](perceptual-sensitivity-map.md) to check consequential details against each proposal.

| What you see | Decision |
| --- | --- |
| Several close sweeps along one sleeve | Keep the alternatives. Choose a sweep directly or let [MAC](model-assisted-cleanup.md) resolve it. |
| Two incompatible grips or a doubled gaze | Recheck the structure with permitted support. Select or redraw that relationship and save the correction separately. |
| A faint accessory or extra seam | Verify the count and attachment against the brief. A minority mark can survive cleanup. |
| A strong contour shared by every rough | Check it against the pose and reference. Shared construction errors can also reinforce one another. |

For direct drawing, use the mean as a guide and inspect the chosen strokes. For MAC, specify which relationships must survive and where local corrections are welcome. Compare the Stage 1 return with the blend **and** the individual roughs. Judge an [optional finishing pass](model-assisted-cleanup.md#optional-finishing-pass) against the intact Stage 1 selection. If [CR](code-reconstruction.md) follows, identify the selected reference and compare the redraw with that version.

## Test whether ERS helped

For a controlled comparison, choose a single rough by assignment before seeing the drawings. Save the shared brief, individual inputs, mean and [study record](../templates/study.md). Keep private material within the same publication boundary.

| Input | No added blur | Same Gaussian blur |
| --- | --- | --- |
| Preselected single | A | B |
| Equal mean | C | D |

Compare A with C and B with D for the effect of combining proposals. Compare A with B and C with D for blur. Keep canvas, cleanup instructions, model and available settings fixed. Record uncontrolled variation. A cue repeated in the prompt may survive even when faint in the image.

Comparing B with C is useful for **exploration**. It contrasts a softened drawing with overlapping proposals. Both the number of roughs and the blur change, so a difference in the returns cannot isolate either effect. Label comparisons chosen after seeing the results.

One run can show a resemblance to a proposal. It cannot establish which cue caused the model to draw a feature. For **validation**, define a prediction and a visible success criterion before repeating the controlled comparison across subjects. To test dependence on one rough, omit one proposal at a time and compare against each individual input. Evaluate quality separately and record human feedback when available. Accuracy and consistency remain open questions.
