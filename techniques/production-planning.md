# Planning a drawing

Use the [standard workflow](../WORKFLOW.md) for the sequence and [return points](../WORKFLOW.md#where-to-resume). Start with what the viewer needs to understand. At [00 · Visual Brief & Mood Board](visual-brief.md), compare open choices with the user and carry the agreed combination into the plan. Separate fixed requirements from choices such as camera height, crop or background detail. For a small edit, keep the existing composition and check the affected marks. Use the [plan template](../templates/drawing-plan.md) when several decisions depend on one another.

In [Drawing as Code (DaC)](../DRAWING_AS_CODE.md), connect the visual question to an edit you can make and inspect. If the question is whether a highlight obscures a handle, keep the highlight separate so you can hide it without changing the silhouette. Use a parameter only if varying it helps answer the question.

## Define the goal

Use the brief to name the viewer, the intended effect and a reason to undo a change. Keep any guess about the audience tentative. When the means are open, let the agent propose different ways to achieve the effect.

For a [concept diagram](concept-diagrams.md), write down the action and its limits. Try a second valid arrangement on the rough and look for a forbidden one that the picture might accidentally suggest.

For a musician watching a conductor, a short plan is enough. “At reading size, the musician should look more at ease while still following the conductor. Undo a change that makes the gaze wander.” This gives the agent a [decision to test](../PHILOSOPHY.md#what-counts-as-improvement) while leaving expression, gesture and lighting open.

## Compare concepts before roughs

For an open explanation, separate the choice of **how the picture explains the action** from the choice of **how to draw the selected composition**.

| Decision | Hold fixed | Vary | Result |
| --- | --- | --- | --- |
| [Explore visual metaphors](visual-metaphor.md) | Viewer, behaviour, constraints and viewing conditions | What represents each role, what moves and how | Separate candidates with a reason to keep or reject each |
| [Explore shapes with ERS](ensemble-rough-sketching.md) | Chosen mechanism, frame, pose and anchors | Uncertain shapes within the same composition | Compatible roughs and their equal-weight mean |

At 00 agree on the action and limits of [a concept comparison](concept-board.md). Use the [limited 2D gate](../library/project_state/README.md#explore-and-select-a-concept) for new alternative thumbnails. Judge each alone before comparing at equal width. Once the production direction is agreed, use 02 for layout variations of the selected explanation. Keep distinct mechanisms separate. Averaging them can erase the relationship under review.

Carry the selected mechanism, essential contacts and one misleading reading to guard against into [the shared rough brief](#starting-from-scratch). If the choice changes the agreed direction, reopen it before proceeding. A study comparing independent finished solutions can end with a comparison under its own agreed protocol.

## Hierarchical Goal Decomposition

**Hierarchical Goal Decomposition (HGD)** is a planning strategy for drawings where we know some of the answers before others. Start with the intended effect, however tentative. Break out only the decisions that benefit from their own target or check. A goal can span several layers or cover a single mark.

| Goal scope | Question | Example evidence |
| --- | --- | --- |
| **Local** | What can we settle about one part? | A pose guide shows the wrist angle. A selected face gives a reference for the next redraw. |
| **Relational** | What must read when the parts meet? | With both figures visible, the palm rests on the shoulder and the recipient turns towards the speaker. |
| **Global** | Does the whole illustration hold up and convey the intended effect? | Inspect the full scene at delivery size. Ask what viewers made of the exchange before pointing out the hand. |

These are scopes of judgment. Move between them as evidence becomes available. Decide **what needs to hold** before using [SMD](specialist-model-delegation.md) to decide **who could help**. For each consequential choice, note the source, what it can establish, when to check it and what would reopen the choice. A short note on the rough can suffice.

The [Refined Anime goal map](../styles/refined-anime/workflow.goals.svg) groups reusable goals by phase. Each [goal](../GLOSSARY.md#reading-a-workflow) has an intended outcome, observable criteria and reasons to reopen it. The linked step tells the agent what to do and when. Choose the scope of judgment for the actual work. For instance, a comparison viewer can support a local check of an eyelid, a relational check of gaze direction or a global choice between two pictures.

### Help the user decide

When a choice depends on seeing the alternatives, state **what the user should be able to compare or adjust** as the outcome. Choose an output that supports that goal. Name the decision, what must stay fixed and how the agent will verify the result. Use the simplest option that makes the difference visible. A matched pair may be enough.

| User choice | Output | Criteria |
| --- | --- | --- |
| Which framing keeps the gesture clear? | Two views of the same [3D layout](3d-reference.md) | Only the camera changes. Both views show the relevant contact at the intended crop. |
| Which cleanup works as a whole? | [Comparable candidates](../library/visual_review/README.md#compare-cleanup-candidates) with matching detail views | Switching candidates preserves the view and the returned ID identifies the image shown. |
| How bright should the window reflection be? | A [reversible control](finish-board.md#apply-the-selection) with a full-scene preview | The control changes the reflection alone. Replaying the value restores the chosen appearance. |

The lead still reviews the artwork and points out known faults. Keep the tool check, the user's actual choice and the assessment of the resulting picture separate. If none of the options works, keep the decision open and identify what to change. Follow the existing [approval rules](../WORKFLOW.md#who-decides).

### Worked plan for a group scene

The lead character has just come off stage. One friend rests a hand on the lead’s shoulder. Another waits in the doorway. The viewer should notice a quiet moment of relief amid the backstage bustle.

| When | What to settle | Check and limit |
| --- | --- | --- |
| Layout | Block in the room and doorway in Blender. Pose the lead and first friend together with [3D mannequins](3d-reference.md). | Check camera height, scale and reach. Obtain [user approval](../WORKFLOW.md#from-brief-to-delivery) of the chosen render before roughs. Leave the expressive contours and mood open. |
| Rough | Place the second friend in the doorway. Keep the shoulder contact visible in the shared composition. | Check the three silhouettes together at thumbnail size. Move the doorway figure if it merges with the pair. |
| Cleanup | Prepare [group guides](model-assisted-cleanup.md#prepare-layer-guides) from the reviewed mean. Clean up the room and doorway figure separately with ImageGen. Keep the touching pair together. If [Forge Neo is explicitly selected and configured](model-assisted-cleanup.md#cleanup-backends) for the pair, use it to explore the lead’s expression. | Check the shoulder contact. Compare the proposed face in the scene before selecting it. Keep local-only material out of remote passes. |
| Assembly | Keep the reviewed raster layers. If the eyes need individual control, [reconstruct](code-reconstruction.md#generated-outputs) those marks before assembly. Compare the face with the selected expression, then inspect the pair against the room. | A close match can still look tense beside the friend. Revisit the expression or gesture if necessary. If the doorway steals attention, try lowering its contrast first. |

Use rough stand-ins for unfinished parts. Check the composition as soon as a relationship can be seen. Save the last working version before revising a choice. If the scene suffers, reopen the smallest relevant decision, even the choice of reference. Preserve unrelated work and recheck the affected relationships and the whole. Respect fixed requirements throughout.

Stop when the brief is met and the picture [passes review](../WORKFLOW.md#visual-quality-first). If the decisive effect remains unclear, keep the alternatives and record the unresolved question. For example, “The hand rests on the shoulder in both versions. I can’t tell whether the smile reads as relief or discomfort at poster size.” Keep that judgment separate from any viewer feedback.

## Choose the challenge

**Study.** Keep the skill under test visible. Hold surrounding features steady so a failure teaches something. If the question is whether a grip reads, hiding the hand invalidates the test.

**Artwork.** Build around [documented strengths](../CAPABILITIES.md). Spend the most effort on what carries the picture. If the brief leaves the pose open, choose a familiar view and put the novelty in costume, lighting or expression. Test interacting risks separately before combining them.

## Choose an art direction

Choose a [workflow](../workflows/README.md) by purpose, then [carry the style through production](../WORKFLOW.md#carry-the-style-through-production). Refined Anime is the default for new figure illustrations. Name the defining effect in the shared brief and leave the means flexible. Follow a different [project style](../styles/README.md) or custom direction when requested. For [Refined Anime](../styles/refined-anime/README.md), a musician might carry composure in the silhouette and warmth in a glance. Sketch both before deciding on line weight or lighting. Preserve any treatment requested in the brief.

## Decide what to test first

Use a [Perceptual Sensitivity Map](perceptual-sensitivity-map.md) to separate where attention may go, what change might be noticed and how it could change the meaning of the picture. Mark the relationship on the rough. Pair each consequential uncertainty with a reference or construction check and a fallback. A visible focal point can be familiar to draw while an easily missed contact needs the first test.

For example, a player watching the conductor may draw attention to the face. If the bow grip is uncertain, check the thumb against the stick before painting the eyes. See the [worked plan](perceptual-sensitivity-map.md#worked-plan).

## Choose support for each uncertain part

For figures, consult [professional examples and repair checks](figure-drawing.md). When a camera or pose is hard to visualize, use [3D as a drawing mannequin](3d-reference.md). Keep the design sheet and the spatial guide separate.

| Decision | Useful support | Check before proceeding |
| --- | --- | --- |
| Preserve identity at a familiar angle | Reuse an approved construction or editable paths when allowed. | Compare landmarks before adding hair and accessories. |
| Change viewpoint | Pose a mannequin or 3D head and match camera height, turn and tilt. | Check the projected centre line, near and far eye openings, jaw and neck. A different camera can change all four. |
| Show contact or weight | Use a permitted photo or pose a model with a similar prop. | Follow the arm through the wrist. Mark which fingers pass in front of the object and where the others disappear. |
| Keep the story clear with less complexity | Try a different crop, silhouette, prop placement or natural overlap. | Reject a workaround that removes a requested action or obscures the point of the study. |

Respect reference restrictions. In a text-only exercise, stay within the allowed text and construct a fresh rough. If geometry reuse or tracing is allowed, record exactly what carried over and where it came from. Keep private inputs and derived material within the publication boundary.

## Decide who draws and who checks

For each consequential feature, check [production and evaluation evidence](../CAPABILITIES.md#production-and-evaluation) separately. If you can judge a fold but struggle to construct it, consider [Specialist Model Delegation (SMD)](specialist-model-delegation.md). Choose the smallest permitted task, mark what must stay fixed and plan a fallback.

If you can draw the fold but cannot judge whether it hides a broken wrist, plan a wider comparison with a permitted reference. If neither capability has support, establish a structural check before relying on a candidate. Keep the challenge visible in a study.

## Starting from scratch

After selecting a production concept, when the agent must invent the composition or principal forms, make independent roughs the default first drawing step. A text brief, palette or style guide still leaves those decisions open. For a supplied composition, a local correction, a reconstruction or a study of solo drawing, follow the existing design or study protocol. A new export alone does not call for new proposals.

1. The lead sets the brief, common canvas, pose, anchors, permitted references and open choices. Assign three drawing subagents one rough each in [isolated sessions](ensemble-rough-sketching.md#design-the-independent-passes). Keep the lead's own candidate out of the shared brief. If exploring different compositions, choose a direction first and obtain compatible roughs for that composition.
2. Check framing and resolve incompatible poses or contacts. Preserve each rough and [render the unblurred equal-weight mean](ensemble-rough-sketching.md#blend-without-losing-the-originals) before selecting a guide, even if one proposal looks promising. Compare all four at the same size. Use the mean as the actual Stage 1 MAC input, including for ImageGen. For separate passes, prepare [layer guides](model-assisted-cleanup.md#prepare-layer-guides). If it obscures a required silhouette, expression or contact, test a local repair on a copy first. Follow the [guide exceptions](../WORKFLOW.md#route-choices-and-exceptions) if the repair fails or the brief restricts the guide.
3. Record which guide you used and why. Note any skipped pass or missing blend, including incompatible inputs. Respect user limits and solo study protocols. If isolated sessions are unavailable, label solo variations accurately.

## Choose a production route

Plan for MAC and visual review on new finished illustrations. [Choose the cleanup backend](model-assisted-cleanup.md#cleanup-backends) before sharing a guide. Default to ImageGen or explicitly select configured Forge Neo. Specify the delivery format, which contacts must hold and whether individual marks need to remain editable. Review the raster before committing to a redraw. See [route choices](../WORKFLOW.md#route-choices-and-exceptions) and [future review](../WORKFLOW.md#when-to-reconsider-the-default).

For each open [shape decision](../DRAWING_AS_CODE.md#shape-uncertainty), name the constraint, the alternatives and the check that will settle the choice. For example, keep a hand on the handle and try two sleeve shapes. Compare them with the wrist visible. If the grip itself is unclear, check the hand and handle together before deciding where the cuff ends.

Use the [production framework](../DRAWING_AS_CODE.md#production-framework) per layer. Pick a single rough for a fixed design or [Ensemble Rough Sketching (ERS)](ensemble-rough-sketching.md) to explore competing lines in the same composition. Share the pose and framing, leave the uncertain contours open and inspect the blend before committing to cleanup. If the action changes across sketches, resolve it first.

For example, a portrait might use independent proposals for a windblown fringe while keeping a supplied pose guide fixed. Pass the chosen guide to the selected backend and check the full expression. If separate fringe locks must remain editable, reconstruct the selected locks in context. Choose the background workflow separately.

## Choose the cleanup method

Keep the marks under direct control when the brief tests independent construction. When generated material is permitted, [Model-Assisted Cleanup](model-assisted-cleanup.md) can resolve selected parts of a rough. Decide whether the return should contain lines, flat colours or lighting. Plan one shared frame before splitting layers. If an overlap carries the action, test it in the first assembly before adding finer detail.

## Plan the next edit

Use [Code Reconstruction](code-reconstruction.md) when a permitted reference contains forms you need to edit individually. Choose a manageable region for each pass. Identify the adjacent shapes needed to judge it and reserve a view of the whole. If the brief requires an entirely vector result, include every visible layer in the plan. For a raster deliverable, retain a reviewed cleanup when it fulfils the brief.

For example, first check a reconstructed eye at native size. Then place it in the face without carrying over the study's surrounding skin or hair. If the gaze changes, check both lid openings and pupil positions before refining highlights. If the reconstruction falls short, revise the affected marks or expand the region. Preserve the original reference and disclose any raster regions retained in the artwork.

## Decide at the rough stage

Draw the silhouettes and the hardest connection early. For a figure, sketch through clothing and foreground objects to locate both shoulders, elbows and wrists. Place the eyes and chin on the same head construction. Compare against a similar view when available. Use ratios to describe differences, with the chosen landmarks and viewpoint stated. A single face cannot establish a universal cutoff.

Inspect the rough at the intended size. Separate what is visible from an explanation such as tilt, style or occlusion. Check whether that explanation fits adjacent landmarks. If the structure is unclear, revise the rough, add permitted support or use the fallback. Keep an explicit requirement intact even when it needs a separate preliminary study.

## Review the result

Apply [visual quality first](../WORKFLOW.md#visual-quality-first). Assess each image independently at delivery size. State failure or uncertainty before discussing technique. Style fit cannot rescue a failed illustration.

In the [visual feedback loop](../DRAWING_AS_CODE.md#visual-feedback-loop), choose a check that answers the question. A difference image can locate an edit. To judge its effect, inspect the rendered picture as a viewer would. Look at the whole before pointing out the predicted fault. For a local concern, [compare a tight crop, the surrounding structure and the whole](perceptual-sensitivity-map.md#inspect-and-correct-a-small-area). Keep the framing and scale matched between revisions. Record any difference between what drew attention, what required a cue and what actually changed the reading of the picture.

Judge the delivered image against the brief at its intended size. Give no bonus for effort, difficulty or ingenuity. AI involvement and the limits of SVG may explain a production decision, but they do not lower the visual standard. If a required action is unreadable, say so even when the lighting and linework succeed.

Check the intended impression alongside the action. If several details reinforce an unwanted effect, keep the most informative one and test a change elsewhere. The [Refined Anime review](../styles/refined-anime/review-checklist.md) includes a check for lost warmth after simplification.

**Avoid post-hoc rationalization.** Before drawing a deliberate distortion, state its purpose and what must remain clear. A decision made during revision applies to the next version. Never backdate it to excuse the previous one. When reviewing an existing work with unknown intent, describe the visible effect and leave intent unknown. Even a planned exaggeration can fail.

| Finding | What to report |
| --- | --- |
| Meets the requirement | Name the visible evidence and limit the claim to the feature checked. |
| Fails the requirement | Identify the location and consequence. Separate the suspected cause from what is visible. Propose a specific change and compare the result at the same size. |
| Uncertain | State what could not be established and what view, reference or feedback would resolve it. Keep the question open. |

For example, an oversized glove should still show a firm grip if the brief calls for one. If the thumb merges with the handle at delivery size, record that the contact is unclear. Try separating their silhouettes and check the grip again. Calling the glove cartoonish does nothing to establish that the grip reads.

At handoff, preserve human objections alongside the AI assessment. A plausible explanation or a majority of AI votes cannot settle a disagreement. Save new evidence in the [study record](../templates/study.md) and update the register when a future decision would change.

## Same subject, different plans

**Artwork — a violinist waiting backstage.** The face and instrument must read in a small poster. Start with a familiar head angle and a violin resting beside the player. Check the face and violin silhouette at poster size. If the scroll merges with the jaw, move the instrument lower. If the brief requires active playing, preserve the playing pose and use a matching reference.

**Study — a bow grip.** Keep the bow, camera and wrist angle fixed. Use a permitted close-up to locate the thumb and finger contacts. Compare two line treatments at the same scale. If the fingers merge, remove sleeve detail and redraw the contacts. Keep the grip visible in both attempts.
