# Refined Anime Compositing (RAC)

**Start with a solo image worth keeping. Create the additions for that image.** The lead is the only artwork needed to begin. Design each supporting character, prop, background or effect for its place in the current picture. A second character is optional.

[Step guide](diagrams/refined-anime-compositing.md) · [Workflow](diagrams/refined-anime-compositing.svg) · [Goals](diagrams/refined-anime-compositing.goals.svg) · [Source](refined-anime-compositing.yaml)

This experimental workflow applies [figure illustration](figure-illustration.md) and [Refined Anime](../styles/refined-anime/README.md) to an existing image. Use the [shared approvals](../WORKFLOW.md#who-decides) and [production defaults](../WORKFLOW.md#route-choices-and-exceptions). If the lead still needs to be drawn, first make or select that solo image.

## 00 · What makes this image worth keeping?

Keep the original intact. At delivery size, identify the expression, gesture or silhouette that first attracts attention. Mark what may be covered, moved, extended or recoloured. Preserve the lead’s existing appearance and placement unless the brief allows changes. For a flat source, check whether an addition can sit in an open area or needs a separate mask around the lead.

Agree on the intended effect and boundaries for exploration. The artist can decide minor details within those limits as the picture develops. Reconfirm a material change such as turning a distant passer-by into someone embracing the lead. Check sharing permission separately for every visible source and derivative.

## What guides the new drawing?

| Input | What it can establish |
| --- | --- |
| Lead and last kept picture | The available space, protected silhouette, viewing angle, light direction, palette and strongest contrast. Mark uncertain depth or perspective for a layout check. |
| Optional references | Selected features such as a friend's hairstyle, coat cut, a bag's construction or the material of a canopy. Identify the cues to carry forward in the [rough brief](../templates/rough-brief.md). |
| Layout in the current frame | The new element's size, position, turn, gaze, support, overlap and cast shadows. Adapt the design to this view. |

With no reference, design the open details within the agreed brief. A reference can be useful even if its viewpoint and lighting are entirely different. Reuse a finished asset only when that use is intended and permitted, and the asset fits the layout. If the pose or perspective conflicts, draw the element for the scene.

## 01 · Choose the input

Read the [original before cutting it out](../techniques/compositing.md#start-from-the-source). Keep the source file, a soft silhouette and any binary stencil separate. Mark what may be covered and what may be redrawn.

| Need | Method | Limit to test |
| --- | --- | --- |
| Move the new element independently later | A · Draw in context and clean up a separate layer | The complete gesture must survive without the lead in view. |
| Redraw part of a placed draft | B · Inpaint the assembled guide | A good local change can break an adjacent contact. |
| Explore possible additions without a second image | C · Inpaint open space around the lead | A flat trial can suggest a pose. Hidden anatomy and independent layers remain unresolved. |

The full route applies to original principal forms. B and C are optional experiments under the [guide and route rules](../WORKFLOW.md#route-choices-and-exceptions). Identify the exact input, permitted context, trial budget and intended use. Keep the layout, approval, board and sharing checks that apply. A trial never selects itself as a production guide.

## 01–10 · One addition per pass

The diagram shows one pass. Begin with the solo image on the first pass and the last kept picture thereafter. Keep a dependent set together, such as a supporting figure holding an umbrella and the shadow it casts.

For A, [keep scene and solo views of the same rough](../techniques/model-assisted-cleanup.md#clean-up-a-supporting-figure-behind-a-fixed-lead). Test placement by returning the solo rough to the scene before asking for cleanup. For B or C, [check the masked pass](../techniques/compositing.md#check-a-masked-pass) in the same frame. Stop after an exploration and record what was learned.

1. **Name the gain.** What could the viewer now infer about the lead, the place or the moment? Identify a reason to leave this element out.
2. **Find the shape in the picture.** Block in a silhouette on a separate layer at the intended size. Check negative space, gaze and overlaps at thumbnail size. Mark which edges pass behind the lead and draw enough of the hidden shape to cover planned moves. For a physical interaction, check both sides of the contact together.
3. **Finish the chosen addition.** For new compositions or principal forms, follow the [from-scratch route](../techniques/production-planning.md#starting-from-scratch) around the fixed lead. Derive [layer guides](../techniques/model-assisted-cleanup.md#prepare-layer-guides) from the reviewed selection. Keep crop origin, scale and padding. For independent placement obtain a complete layer with its own alpha. For an agreed local edit retain the original underneath the masked patch. Simple supporting marks can be drawn directly on their own layers.
4. **Make the change reversible.** Save the plain assembly. Link the addition to its mask, placement, colour corrections and effects. Clip a shadow to the surface receiving it and switch it with the object casting it. Hide the addition and its effects together to check that the previous picture returns.
5. **Compare and decide.** Keep, revise or remove the addition. Save the retained version separately from trials. Repeat from 01 within scope or finish at 11. Recheck the applicable gates on each pass. If a required cue is missing, resolve it before delivery.

| Compare the new picture with | Question |
| --- | --- |
| The last kept version, at the same size | What did this addition contribute? What became harder to read? |
| The original solo image | After all the additions, does the same expression or gesture still draw the eye first? |

A convincing new figure can still weaken the picture. Try hiding it before spending more time on its finish. Record the artist’s prediction, any viewer response and the user's choice separately.

## Example · Someone has arrived

Imagine a solo portrait of a woman glancing left with a small smile. The open space on the left gives her gaze somewhere to go. The aim is to suggest that she has just spotted a friend at a station.

Suppose the only reference for the friend is a front-facing portrait in a red coat. Keep the short hair and double row of buttons. Sketch the friend farther down the platform, turning toward the lead with one hand raised. Check that the hand clears the lead's profile. Draw the foreshortened sleeve and the lit edge of the coat from this view. If the red steals the first glance, try showing less of the coat behind a platform rail.

| Trial | What to look for | If it competes |
| --- | --- | --- |
| Draw the friend in the path of her gaze. | Her smile now seems directed at someone. | Shift the figure off the edge of her profile or soften the contrast around the second face. |
| Draw the platform canopy in perspective behind them. | The place becomes clear without a caption. | Move the roofline away from her eyes. |
| Design a suitcase to enter the foreground at the bottom edge. | The overlap adds depth or suggests travel. | Remove it if the scene already reads or it hides her gesture. |

Each trial starts from the last version worth keeping. The canopy alone might be enough for a brief about travel. The friend matters when the brief is about a reunion. These are proposed tests, not observed results.

## 11–12 · Review and preserve the scene

Judge the whole at delivery size before inspecting joins. Check fine hair on light, dark and actual backgrounds. Inspect the tightest overlap with shadows hidden, then restore them and recheck the whole. Verify the promised edits on a copy and restore the selected state.

Keep the solo original, layered master, representative export and notes on sources, decisions and edit limits. An SVG can expose placement and masks while the [interior marks remain raster](../techniques/code-reconstruction.md#generated-outputs). Keep hidden sources within their sharing limits.
