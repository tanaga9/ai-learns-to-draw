# Refined Anime

*Contemporary Japanese character illustration with quiet charm.*

Refined Anime is our [project name](../README.md) for a direction rooted in contemporary Japanese anime and manga illustration. It is the default for new [figure illustrations](../../workflows/figure-illustration.md) when the brief leaves style open.

**Aim for a cool, composed and stylish first impression and an understated sense of cuteness on a second look.** A confident stance might carry the picture while a slight lift of the lower lid gives the face warmth. For viewers familiar with this tradition, aim to make even a highly stylised face feel natural and specific to this character. The drawing should convey who they are and how they feel at the intended viewing size.

## Required

These are targets for this style. Record [picture quality and style fit separately](review-checklist.md). A work can be excellent with a different aim, and meeting every style cue alone does not establish excellence.

- **Composure and charm together.** At delivery size the character has presence. A gesture, expression or shape adds charm without turning the entire design toward sweetness. Composure can come from the composition even when the character laughs or cries.
- **A convincing face wherever visible.** The [eyes, nose, mouth and jaw](face.md) belong to the same head at the same angle. Enlarge or simplify features together so that the gaze and expression survive. Judge the whole face before the finish of individual features.
- **A clear anime silhouette and expression.** Selective contours and distinct shapes of light and shadow make the pose, gaze and major forms easy to read wherever visible.
- **A clear order of emphasis.** Decide where the strongest contrast belongs. Secondary accents support that choice across the whole frame.

## Workflow

[Overview and step guide](workflow.md) · [Goal map](workflow.goals.svg) · [Workflow diagram](workflow.svg) · [YAML](workflow.yaml) · [Figure stages](../../workflows/figure-illustration.md) · [Review checklist](review-checklist.md)

Apply these checks alongside the figure workflow. Use the [shared approvals](../../WORKFLOW.md#who-decides) for exploration, the full brief and any 3D render. For an edit, start at the first affected stage.

### From references to the brief at 00

Follow the [figure workflow](../../workflows/figure-illustration.md). When visual choices are open, the user asks for a board or 3D is planned, compare existing references in the Mood Board area of the [Visual Development Board](../../techniques/visual-brief.md). Invite the user to mark a detail or draw a guide. Read back the marks and record the agreed cues in one Visual Brief. A settled 2D direction can go straight to the brief unless a board was requested.

Agree on the character, gesture, essential contacts, mood and framing constraints. Leave the exact camera and crop open for 02 where appropriate. [Recommend a route](../../WORKFLOW.md#recommend-a-route-at-00) before direction approval. Include the [00a](#00a-early-txt2img) offer when eligible. On the full route, plan at 01 and [choose the layout at 02](../../techniques/3d-reference.md#when-to-use-3d). A clear 2D guide often suffices for expression or hair flow. If using 3D, obtain explicit approval of the camera render and [return to the same board](../../techniques/visual-brief.md#return-to-the-board-at-02) before the optional preview or the three independent roughs.

### From layout to roughs at 03–05

Before assignment, consolidate either layout route in the [shared rough brief](../../templates/rough-brief.md). Record the pose, expression, silhouette, hair, clothing, light and the source for each. Preserve what conveys composure and where the softer detail should survive. Reuse settled decisions without requesting another approval.

Choose the [drawing principles](../../techniques/figure-roughs.md) that address the main risks in this crop. Give the artists a concrete operation and a visible test while leaving contours open. For a quiet glance, keep the head turn fixed and place the irises under both lids before adding reflections. Check that the gaze still reaches its target and the expression stays relaxed. See [three example assignments](../../techniques/figure-roughs.md#examples-for-the-shared-brief).

At 03, [check each artist's structure before colour](../../techniques/ensemble-rough-sketching.md#check-structure-before-colour). With 3D, [compare against the saved camera](../../library/visual_review/structure.md). Check the head turn against the neck, the far limbs behind nearer forms and both sides of each grip. Fit hair, clothing and footwear to the checked pose. Recheck silhouettes, weight and light in grayscale before mixing.

At 04–05 repeat the visible tests on the originals, the equal mean and the selected guide. A subtle expression can disappear in a blend even when all three head positions match. Check the [whole impression](review-checklist.md) before deciding which mark needs attention.

### 00a Early txt2img

Offer [Early txt2img](../../WORKFLOW.md#00a-early-txt2img) as part of the standard direction discussion when a generated image can meet the brief. State the frame, intended use, permitted backend and number of trials. Skip for a fixed camera or essential contact requiring layout work. Agree on the full brief and run the [00a gate](../../library/project_state/README.md#00a-early-txt2img). No new board is needed for a settled 2D brief.

1. Submit the agreed description alone. Keep the model, frame and wording fixed across a few different seeds where supported. Use stable IDs, retain each original and log available generation settings privately.
2. Read each whole at delivery size before comparing. Check the focal gesture, identity, anatomy, contact, crop, light and exclusions. Check the [style](review-checklist.md) separately. Can the viewer read composure and warmth together? Show all full frames at the same size and report visible failures.
3. Ask which version, if any, the user accepts **as finished** or wants **redrawn**. For example, “Keep B's face and pose but redraw the hand on the cup” selects B for 08 only. “I like B's face” leaves the route open. A failed Must prevents direct delivery.
4. Follow the [selected branch](../../WORKFLOW.md#00a-early-txt2img). For a change to the gesture or perspective that needs construction, return to planning. Preserve the agreed cues in words. Keep the original and its authorship distinct from independently drawn work.

### Optional composition sketches at 00

Draw composition sketches **only when the user explicitly requests sketches**. An open camera choice, a Mood Board request or a hand-drawn guide alone leaves the standard route unchanged.

For a requested [Concept Board](../../techniques/concept-board.md#compare-compositions), agree on the limited scope and pass `concepts` first. The lead normally draws three [DaC](../../DRAWING_AS_CODE.md) sketches. Compare them side by side, accept [freehand guides](../../techniques/concept-board.md#freehand-guides) and wait for a selection. For production, [bind the chosen version](../../library/project_state/README.md#explore-and-select-a-concept) to the full brief. One explicit reply may settle both.

Within that comparison, [ImageGen](../../techniques/concept-board.md#optional-imagegen-at-00) is available only on user request or when DaC work stalls on a specific visual problem. The [cleanup default at 06](../../techniques/model-assisted-cleanup.md#cleanup-backends) stays the same.

### Share the selected image

If the brief includes a selected composition sketch, give the 3D artist and **all three rough artists the same full image** selected at 00. If the user chose B2, use B2 throughout. Match the file to the [approved selection](../../library/project_state/README.md#explore-and-select-a-concept) by artifact ID and revision. Supply the file or an accessible project-relative path and have each artist open it before starting. Keep the other candidates and marked board with the decision record.

| Stage | What to do with the image |
| --- | --- |
| **02 · 3D blockout, if used** | Model the parts needed to test the uncertain relationship. Show the render beside the selected image, explain its scope and wait for explicit render approval. Revisit the same board with the approved view. |
| **03 · Independent roughs** | Give each artist the selected image and the approved camera render. Apply the [priorities by feature](#reference-priorities-by-feature) below. Without 3D, use the agreed 2D layout for the structural cues. Each artist designs their own contours. |
| **03 · Revisions** | Return even a small expression or gaze change to [each affected artist](../../techniques/ensemble-rough-sketching.md#revise-the-independent-passes). Share the intended reading and let each artist resolve the contours independently. |
| **04 · Rough Mixer** | [Open the mixer](../../library/rough_mixer/README.md#prepare-a-round) when the three current roughs arrive. Preserve the equal mean. Let the user keep it or tune weights and lighting, including after revisions. |
| **05–06 · Guide and cleanup** | Check the chosen PNG against all three roughs and their mean. Verify gaze, expression, silhouette and contacts under the selected light. Use the reviewed guide for Stage 1. Keep the reference image out of the blend and cleanup inputs. |

Record the shared reference in the [rough brief](../../templates/rough-brief.md). The passes are independent interpretations of a common image. Never trace it. If the selection changes, renew direction approval and recheck affected layouts and assignments.

### Reference priorities by feature

Follow the current agreed brief and any explicit decisions about individual features first. Use the agreed design cues from the brief and permitted references, including a selected composition sketch when available. Without 3D, use the agreed 2D layout for structure. **The render governs only the features approved at 02.** Treat mannequin hair, clothing, face and colours as provisional unless the user adopted them for the design.

| Feature | Primary reference | What each artist preserves or redraws |
| --- | --- | --- |
| Camera, field of view, crop and perspective | Approved 3D render | Match the horizon, projected scale, frame edges and depth order. Keep the focal point agreed in the brief. |
| Pose, skeleton and weight | Approved 3D render | Place the head, spine, joints and supporting limbs. Fit the character's proportions and contours to those anchors. |
| Grip, support and object contact | Approved 3D render | Keep the contact surfaces and which form passes in front. Recheck the grip after adding sleeves. |
| Facial identity, gaze and expression | Agreed design references and brief | Preserve the face, gaze target and emotion. Rebuild the features for the approved head turn and eye line. |
| Hairstyle, length and volume | Agreed design references and brief | Keep the part, fringe, ties and characteristic silhouette. Redraw the fall and overlaps around the posed head, shoulders and clothing. |
| Outfit, layers and garment silhouette | Agreed design references and brief | Keep the cut, fit, fullness, hem length and defining details. Rebuild the drape, tension and folds around the posed body and supports. |
| Palette, mood and emphasis | Agreed design references and brief | Preserve local colours, warm and cool balance and the order of accents. Replace temporary mannequin colours. |
| Light direction and shadows | Approved 3D lighting, when fixed | Use the agreed key direction and softness. Recalculate cast and contact shadows for the actual hair and clothes. If lighting was provisional, follow the brief and lighting references. |

For example, if the brief specifies long hair and a flared skirt on a seated figure, keep both even when the mannequin has short hair and fitted shorts. Draw the hair falling past the turned shoulder and the skirt spreading over the thighs and seat. Check that the seated weight still reads.

At **02** the lead marks stand-ins and any exceptions in the shared brief. If a required detail conflicts with the approved structure, such as a sleeve hiding a required grip, settle the overlap before assigning **03**. Reopen the [affected decision](../../WORKFLOW.md#who-decides) if the solution changes the direction or approved view. At **04–05** check each rough and the mean against the agreed design and layout. Look for inherited mannequin details even when all three artists agree.

### Intermediate goals

Choose a [goal](../../GLOSSARY.md#reading-a-workflow) you can judge in the current image. For example, the silhouette may already establish composure while the warmth of the expression remains uncertain. Check the eyes in the context of the face, then shrink the whole picture to delivery size. Does the softer expression survive without weakening the stance?

![Refined Anime goals with outcomes, criteria, user choices, approvals and reasons to reopen them](workflow.goals.svg)

### Stage sequence

Follow the conditions in the [step guide](workflow.md) generated from [workflow.yaml](workflow.yaml). For example, at 07 check whether the expression still feels warm after cleanup. If assembling layers at 09, check whether the lighting still draws attention to the face.

Use 10 only when refinement is needed. If a hair highlight competes with the eyes, try [reducing its intensity](../../WORKFLOW.md#choose-parts-and-tune-the-finish) and compare the face and the whole picture. Keep [trial values](../../library/workflow/README.md#local-progress) separate from accepted settings. At 11, judge the whole picture afresh.

![Refined Anime from the Visual Development Board through layout and design review, independent roughs, cleanup, optional edits and review at delivery size](workflow.svg)

### Where to return

Find the first version that lost a cue. Compare the detail, its surrounding forms and the whole picture at matched scale. Keep the accepted action and change one variable at a time.

| What changed? | First comparison | Where to resume |
| --- | --- | --- |
| The pose feels stiff even in silhouette. | Compare the shoulder angle, weight and support in the crop with the intended gesture. | **02** if the layout already lost the gesture. Reconfirm a changed 3D view. |
| The mean loses the direction of the gaze. | Compare both [eyes](eyes.md) against the head turn in each rough. | **03** for conflicting anchors, **04** for misregistration. Preserve the mean and test a local repair at **05** if the blend alone obscures a cue. |
| The face looks blank after cleanup. | Compare the [cheek, lower lid and mouth corner](face.md) with the submitted guide. | **06** if the guide still conveys warmth. Repeat **07** on the revised result. |
| The redraw loses a contact. | Check the [contour](linework.md) at the joint against the selected cleanup. | **08** if a simplified edge erased the turn. Restore the smallest useful section. |
| Shine competes with the gaze. | Inspect [hair volume](hair.md) and [material highlights](rendering.md) in context. | **09** for mismatched layers. At **10**, test a single competing reflection. Recheck the whole at **11**. |

Use the [common recovery rules](../../WORKFLOW.md#where-to-resume) if the evidence points to an earlier step. A strong finish can still fail the brief. Record the user's response separately from the style judgment.

## Preferred starting points

Use crisp lines, cel shading and subtle gradients. Let the subject and lighting determine how far to push each. A pale palette, a broad smile or vivid cheek colour can all work. No fixed eye ratio, palette, level of blush or number of highlights defines this style.

| Decision | Guide |
| --- | --- |
| How can the gaze stay precise with fewer marks? | [Eyes](eyes.md) |
| How can the face show warmth or strong emotion? | [Face](face.md) |
| Where should shine describe the head turn? | [Hair](hair.md) |
| Which contours need emphasis or a break? | [Linework](linework.md) |
| How should skin, cloth and lighting work together? | [Rendering](rendering.md) |
| What if individually successful details compete? | [Common failures](anti-patterns.md) |
| How do we decide whether to keep an edit? | [Review checklist](review-checklist.md) |

## Two possible directions

**A conductor on stage.** Let the raised arm, baton and jacket form a decisive silhouette. A small smile toward the orchestra supplies warmth. Keep the baton visible against the stage lights.

**A cyclist after a climb.** Keep the flushed cheeks and open grin. Use a steady gaze, a strong diagonal through the shoulders and broad shadow shapes to hold the composition together. If the face reads as much younger than intended, compare the eye treatment before sacrificing the flush that tells the story.

These are planning examples. Check the [figure construction](../../techniques/figure-drawing.md) separately. A beautiful finish cannot resolve a missing shoulder or an unclear grip.
