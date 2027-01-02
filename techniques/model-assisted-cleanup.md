# Model-Assisted Cleanup (MAC)

[Standard workflow](../WORKFLOW.md) · 06–07 · Clean up and evaluate the result

**Model-Assisted Cleanup is a production method within [Drawing as Code](../DRAWING_AS_CODE.md).** The artist or agent designs a rough and specifies what must survive. An image model resolves selected parts of that rough. The lead reviews the result in context and decides what to keep, correct or rebuild.

Check the [production route and guide requirements](../WORKFLOW.md#route-choices-and-exceptions) before preparing inputs. For Stage 1 from [independent roughs](ensemble-rough-sketching.md#decide-what-to-pass-on), verify that the [chosen Rough Mixer guide](ensemble-rough-sketching.md#choose-a-mix) conveys one action. Submit the exact reviewed PNG. For a smaller cleanup frame, [fit and verify a smaller guide](../library/rough_mixer/README.md#fit-a-smaller-cleanup-frame) and review it before submission. For separate groups, use the [layer procedure](#prepare-layer-guides). Compare the return with the actual guide, the mean and the individual proposals.

Use [Specialist Model Delegation (SMD)](specialist-model-delegation.md) to decide whether to hand off cleanup and how to check it. The lead can retain a rough even after requesting a return. A polished result alone cannot verify the underlying construction.

A [direct 3DCG preview](3d-reference.md#direct-cleanup-preview) at 02a uses only the approved render to inform the rough brief. Apply the backend and submission checks below. Keep this exploratory result separate from Stage 1 and the optional finishing pass.

## Cleanup backends

**ImageGen is the default.** Use it when the brief allows it and no other backend is specified. Select **Forge Neo** for local img2img when requested or explicitly agreed in the plan. A configured profile alone does not change the default. Resolve sharing restrictions before sending any guide.

For [separate goals](production-planning.md#hierarchical-goal-decomposition), plan each pass with its own allowed inputs, backend and check in the scene. If a new need arises, confirm the scope before sending the guide. Keep local-only imagery and its derivatives out of remote inputs, including context layers in a composite.

### Forge Neo profile

Use only `private/forge-neo/PROFILE.md` relative to the repository root. This Git-ignored file is the local setup guide. Read it only when considering Forge Neo. Keep these details there:

- The approved local or LAN endpoint, access method and a reference to credentials if needed. Keep secret values out of the document.
- Recommended models, selection criteria, optional adapters and any model-specific restrictions.
- Positive and negative prompt guidance, recommended settings and how to run img2img with the guide. Include framing, denoising strength and seed policy where relevant.

Use the [shared client](../library/forge_neo/README.md) for Forge Neo. It reads the local profile and a project-specific case. Inspect the guide, run the read-only checks and review the prepared request before generating. Keep backend preferences in the local profile. The shared client needs no external skill or notebook.

For [00a Early txt2img](../WORKFLOW.md#00a-early-txt2img), verify production authorization and the intended use separately. Only 00a originals can take that shortcut to delivery or redraw.

The [optional text-only comparison](../WORKFLOW.md#optional-text-only-comparison) is a separate study outside MAC. Use explicit txt2img mode only when authorised. Record which adapter roles are permitted, omitted or unknown. Keep style, subject identity, pose and other purposes distinct. A role describes intended use and cannot predict every effect on the image. If the scope of an exclusion is unclear, settle it before submission. Preserve unrelated adapters and account for any trigger changes.

If the profile is absent, unreadable or lacks the information needed for the requested pass, treat Forge Neo as unsupported. Do not search for other configurations, guess addresses or probe services. If the selected backend is unavailable, keep the guide and report the blocker. Obtain approval before switching backends. Never send a local-only input to a remote service.

Record the backend and the visual decisions in shareable notes. Keep run details private. Check exported metadata, screenshots and logs for connection details, model names and prompts before sharing.

### Check an img2img pass

1. **Verify the input.** Confirm that the selected route accepts the intended source and target model. A reference used to write a prompt may never reach the image model. Inspect the prepared request for the actual guide, dimensions, crop or padding and denoising strength. Check the endpoint and model components before sending. Keep the reviewed guide unchanged.
2. **Separate evidence.** Distinguish a requested adapter, a resolved inventory entry, a record in the returned metadata and a verified file hash. Mark missing evidence as unknown. Even a hash match cannot tell you which visible change the adapter caused. Record the actual seed and settings privately where available.
3. **Branch from the guide.** For a strength comparison within one stage, reuse its input, model, prompt, seed and framing. A [finishing pass](#optional-finishing-pass) changes the input, so the comparison shows the cumulative effect. For an adapter test, keep trigger text fixed or test the trigger separately. If several inputs changed, describe the combined result.
4. **Handle uncertain outcomes.** Save and inspect each return. If a generation request times out after submission, report the outcome as unknown and check for an existing result before considering another run. Do not automatically resubmit.

### Explore Stage 1 candidates

At 05, distinguish the decisions the rough establishes from marks the model may redraw. For example, keep the gaze and a hand resting on a ledge while allowing the face and folds to be redrawn. Resolve contradictory anatomy or support in the guide first. A readable pose and aligned landmarks leave drawing quality unproven. Close preservation can reproduce weak drawing even when the agent sees no fault.

For Forge Neo, use the starting strength for roughs in the selected model's [profile](#forge-neo-profile) unless the user specifies otherwise. Check the local comparison guidance in `private/README.md` when available. Apply overrides to individual cases. Keep the settings for other models, direct 3D previews and [Stage 2](#optional-finishing-pass) separate.

For an open choice, use existing returns first and stay within the agreed scope. Branch each trial from the same reviewed guide and frame. Use a separate case for each submission and follow the [backend checks](#cleanup-backends). Skip unavailable controls and label unverified settings. Stop when the question is settled.

| Step | Change | Decision before continuing |
| --- | --- | --- |
| Check variation | Try a small set of seeds at the starting strength. Keep the guide, model, modules, prompt and other sampling settings fixed. | Which whole images hold up? Which faults or losses recur across seeds? |
| Diagnose drift | If a required cue changes, test a lower strength with the same seeds. Change only strength within each pair. | Does the cue return? Does the finish also inherit weak lines, stiff forms or other flaws? Check both outcomes across the pairs. |
| Refine one cue | Pick a baseline and hold its seed. Test one wording change or a smaller strength step. | Compare with that baseline. Identify the visible gain, any loss and whether another trial would answer a new question. |
| Select | Show all candidates at the same delivery size, then inspect matching details. | If the user wants to choose, wait for their decision. Preserve one passing [whole Stage 1 image](#optional-finishing-pass) before any regional work. |

Record **standalone quality** at delivery size before checking **guide fidelity**. Compare the crop, pose, landmarks, contacts and light against the actual input. Check which limb passes in front and where clothing sits relative to the body. A shirt can stay tucked while the waistline moves. Flag lost Musts separately. When [shortlisting with the user](#shortlist-with-the-user), keep the agent's assessment, style fit and the user's verdict distinct.

If several controls changed together or a key control such as the seed could not be verified, report the observed difference as exploratory. Avoid attributing it to one setting. To [explore a missing effect](specialist-model-delegation.md#explore-a-missing-effect), test a promising combination against individual omissions. Keep exact run settings in the [private workspace](../WORKFLOW.md#private-workspace), including for public studies. Preserve rejected trials under their original sharing limits.

Before another pass, [diagnose where the effect appeared and what else changed](specialist-model-delegation.md#diagnose-a-model-return). If the guide already contains a recurring fault, [return to its source](../WORKFLOW.md#where-to-resume). Follow the [stop rule](../WORKFLOW.md#when-to-stop-retrying) throughout.

#### When to start closer to the rough

An individual brief can call for close preservation. Before recommending a lower starting strength as routine practice, check [two capabilities](../CAPABILITIES.md#production-and-evaluation) on several new, comparable works.

1. **Drawing.** Do users find the roughs worth preserving? In matched comparisons, do the closer cleanups hold up as finished illustrations?
2. **Evaluation.** Can the agent independently spot the quality problems that matter to users? [Record its assessment before feedback](../CAPABILITIES.md#testing-a-review-criterion) and retain missed faults and disagreements.

Keep the current starting point until both have human evidence. Time elapsed, agent confidence and higher fidelity scores alone cannot settle either question.

### Shortlist with the user

1. Review each whole image on its own first. Group comparable returns from the same stage, guide and frame. Preserve any existing candidate IDs. Keep preview and text-only experiments outside the production set.
2. Once two returns are comparable, open the [project gallery](../library/visual_review/README.md#project-gallery). Maintain its ordered list for the user. Append later batches and reopen the same page. Keep IDs stable across sets and record a parent ID only for a known variation. Use verified settings for seed, strength and prompt comparisons. Keep the full gallery private. Check matched details in the most divergent candidates. A common crop can miss a landmark that moved.
3. Show the user how to assign A and B, filter candidates and return their marks. Validate and save copied choices against the current revision before adding candidates. Carry forward the checked marks and leave new candidates neutral. Report the favourites, holds and exclusions by ID. Leave unmarked images neutral. The displayed pair, a filter and saved browser state carry no approval. Resolve conflicting or stale choices before acting.
4. A clear selection in chat settles its stated scope. For an open choice, take the relevant candidates and matched details to a [Finish Board](finish-board.md#compare-with-the-user) when requested or useful. Record the actual decision separately. Preserve the chosen original before any finishing or regional edits. Never send the comparison page or thumbnail to a cleanup backend.

### Optional finishing pass

For a full illustration, **Stage 1** is one reviewed output from the rough guide. Several attempts or [base models](#another-base-model) may produce candidates for this stage. Select the entire image that holds up best. Preserve its original file and record the selection before retouching or combining regions. If the raster meets the brief and [delivery requirements](../WORKFLOW.md#route-choices-and-exceptions), it can go straight to [final review](../WORKFLOW.md#visual-quality-first).

**Stage 2** repeats 06–07 on the selected image when the user asks for polish or there is a visible gain to test. For example, try clarifying a jacket's folds while keeping the gesture, expression and light unchanged. Strong preservation can carry a flaw forward. If a required contact already fails, [address its cause](../WORKFLOW.md#where-to-resume) first.

1. **Verify the source.** Use the intact Stage 1 frame as the only image input. Keep the original dimensions, crop and colours. If the backend needs a PNG, verify that its decoded pixels match the selection. Save the input revision and its relationship to Stage 1. Check [backend and sharing permissions](#cleanup-backends) again for this image.
2. **Limit the change.** Use a fresh case and the same approved model by default. Describe what to refine and what to preserve. For img2img, favour lower denoising strength than the rough pass where supported. Keep the prompt, seed and other controls stable where useful. For a tool without a strength control, request a close edit and verify the result visually. Record actual settings privately. No single strength fits every image.
3. **Choose between whole images.** Save Stage 2 separately. Judge it alone, then compare both stages at delivery size and inspect matched crops with surrounding forms. Check the target improvement, framing, identity, expression, anatomy, contacts and light. Use a [Finish Board](finish-board.md) for an open choice. If the gain is unclear or a required cue changes, keep Stage 1. Record the chosen version, reviewer and reason, then repeat final review on that version.

For another finishing trial, branch from the same intact Stage 1 image. Follow the [retry rules](../WORKFLOW.md#when-to-stop-retrying). Keep any later local correction or [regional assembly](finish-board.md#assemble-in-one-svg) separate from both originals.

### Another base model

At 07, preserve cleanup A. If the user asks for a different treatment or the lead can name a useful comparison, identify the feature, what must stay fixed and when to stop. Try an existing candidate first. If another model is needed, use an authorized selectable base model and a fresh case for B. Recheck the backend, model, destination and permission for all inputs. Obtain agreement for any change outside the approved scope. An open or unknown submission must be reconciled first.

Run 06–07 from the same reviewed guide and frame. A and B are alternatives within the same stage. Keep prompt, seed, treatment and output size comparable where supported. Record necessary differences privately. Avoid feeding A into B for this comparison. Keep separate originals and record which model was requested, resolved and confirmed, leaving missing evidence unknown. A seed change, adapter change or backend name alone cannot establish a different base model.

For explicitly selected Forge Neo, use a [named profile alternative](../library/forge_neo/README.md#alternative-base-models). If the requested route cannot select or verify a different model, explain the limitation and preserve A. Do not claim a model comparison or silently switch services. Judge each return independently, then compare the whole and matching crops. [Decide how to use each candidate](finish-board.md#decide-what-to-keep), including whether a treatment alone is useful. Do not generate a series without a new question.

### Comparing backends

Use the same reviewed guide, framing, target size and visual constraints. Record differences in controls privately. Judge each cleanup separately at delivery size before comparing the returns. When redraws exist, judge those independently, compare like stages and check [each redraw against its own cleanup](code-reconstruction.md#locate-a-change). Keep the original dimensions alongside normalized views. Different prompts, sampling controls or amounts of manual correction limit what a pair can show. Matching seed numbers across backends do not establish equivalent noise.

Compare several subjects and seek human feedback before proposing a new default. The [Direct DaC review date](../WORKFLOW.md#when-to-reconsider-the-default) applies only to skipping cleanup.

## Text-only comparison

For a [separately agreed study](../WORKFLOW.md#optional-text-only-comparison), test what a model can express from the brief alone. Use the [same priorities](visual-brief.md#priorities-and-visible-evidence), subject, frame dimensions and review criteria. Pick a question and a trial budget before generating. Use an existing result if it answers the question. A finished project can be compared without reopening production.

- **Matched settings.** Pair each text-only run with a named production pass. Reuse the checkpoint, modules, adapters, triggers, positive and negative prompts, seed and sampling settings where supported. Record mismatches and unknowns. Image guidance and denoising strength do not carry over. A common seed cannot guarantee a common composition.
- **Exploration.** Adapt the wording or seeds to target a missing relationship. Record what changed and why. Keep all outcomes, including failures. Report how the closest example was selected. Keep this set separate from the matched pairs.

Use only an explicitly authorised backend and sharing scope. For Forge Neo, follow the [profile rules](model-assisted-cleanup.md#forge-neo-profile) and [text-only instructions](../library/forge_neo/README.md#text-only-comparisons). Submit no image, mask, spatial control or second pass. Distinguish the roles of permitted adapters and clarify consequential ambiguity before preparing requests. Never fall back to txt2img after a failed cleanup.

Prefer to run after the independent roughs are saved. Keep prompts derived from outputs, generated pixels and findings out of the rough assignments. These images never feed the mean, cleanup, finishing or composite. Judge each independently, then compare the full frames at equal scale. Use matching crops only for aligned landmarks. Record the limits of comparing a single generation with a selected or polished result. A failure here leaves the approved production path intact.

## Decide what to delegate

Tell the model which alternatives it may resolve and which relationships to preserve. For instance, allow a choice of fringe contours while keeping both pupils visible and the gaze on a specific object. If the rough suggests incompatible gaze directions, settle the target first. Check the return in the full scene.

Record key cues supplied in text as well as in the image. A match with a rough can also follow from the prompt. The return alone cannot show whether the model selected a candidate line or drew a new one.

After a figure revision, check the new guide against the current brief and any reused instructions. Remove superseded descriptions of proportions or expression. If the guide already conveys a trait at the desired strength, describe what should stay stable instead of asking for more emphasis. When both the figure and wording changed, report their combined effect.

| Pass | Give the model | Ask it to resolve | Keep under direct control |
| --- | --- | --- | --- |
| Model-Assisted Inking | Searching lines, optionally with colour cues | A clean line through competing marks | Landmarks, intentional breaks and where contours meet |
| Colour cleanup | A rough with simple local colours | Lines and colour boundaries together | Palette relationships, overlaps and the extent of shading |
| Lit layer | A colour rough and a shared lighting plan | Form, shadows and highlights within the layer | Framing, key light direction, depth and final emphasis |

Inking is the line-only case. A flat-colour return can be the final treatment or the basis for a lighting pass. Choose the smallest handoff that serves the picture. A whole image, one subject or a local region can each be a valid unit.

## Prepare layer guides

Keep A, B, C, the full unblurred mean and the selected Rough Mixer export. For each Stage 1 pass, the lead checks the derived guide against the selected full composition.

- Crop or mask the selected full-resolution guide to isolate the group. This preserves adjusted lighting and weights. Use a locally repaired copy if needed and retain the original.
- When the untouched mean was chosen and the roughs have separate layers, render the corresponding group from each rough in the shared frame on the same opaque background. Save their [unblurred equal-weight mean](ensemble-rough-sketching.md#blend-without-losing-the-originals). Check it in the full scene.

Include only permitted context needed for alignment. For example, keep the rider and bicycle together and show a faint road edge for tyre contact. Specify which context to omit from the return. Never include restricted pixels or derivatives in a remote pass. A mask cannot recover hidden background detail. Check exposed areas before accepting a move.

Save the exact input per pass. Record the source versions, group, crop origin and size, mask, scale, padding, context and repairs as applicable. Use that mapping to place the return in the original frame and check margins and contacts. Verify the mapping against the chosen guide. Substituting another drawing requires a [guide exception](../WORKFLOW.md#route-choices-and-exceptions).

### Clean up a supporting figure behind a fixed lead

Use this procedure for an independent drawing. For an agreed masked redraw or exploration on the lead, follow [the masked pass checks](compositing.md#check-a-masked-pass).

For [Refined Anime Compositing](../workflows/refined-anime-compositing.md), keep the lead cutout, its alpha, placement and layer order fixed. Draw the supporting figure in the same canvas coordinates on a separate layer. When the lead hides a shoulder, continue the shoulder behind the lead. Connect it to the arm and leave enough coverage for any agreed movement. The lead's silhouette determines what shows in the composite. Cutting that silhouette out of the drawing would leave a hole.

**Keep two views of one drawing.** Switch layer visibility in the same document. Each independent artist keeps the layers for their own pass.

| View | Visible content | Check |
| --- | --- | --- |
| Scene | Working background, supporting figure, fixed lead, and any agreed foreground parts in depth order | At delivery size, check who draws the eye, where the supporting figure looks and which contours meet. |
| Supporting figure alone | The same drawing with the lead, shared shadows and review marks hidden, on a common opaque ground | Check the hidden shoulder, margins and pose. Keep the frame origin and size. Disable automatic trimming and centring. |

**Derive the guide.** Follow the [layer procedure](#prepare-layer-guides) after verifying the selected full scene. For the untouched equal mean, average the three matching solo views without blur. This retains the covered drawing. For an adjusted mix, derive the visible area from the verified selection. A flattened scene cannot supply pixels behind the lead or disentangle blended hair edges. If necessary, test a local repair on a copy using the matching source layers. Check colour, light and registration with the lead restored. If the repair cannot preserve the selection, revisit the guide choice before submission. Rough Mixer binds settings to its original sources. Do not replay the scene settings against swapped solo images.

**Keep the frame.** Prefer a solo guide the size of the scene. Ask for the supporting figure alone in the same place, with the same crop and margins. Use transparency when available or isolate the returned figure before placement. Exclude the lead and alignment marks from the submitted image. Check sharing permission for the derived guide separately.

For a small subject that needs more pixels, record an explicit crop. With top-left origin `(x0, y0)`, uniform scale `s` and left and top padding `(px, py)`, a scene point `(x, y)` lands at `(u, v) = ((x − x0) × s + px, (y − y0) × s + py)`. Undo the padding and scale, then add the origin. For example, an eye at `(220, 180)` with origin `(100, 80)`, scale 2 and padding `(16, 8)` lands at `(256, 208)`. First round-trip the rough itself. Check the actual return dimensions and margins before applying the inverse.

**Distinguish a placement error from a changed drawing.** Compare the returned figure with its submitted guide, then toggle the rough and cleanup under the same lead. Use separated landmarks such as the visible eye, shoulder tip and wrist. Inspect the narrowest gap at full size and the whole at delivery size.

| Observation | Response |
| --- | --- |
| The rough itself shifts on round-trip. | Fix the crop, scaling or placement before using a model. |
| All landmarks move together in the return. | Check for changed padding or framing. Test one recorded correction on the new layer and recheck the whole. |
| The eye matches but the wrist misses its contact. | Correct the pose locally or revisit the guide. Moving the entire layer would lose the eye alignment. |
| A hand reaches across the lead. | Keep the hand attached to its figure during drawing and cleanup. Use linked back and front masks on the same returned layer for assembly. Check the wrist and receiving surface together. |

Restore shared shadows on their receiving surfaces after placement. Hiding the addition and its effects should recover the retained scene. A successful coordinate round-trip checks placement only. The model may still change the drawing.

## From rough to composite

1. **Compose first.** Draw the large shapes together at the intended aspect ratio. Establish the focal point, eye line or horizon, light direction and foreground order. Use the [sensitivity map](perceptual-sensitivity-map.md) to pick a relationship whose loss would change the picture. Test that relationship before polishing.
2. **Leave useful ambiguity.** Keep alternative strokes or soften a contour where the model may choose a line. Preserve enough structure to read the gesture. Block in flat colours where overlapping outlines make ownership unclear. If the rough cannot communicate a required contact, clarify it first.
3. **Choose layer boundaries.** Split elements that need independent placement or correction, such as a subject and the setting. Keep a grip and its handle together when their contact matters. If splitting is necessary, supply shared anchors or faint context, specify what to omit in the return and extend the lower colour beneath the overlap. Let the front layer define the visible edge.
4. **Brief each pass.** Supply the selected guide, intended impression, fixed relationships, allowed corrections and output treatment. Specify the frame or crop coordinates, margins and whether the background must be transparent. For multiple passes, share camera, light and palette cues. Use only inputs permitted for the chosen tool.
5. **Check the return against its guide.** First [judge the requested treatment](../WORKFLOW.md#visual-quality-first) in context. Align by the frame and compare silhouettes, expression, anatomy, contacts and negative space. Allow local corrections within the stated freedom. Reject a changed action or identity even if the finish is appealing. If a contact fails only in Stage 2, restore Stage 1. For a fault already present in Stage 1, [locate its source](../WORKFLOW.md#where-to-resume) and work on a copy. Follow the [retry and stopping rules](../WORKFLOW.md#when-to-stop-retrying) for the affected unit.
6. **Integrate layered work in DaC.** Save a plain composite before finishing. Set placement, scale, masks and stacking order explicitly. Inspect transparency over the actual background and a contrasting field. Correct gaps, halos and accidental tangencies before adjusting colour, focus or light. Keep important corrections independently switchable.
7. **Compare at delivery size.** Look at the whole first. If adjusted, compare the plain and adjusted versions at matching bounds. Check the high-risk junction in a [tight and wider crop](perceptual-sensitivity-map.md#inspect-and-correct-a-small-area), then return to the whole. If a softer background costs a necessary detail, reduce or localize the effect.

## Example handoff

A cyclist waits at a crossing. The bicycle and rider share a layer because both hands must meet the bars. The street can move independently. Mark the tyre contacts and vanishing point on the composition rough.

> Clean up the rider and bicycle from the supplied colour rough. Keep the side view, both tyre contacts, the backward glance and the hands resting on the grips. Resolve the loose jacket folds and stray contour lines. Return flat colours with fine ink on transparency, same frame and margins. Omit the street and ground shadow.

In the composite, align the tyres with the road and draw the contact shadows on a separate layer. Toggle the shadows to see whether they ground the wheels. If a hand misses the grip, repair the rider layer before judging the shadows.

## When to reconstruct a return

Judge the cleanup at delivery size and compare it with the submitted guide at matched bounds. Inspect brief-critical contacts and the surrounding shapes, and check the frame for clipped details. A reviewed raster can be the finished illustration. Use placement and masks for layered assemblies when needed. Use [Code Reconstruction](code-reconstruction.md#generated-outputs) when marks need to be editable or a redraw can solve a specific problem. Clear colour boundaries and separate shadow shapes can make a redraw easier. When a redraw exists, compare it with its cleanup at matched scale to locate any quality loss before choosing the deliverable.

## Handoff and evidence

Keep the rough, selected model outputs, final artwork, any editable composition and [study notes](../templates/study.md) together. In shared notes, record the backend, the intended visual constraints, any reused material, visible departures, direct edits and unresolved faults. Preserve private inputs and derivatives within their publication boundary.

State which layers contain generated pixels and which marks remain editable. An [SVG composite](media.md) can expose placement and masks while the linework inside a PNG remains raster. A successful composite supports a claim about integration. Independent anatomy construction, repeatability and human acceptance each need their own evidence.
