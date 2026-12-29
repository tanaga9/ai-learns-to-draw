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

For [original work](production-planning.md#starting-from-scratch), follow the [required passes and guide rules](../WORKFLOW.md#route-choices-and-exceptions). For a focused study, follow its comparison protocol. Set the shared constraints before assigning artists.

| Share before drawing | Leave open to each pass |
| --- | --- |
| Canvas, crop, pose, camera, approximate bounds and a few landmarks | Local proportions, curves and how the forms turn between anchors |
| Intended expression, action, required objects and [style](../styles/README.md) | Exact eyelid shape, hair grouping, folds and line breaks |
| Background, approximate stroke weight and palette if using flats | Minor colour boundaries and the placement of exploratory strokes |
| [Moderate detail for figure colour roughs](figure-drawing.md#default-detail-for-colour-roughs) and any required small features, shared across all three passes | How to describe each form with contours and colour |
| [Lit roughs](materials-and-lighting.md#shadows-in-the-rough) · Key direction and softness, main shaded planes, which forms cast onto which surfaces and where contact begins and ends | Draw the form, cast and contact shadows to fit each pass. Choose the exact edges and transitions. |

Use the same permitted references for every pass. A shared [3D guide](3d-reference.md) can constrain the viewpoint. Label the guided features when interpreting agreement. Sharing final contours would remove the choice under study.

For a [selected Refined Anime composition](../styles/refined-anime/README.md#share-the-selected-image), each artist opens the same image used for layout alongside the approved render or agreed 2D layout. Record this shared influence and check for errors inherited from the image. Each artist constructs the forms independently. Keep reference pixels out of all three passes and the mean.

Freeze the [common rough brief](../templates/rough-brief.md) before the first pass. For figures, [separate fixed design cues from pose-dependent changes](figure-drawing.md#carry-a-design-into-the-roughs). Share attachment points and required overlaps while leaving the exact contours to each artist.

For independent agent drawings, assign one drawing subagent per pass. Use separate sessions without inherited conversation, peer files or critiques. Assign distinct output paths. For solo studies or restricted delegation, follow the [agreed limits](../workflows/study.md).

Each artist may inspect their own drawing. Keep comparisons with the lead and user while independent revisions remain possible. Record shared models, guides or other dependencies. If an artist saw another production pass, label their subsequent work as an informed variation. Jittering or blurring one drawing does not produce independent proposals.

## Check structure before colour

1. **Prepare the handoff.** Check the rough gate. Share the agreed 2D layout and, where applicable, [guides from the approved camera](../library/visual_review/structure.md) within scope. Mark which forms pass in front, which parts are hidden and which landmarks are estimates. Give each artist a separate destination for each return.
2. **Stop at construction.** Each artist saves a full-frame structural drawing with simple masses, axes, overlaps, supports and contact shapes. Include adjacent objects and the far side of the pose. Leave out decorative detail, finished clothing, hair rendering and lighting. Block in an essential garment or prop when it carries weight or determines the silhouette.
3. **Review independently.** The lead first reads the whole at delivery size. Compare each drawing with the layout at matching scale. Inspect a critical crop and its context. Follow each limb to its attachment, check what hides and reveals it, and check the contact against both surfaces. Inspect again with guides hidden. Record the versions, observation and keep, revise or uncertain decision for each pass. No distance threshold establishes a convincing support.
4. **Resolve before colour.** Return a broken or uncertain essential relationship privately to its artist. Preserve prior versions and review the new drawing. Record the `structure` goal against the current drawings and guides in Project State. Once all required passes hold, verify each current review and continue in the same sessions. This also applies to a requested single rough within its agreed scope.
5. **Check again.** Each artist builds on their own structure. Fit the design to the forms, then add colour and light. Compare with the checked drawing and the layout in colour and grayscale. If the structure holds but the treatment hides a contact, repair the treatment. If the pose moved, reopen construction. Send only completed production roughs to 04. Keep construction images, guides, marks and review pages out of the mean and cleanup inputs.

## Revise the independent passes

1. At 03, identify the requested starting version for each affected pass. Otherwise use that artist's latest independent source. State the effect to change, what must survive and how to check it. Resolve any change to approved direction or layout first and [check the rough gate](../library/project_state/README.md#check-user-approval) again.
2. Resume each affected artist's isolated session. Give all affected artists the same shared change and permitted anchors. Send pass-specific issues privately. Supply only that artist's own source and a new destination. Keep the other passes, the mean, comparison board and lead's edits out of the session. If the original session is unavailable or has seen another solution, use a fresh isolated subagent for that pass and record the handoff.
3. Each artist saves a separate revision and checks the whole and matching details against their own starting version. The lead collects the returns and checks the change and preserved areas. Send remaining drawing issues back to the responsible artist.
4. Repeat 04–05. Use one current version per pass, retaining unaffected passes unchanged. Save a new unblurred equal-weight mean, record its three inputs and [open a new mixer round](#choose-a-mix). Review all four at matching scale. Preserve prior sets. A repair on a copy of the mean addresses a problem introduced by blending and leaves the artists' sources intact.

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

## Choose a mix

**04 · Open the page.** As soon as A, B and C of the same composition are ready, the lead [prepares a new round](../library/rough_mixer/README.md#prepare-a-round) and opens it in the local browser. Include only the three current passes, in order. Keep the equal mean as the unchanged baseline. Show the user how to compare it with changes to weights, exposure and lighting. The lead may supply separate silhouette masks for shadow and reflected light. Keep these trials out of the artists' sessions.

**04 · Settle the choice.** The user may keep the mean, choose settings or delegate the choice. Honour an existing instruction. Otherwise leave cleanup pending while they adjust. A download or copied value alone records a trial. A change to the agreed direction or setup follows [Who decides](../WORKFLOW.md#who-decides). Repeat 04 after a rough changes. Keep earlier pages and choices with their rounds.

**05 · Verify the handoff.** For the untouched mean, use the saved mean PNG. For a mix, [render the selected settings](../library/rough_mixer/README.md#render-a-selection) against the matching page and current sources. Compare the full image and critical crops with the preview, mean and independent drawings. Recheck contacts, contour separation and the readability of details in shadow. Save the selected PNG, page revision, settings, source versions and actual choice. Keep permission to send the image separate. Pass only the reviewed guide or its documented derivatives to Stage 1.

## Decide what to pass on

Before 06 or on resume, [verify the saved full-frame guide](../library/rough_mixer/README.md#verify-before-cleanup) against the three current roughs and the selected settings or equal mean. Keep the settings PNG with the local mixer page. Send only the clean image or its documented derivative within the authorized scope.

Compare the chosen guide, originals and mean side by side at delivery size. Use the [sensitivity map](perceptual-sensitivity-map.md) to check consequential details against each proposal. Preserve the mean and test repairs on a copy. For separate passes, [prepare layer guides](model-assisted-cleanup.md#prepare-layer-guides).

| What you see | Decision |
| --- | --- |
| Several close sweeps along one sleeve | Keep the alternatives. Choose a sweep directly or let [MAC](model-assisted-cleanup.md) resolve it. |
| Two incompatible grips or a doubled gaze | Recheck the structure with permitted support. Select or redraw that relationship and save the correction separately. |
| A faint accessory or extra seam | Verify the count and attachment against the brief. A minority mark can survive cleanup. |
| A strong contour shared by every rough | Check it against the pose and reference. Shared construction errors can also reinforce one another. |

For direct drawing, use the mean as a guide and inspect the chosen strokes. For MAC, specify which relationships must survive and where local corrections are welcome. Compare the Stage 1 return with the submitted guide, the mean and each rough. Judge an [optional finishing pass](model-assisted-cleanup.md#optional-finishing-pass) against the intact Stage 1 selection. If [CR](code-reconstruction.md) follows, identify the selected reference and compare the redraw with that version.

## Test whether ERS helped

For a controlled comparison, choose a single rough by assignment before seeing the drawings. Save the shared brief, individual inputs, mean and [study record](../templates/study.md). Keep private material within the same publication boundary.

| Input | No added blur | Same Gaussian blur |
| --- | --- | --- |
| Preselected single | A | B |
| Equal mean | C | D |

Compare A with C and B with D for the effect of combining proposals. Compare A with B and C with D for blur. Keep canvas, cleanup instructions, model and available settings fixed. Record uncontrolled variation. A cue repeated in the prompt may survive even when faint in the image.

Comparing B with C is useful for **exploration**. It contrasts a softened drawing with overlapping proposals. Both the number of roughs and the blur change, so a difference in the returns cannot isolate either effect. Label comparisons chosen after seeing the results.

One run can show a resemblance to a proposal. It cannot establish which cue caused the model to draw a feature. For **validation**, define a prediction and a visible success criterion before repeating the controlled comparison across subjects. To test dependence on one rough, omit one proposal at a time and compare against each individual input. Evaluate quality separately and record human feedback when available. Accuracy and consistency remain open questions.
