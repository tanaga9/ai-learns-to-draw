# Standard production workflow

[Choose a workflow by purpose](workflows/README.md) and a [style](styles/README.md) for the brief. This page covers shared decisions, [exceptions](#route-choices-and-exceptions) and [where to resume](#where-to-resume). Use the [visual feedback loop](DRAWING_AS_CODE.md#visual-feedback-loop) throughout.

[Workflow diagram](#standard-route) · [Stage references](#what-to-check-at-each-step) · [Visual review](#visual-quality-first) · [Working files](#working-files)

## From brief to delivery

### Who decides

The lead records the user's decision for the exact version and scope. Check [Project State](library/project_state/README.md#check-user-approval) before the relevant work, including delegation, submission and resumption. **Stop affected work on a failed gate.** Research and discussion can continue. Permission to share inputs is a separate decision.

| Decision | Scope and stopping point |
| --- | --- |
| Visual Development Board at 00 | [Use one editable board](techniques/visual-brief.md#identify-the-open-choices) to clarify an uncertain direction, combine references or let the user sketch. Also use it when requested or when planning 3D. Reuse the existing page for local edits. A settled 2D brief can proceed without a board. Opening a board does not initiate drawing. |
| Optional exploration at 00 | Use a [Concept Board](techniques/concept-board.md) for an open explanation or when the user explicitly requests composition sketches. Agree on limited 2D exploration and pass `concepts` before drawing. For explanations, record first readings separately from preference. Stop for a comparison-only study. For production, [bind the chosen sketch](library/project_state/README.md#explore-and-select-a-concept) to the full brief. Use existing 3D views or agree on a separate limited layout before building one. |
| Direction before 00a or 01 | Present one [Visual Brief](techniques/visual-brief.md#confirm-the-direction). A clear user instruction covering the combination counts. Otherwise wait for explicit agreement on the whole, including what the artist may decide. A provisional choice covers only its stated scope. Pass `direction` before 01. |
| [Early txt2img at 00a](#00a-early-txt2img) | Offer eligible Refined Anime work a text-only pass. Wait for the user's decision on the exact original and its use before taking a shortcut to 08 or 11. |
| 3DCG at 02 | [Choose the smallest useful layout](techniques/3d-reference.md#when-to-use-3d). Stay in 2D if the intended view, overlaps and supports are clear. Use 3D when the brief requires it or a consequential spatial question remains that 3D can resolve. Check `layout` before building. Even for one part, show the exact render and its scope and wait for explicit approval before preview, roughs or cleanup. |
| Return to the board at 02 | After explicit production render approval, [return to the same Visual Development Board](techniques/visual-brief.md#return-to-the-board-at-02) before any 02a preview or rough assignment. Show the render beside the original cues and guides. Settle design differences with the user and record what to keep, replace and leave open in the shared rough brief. |
| Shared rough brief at 03 | Both routes use [one brief](templates/rough-brief.md) before assignment. Carry forward the agreed 2D layout and any approved 3D evidence within its scope. Name the source for each feature, resolve remaining conflicts and leave local drawing choices to the artists. Reuse settled decisions without asking again. |
| Change limits at 03 | Separate fixed relationships, adaptations with limits, artist choices and exclusions. [Check them per pass](library/visual_review/structure.md#change-limits). If a design would force a change to an approved contact or framing, pause that change and revisit the responsible decision. |
| Structure before colour at 03 | The lead [checks each artist's separate structural rough](techniques/ensemble-rough-sketching.md#check-structure-before-colour) against the agreed layout. For 3D, use the [saved-camera guides and comparison](library/visual_review/structure.md). Resolve consequential uncertainty before colour. This is an internal review. |
| Rough Mixer at 04 | Once the three current production roughs are ready, the lead [opens Rough Mixer](library/rough_mixer/README.md#prepare-a-round). Let the user keep the equal mean, adjust the mix or delegate the choice. Wait for the choice before cleanup unless already settled or delegated. Saving a trial alone does not choose it. |
| Guide at 05 and returns at 07 | The lead reviews these. Ask for further approval only when the brief requires it or a choice reopens the agreed direction or setup. Keep human selection separate from the lead's judgment. |

**Boards.** For the Visual Development Board, including its Mood Board area, and for Concept and Finish Boards, follow the [editor order](techniques/visual-brief.md#editor-order-and-stop-condition). Try Obsidian Tldraw Bridge first, then tldraw Offline only if unavailable. If neither works, notify the user and stop at the current step. Never substitute another format or bypass the board. Offer [movable badges](techniques/visual-brief.md#selection-badges), read back the saved marks within their scope and leave unmarked options neutral. Record explicit agreement separately. A clear answer in chat suffices.

**Changes.** Pause affected work immediately on a material change. Preserve earlier versions and unaffected choices, update the brief, advance the direction revision and confirm the new combination. If only the chosen render changes within scope, reopen 02 alone. For a [user-adjusted Blender camera](techniques/3d-reference.md#user-adjusted-blender-camera), verify the saved active view. If missing or unsaved, wait for the user to save it. Never silently save, recover or revert. Selecting an angle leaves approval of the rendered crop open.

### Standard route

Use the [overview and step guide](workflows/diagrams/common.md) for actions, branches and completion criteria. The [goal map](workflows/diagrams/common.goals.svg) shows what can be judged independently and when to reopen it. Both come from the [common YAML](workflows/common.yaml). Keep the stage numbers in project records.

[Optional preview](#optional-3dcg-preview-before-roughs) · [Text-only study](#optional-text-only-comparison) · [Cleanup choices](#choosing-a-cleanup) · [Finish controls](#choose-parts-and-tune-the-finish)

![The shared production route from a visual brief through independent roughs, cleanup, review and delivery](workflows/diagrams/common.svg)

### Recommend a route at 00

Before confirming direction, name the fixed cues, allowed variation, delivery format and any unresolved spatial question. Consider what earlier work actually showed under comparable conditions. Propose the simplest route that meets those constraints and name a fallback. The [route adviser](library/workflow/README.md#route-advice) makes these reasons visible. The user decides the scope. Record it in the brief and pass the applicable [Project State gates](library/project_state/README.md#check-user-approval).

| What controls the choice? | Proposal | When to reconsider |
| --- | --- | --- |
| Required 3D or uncertain depth, support or contact | Plan the [smallest useful 3D check](techniques/3d-reference.md#when-to-use-3d) at 01–02 | Reopen a spatial question if the render cannot settle it |
| Local correction to an agreed image with settled layout | Resume at the affected step, usually [08](techniques/code-reconstruction.md) for changed forms | Replan if the change affects the composition |
| New Refined Anime work with freedom to interpret the frame and no compulsory image guide | Offer 00a if generation is allowed or permission remains to be discussed | Consider a scoped redraw for a local defect or 01 for tighter control |
| A required 2D guide, independent construction, a declined trial or other settled 2D work | Plan the 2D layout at 01–02 | Return to the board if 3D becomes necessary |

An exact likeness, pose or garment may require a visual guide even with free framing. For editable or vector work identify the marks to rebuild before proposing a raster trial. Respect existing approvals and [production defaults](#route-choices-and-exceptions) throughout.

### 00a Early txt2img

For [Refined Anime](styles/refined-anime/README.md#00a-early-txt2img), offer a small set of finished candidates when the Visual Brief is ready, after reading back the Visual Development Board where used. Include the offer in the direction decision. Skip to 01 for independent drawing, required 3D, exact spatial control, missing permission or a user who prefers the full route. A draft concept, limited exploration or permission to run a comparison cannot authorize 00a.

Pass [early-txt2img](library/project_state/README.md#00a-early-txt2img) before generating. Check permission for the model and destination separately. Use only the agreed text. Review and show all originals before asking the user to choose. Keep the originals and decisions local. A preference, an automated check and a saved shortlist leave the choice open.

| User decision | Next step |
| --- | --- |
| Accept a specific original as finished | Pass `early-delivery`. Skip 01–10. Check the unchanged image at 11 and deliver at 12 if all Musts and format requirements pass. |
| Redraw a specific original | Pass `early-redraw` for the selected version, change and protected details. Start at [08](techniques/code-reconstruction.md#redraw-from-00a), use 09–10 as needed, then review the revised whole and confirm it separately at 11–12. |
| Request more options or change direction | Repeat 00a within the agreed budget or return to 00 for a changed brief. Preserve prior versions. |
| Need more control or decline the candidates | Continue at 01 with the approved brief. Follow the usual 2D or 3D checks and independent rough route. Renew direction if the scope changes. |

Only the selected original can enter its approved branch. Keep 00a outputs out of the rough assignments, mean, mixer and MAC guides. Keep [comparison-only runs](#optional-text-only-comparison) separate throughout.

Choosing delivery or redraw closes 00a generation. If the user explicitly requests more candidates after that choice, record renewed permission under [direction](library/project_state/README.md#00a-early-txt2img) and prepare fresh requests. Resolve any unknown submission before proceeding.

### Optional 3DCG preview before roughs

After reviewing the approved render on the same board at 02, continue to 03 unless the user requests a preview or a quick test would guide the roughs. For example, will the hand still read against the coat once the model adds folds? Skip 02a if the project uses no blockout or the brief excludes model assistance.

At **02a**, [try a direct cleanup preview](techniques/3d-reference.md#direct-cleanup-preview) using only that render. Show the labelled result beside the approved view. Carry useful observations into the brief at 03. Keep the generated image separate from the three independent roughs, their mean and both production cleanup stages. If the proposed direction or setup changes substantially, [renew the relevant approval](#who-decides) before continuing.

### Optional text-only comparison

After direction approval or even after delivery, a user request or agreed study can authorize a [text-only comparison](techniques/model-assisted-cleanup.md#text-only-comparison). Check `comparison`, backend permission and sharing scope first. Submit no image. This branch ends in review only. Keep it out of rough assignments and production inputs. A failed cleanup never authorizes it.

### Choosing a cleanup

At 06–07, [explore candidates](techniques/model-assisted-cleanup.md#explore-stage-1-candidates) within the agreed limits. [Judge each whole picture](#visual-quality-first) before comparing with its guide. Show full candidates and flag lost Musts. Once two cleanups are comparable, open one [project gallery](techniques/model-assisted-cleanup.md#shortlist-with-the-user). Append later batches with stable IDs and known parent links. Validate returned marks before extending the set and keep approval separate.

For full-image cleanup, preserve one passing Stage 1 return intact before any edit or mix. If none passes, [locate the problem](#where-to-resume). Proceed directly to 11–12 only if the raster meets the brief and all [delivery requirements](#route-choices-and-exceptions), including format and editability.

When requested or when there is a specific improvement to test, an [optional Stage 2](techniques/model-assisted-cleanup.md#optional-finishing-pass) uses that intact image alone. Save separately, repeat 07 and keep Stage 1 if the gain is unclear or a required cue drifts.

### Optional comparisons after cleanup

Use existing results when they answer the question. For an authorized [different base model](techniques/model-assisted-cleanup.md#another-base-model), preserve A and run a separate 06–07 from the same guide for B. Judge each independently.

At 07–11, offer a [Finish Board](techniques/finish-board.md) for open choices. Use it when requested, following the [board rules](#who-decides). Preserve the Visual Development Board and its review snapshots. Record the selection and repeat affected checks through 11 after any change.

### Choose parts and tune the finish

[Define what the user needs to judge](techniques/production-planning.md#help-the-user-decide). Apply precise directions directly. For a requested mix at 09 offer [per-part choices](techniques/finish-board.md#choose-parts). For direct control or an open degree of adjustment at 10 offer [sliders](techniques/finish-board.md#tune-the-effect). Either can stand alone. Start with [Finish Studio](techniques/finish-board.md#reuse-the-adjustment-page) on a copy of the selected SVG or PNG. Add custom controls only for choices the shared tools cannot express. Verify that the chosen result can be reproduced.

At 11–12, [replay the selection](techniques/finish-board.md#apply-the-selection) on the matching revision. Recheck boundaries and the whole. Preserve the selected state separately. When the user ends refinement, export the selected result exactly, report remaining reservations and respect the [review status](#record-the-users-judgment).

### Reuse vector editing controls

Vector correction remains optional. On the next artwork that needs it, use the actual edit to decide which controls to share. Start with [Finish Studio](library/python-svg/drawing/STUDIO.md) and add only the reusable operations needed for that correction to the shared library. Keep subject-specific geometry and rendering in the artwork.

For example, let the user move a few control points to set the overall contour, then have the lead refine the details. Verify that the saved settings reproduce the adjusted shape on the same revision.

## Check parts and relationships throughout

Use [Hierarchical Goal Decomposition (HGD)](techniques/production-planning.md#hierarchical-goal-decomposition) within the existing steps. At 01–02, state the intended effect of the whole and identify any part or interaction that needs its own evidence. Add a reference or refine a tentative goal when the need becomes clear. Keep the original brief visible.

At 03–05, test relationships with rough neighbours in place. At 06–08, groups can progress separately through cleanup, evaluation and any reconstruction. Check each return in context. If redrawing, check the editable marks in the same context. Keep interacting forms together and follow the [guide and backend rules](#route-choices-and-exceptions) for each pass. At 09–11, revisit those relationships and judge the complete candidate independently.

## Visual quality first

At 00a, 07, 08 and 11, inspect the whole at delivery size before discussing style, method or comparisons. Place isolated work in a provisional assembly. Record what you are judging.

Keep [separate findings](library/visual_review/quality.md) for picture quality, fidelity to the brief, structure, style and editability. Cite visible evidence or an edit test. Mark inapplicable checks explicitly. Record user preference separately after the agent's judgment. Never average these findings. A beautiful image can miss a required gesture and an exact reconstruction can still be a weak picture.

Then judge **fidelity to the brief** separately. Describe what the subject, action or scene actually communicates. Check each [Must, Should and May](techniques/visual-brief.md#priorities-and-visible-evidence) against the agreed version, even if the first impression was strong. Trace the relationships that distinguish it from a plausible alternative. Record visible evidence for each Must, including exclusions. A failed Must blocks selection and an uncertain Must needs evidence or a draft label. State trade-offs on Should cues. Leave May choices free. Keep human selection distinct from both judgments.

- **07 · Cleanup.** Did the pass deliver the requested lines, flat colours or lighting while preserving the action, framing and essential relationships? A line pass can succeed while colour is still pending.
- **08 · Reconstruction.** Did the chosen forms retain their visual quality in context? Test the requested edits and check the required format.
- **11 · Finished illustration.** Does the picture stand on its own? Check composition, finish and the [purpose-specific evidence](workflows/README.md). For a communication task, separate the visible relationship, your predicted reading and any actual reader feedback. Apply this same test to any finished candidate at 07 or 08. A successful intermediate pass alone cannot establish final quality.

Record **pass**, **fail** or **uncertain**, the scope and the reviewer. On failure, [return to the earliest affected step](#where-to-resume). If uncertain, seek the missing evidence or present a draft. Assess style fit only after the candidate passes visual review. An unconvincing picture can fail even when the cause is unknown. Preserve human rejections without recasting them as style preferences.

At 10–11, distinguish [a successful edit from a better picture](PHILOSOPHY.md#what-counts-as-improvement). Restore a required cue if the change loses it. Stop refining when the brief is met and the picture passes review. If you cannot judge a consequential difference, preserve both versions and report the uncertainty.

When both a cleanup and a redraw exist, compare them at matching size and review brief-critical details in matching crops. Keep the stronger candidate that meets the delivery requirements and record the user's choice separately from the agent's judgment. Once the user selects a reviewed result that meets the brief, save that version and stop optional generation and redraw. A raster selection still needs delivery review. If an editable deliverable is required and the redraw falls short, report the quality gap and address it within that requirement.

### Review a correction

Apply this within the affected stage, including local edits. Before changing a consequential relationship, preserve the current render and the lead's finding. State the intended effect, what must survive and the test for undoing the edit.

**Trial during production.** When a required cue is ambiguous, a fault recurs or reviewers disagree, try an [independent critique](techniques/corrections.md#independent-critique) before giving the artist a diagnosis. Use only permitted reviewers and inputs. Capture an unbriefed first reading, then check the brief and any necessary detail. If independence is unavailable, record why and continue the usual checks. The lead verifies the observation and retains responsibility for review. No additional approval is created.

Follow the [resume rules](#where-to-resume) and preserve the original artist assignments. Compare the repair with the saved version at matching size. Record the target effect, protected cues, regressions and the whole, including failed or undone attempts, in a [local correction case](templates/study.md#correction-cases). Keep user decisions separate. [Stop](#when-to-stop-retrying) when further attempts lack a new test.

### Record the user's judgment

At selection and final review, keep the agent's original observation and verdict. For each consequential difference the user addresses, [record](templates/study.md#user-decisions) the version, the feature, what the user said and what to do next. The same picture can have several different outcomes.

| User judgment | Example | How to proceed |
| --- | --- | --- |
| **Accepted variation** | The brief calls for a relaxed grip. The user says two fingers on the handle convey it well enough. | Record what satisfied the intent in this view. Keep the variation within that scope. |
| **Known defect left in place** | The user notices an extra button but decides against fixing it. | Preserve the chosen version and report the defect. Skip that repair unless the user reopens it. |
| **End of refinement** | The user could keep adjusting the light but calls this version finished. | Save the current settings and stop optional edits. The user may still see room for improvement. |

Apply these distinctions only where the user's words support them. A choice of the whole image tells us little about unmentioned details. Preserve earlier feedback and leave unstated reasons open. Do not turn a local decision into a preference for future work.

Respect a request to stop. A known failure or an unchecked requirement keeps its review status. If a Must remains unmet, retain the selected version as a [draft](#when-to-stop-retrying) and record the user's decision to end work separately. A material change to the brief follows [Who decides](#who-decides).

## Carry the style through production

Keep the intended impression and its visible cues in the brief across roughs, cleanup, reconstruction and assembly. Check the combined result in context. For [Refined Anime](styles/refined-anime/README.md#workflow), apply the style checks alongside the figure workflow under the same approvals. Leave open camera choices for 02. If the user requests [composition sketches](styles/refined-anime/README.md#optional-composition-sketches-at-00), share the selected version with the 3D artist and all three rough artists. Preserve the existing direction for local edits.

## What to check at each step

Use the [generated guide](workflows/diagrams/common.md) to decide when to move on. These references cover the practical checks, including optional work within a grouped stage.

| Stage | Practical checks and instructions |
| --- | --- |
| 00 | [Priorities, exclusions and visible tests](techniques/visual-brief.md#priorities-and-visible-evidence) · [Exploration and approval limits](#who-decides) |
| 00a | [Early txt2img](#00a-early-txt2img) for eligible Refined Anime briefs. Verify the exact candidate and purpose. |
| 01 | [Plan](templates/drawing-plan.md) for the viewer, delivery size, format and reference limits. Check [production, evaluation and correction](CAPABILITIES.md#production-evaluation-and-correction) separately. Consult comparable repairs. Test the [most consequential uncertainty](techniques/perceptual-sensitivity-map.md) early and name a fallback. |
| 02 | Check the silhouette and action at thumbnail size, perspective, contact, value groups, [lighting](library/mannequin/scene-builder.md#lighting-guides) and layer order. When using 3D, obtain render approval and [revisit the board](techniques/visual-brief.md#return-to-the-board-at-02) before roughs. |
| 02a | [Optional preview](#optional-3dcg-preview-before-roughs) after the board review. Check permissions, crop, pose, contacts and light before 03. |
| 03 | [Plan independent passes](techniques/production-planning.md#starting-from-scratch) with one [rough brief](templates/rough-brief.md). Share the layout, anchors, design and shadow requirements. Flag stand-ins. Check each structure at full frame and at critical contacts before colour. Compare again after design and lighting, including grayscale. |
| 04 | [Open Rough Mixer](techniques/ensemble-rough-sketching.md#choose-a-mix) with the three registered passes. Compare the equal mean with the chosen mix. Check [identity](techniques/figure-drawing.md#check-the-design-across-passes), doubled shadows, lost contacts and shared errors. |
| 05 | Verify the selected PNG, [cleanup groups](techniques/model-assisted-cleanup.md#prepare-layer-guides), essential relationships and allowed redraws. Check visible Musts, crop and backend dimensions. Preserve the chosen lighting and exclude separate 3D construction passes. |
| 06 | Set [delegation limits and fallback](techniques/specialist-model-delegation.md). For a mixer round, [verify the chosen PNG](library/rough_mixer/README.md#verify-before-cleanup) against the current roughs and selection. Check the [actual guide, frame and permissions](techniques/model-assisted-cleanup.md#check-an-img2img-pass) before every submission. Save inputs and returns. |
| 07 | [Review the return](#choosing-a-cleanup) in context and against its own guide at matched bounds. Check anatomy, contacts, surrounding forms, perspective, crop and [shadows](techniques/materials-and-lighting.md#from-layout-to-cleanup). |
| 08 | For [reconstruction](techniques/code-reconstruction.md#generated-outputs), [reuse vector editing controls](#reuse-vector-editing-controls) where needed. Test and undo a local edit. Render rebuilt marks without the source. Disclose retained raster. |
| 09 | For [assembly](techniques/finish-board.md#assemble-in-one-svg), save the first composite. Toggle contributions and check boundaries, scale, occlusion, light and shadows. |
| 10 | For [refinement](#choose-parts-and-tune-the-finish), change one treatment at a time. [Review corrections](#review-a-correction) against the goal from 01. Test slider limits, reset and selected values. |
| 11 | [Review](#visual-quality-first) at delivery size, thumbnail size, native resolution and in [sensitive crops](techniques/perceptual-sensitivity-map.md#inspect-and-correct-a-small-area). Report unresolved defects and unverified judgments. |
| 12 | Reopen exports and check size, appearance, editability, provenance and permissions, including hidden content. Check [case references](library/project_state/production-log.md#correction-cases) locally. Keep restricted sources separate. Record [evidence and limits](CAPABILITIES.md#evidence-for-assisted-work) in the [notes](templates/study.md). |

## Route choices and exceptions

- **Original illustration.** Unless the user selects an [early original for delivery or redraw](#00a-early-txt2img), follow the full route. For [work from scratch](techniques/production-planning.md#starting-from-scratch), select one composition and assign three independent roughs to three isolated subagents. Preserve the originals and their unblurred equal-weight [ERS mean](techniques/ensemble-rough-sketching.md#blend-without-losing-the-originals). Compare all four at matching scale. Use Model-Assisted Cleanup (MAC) and visual review by default.
- **Rough revisions.** Each subagent owns [revisions to its rough](techniques/ensemble-rough-sketching.md#revise-the-independent-passes), including small adjustments. Return a shared change to all three artists and a local defect to the affected artist. The lead coordinates feedback, preserves each round and repeats 04–05 with the current three passes. Keep lead edits separate from the independent set.
- **Rough Mixer.** [Open the mixer at 04](techniques/ensemble-rough-sketching.md#choose-a-mix) for each complete set, including after revisions. Preserve the three sources and their unblurred equal mean. Keep the page, settings and full-size exports local to that round. The mean is the starting view. An intentional change of weights or lighting is a normal guide choice.
- **Stage 1 guide.** At 05 compare the selected full-size PNG with the mean and each rough. Use the reviewed selection as the actual Stage 1 MAC input, including for ImageGen. When the user or backend requires a smaller frame, [fit and verify a smaller guide](library/rough_mixer/README.md#fit-a-smaller-cleanup-frame) from the full-size selection. Record the actual input separately. If the blend obscures a required relationship, preserve it and test a local repair on a copy. Record the exact version used. For separate passes, [prepare layer guides](techniques/model-assisted-cleanup.md#prepare-layer-guides) from that selection. Use an unrelated guide only if repair still leaves a brief-critical problem or the brief restricts the guide. Record the problem or restriction and the actual input. For [Stage 2](#choosing-a-cleanup), the selected Stage 1 output remains the guide.

- **Cleanup backend.** At 01, plan for ImageGen unless Forge Neo is explicitly selected for local img2img. Before 06, follow the [backend selection rules](techniques/model-assisted-cleanup.md#cleanup-backends). Use the [shared client](library/forge_neo/README.md) for Forge Neo. It is unsupported without a usable `private/forge-neo/PROFILE.md`. Preserve the guide and report an unavailable selection. Never switch backends or sharing scope silently.

- **Direct DaC.** Reserve a full direct pass for an explicit request, a controlled comparison or an exercise that excludes model help. Record the reason. Direct edits, construction aids and supporting marks remain available throughout.
- **Raster delivery.** With either backend, a reviewed cleanup can go directly to 11–12 if it meets the brief and the requested delivery format and editing needs. Local raster refinements or a mixed-media assembly are also available when they serve the brief. Keep the original cleanup and state which pixels come from generation.
- **Editable delivery.** Use [Code Reconstruction (CR)](techniques/code-reconstruction.md) for the marks that need individual control. When the deliverable must be entirely vector, reconstruct every adopted raster region, including backgrounds and effects. Keep the reviewed raster as a quality reference.
- **Standalone experiment.** A test limited to evaluating the raster may stop at 07. Save the evidence and limits. If the work resumes, choose a route based on the next deliverable.
- **Existing work or constrained study.** For a local correction, enter at the affected step and preserve the rest. For a supplied reference, start with the relevant structure checks. Respect restrictions on reference use, delegation and independent drawing. Record any skipped rough or blend and the reason.

## When to reconsider the default

As of December 2026, plan to use MAC as the default cleanup route through at least the end of 2029. This is a working estimate for this project. No date predicts when direct drawing will be reliable.

If an agent sees credible improvement during planning, read the current date from a clock and record it. From **2030-01-01** onward, the agent may propose a targeted change using the [capability review](CAPABILITIES.md#reviewing-direct-dac). If the date is unavailable or the evidence is weak, continue with the default. The date and agent confidence alone never change the workflow. Keep this route until the user approves a revision.

## Where to resume

Find the earliest version that introduced the problem. Return to that step, preserve unaffected work and repeat the affected checks through delivery. Keep the original and revised views at matching scale. When returning to 02, check whether the change requires [renewed user approval](#from-brief-to-delivery).

| What failed? | Resume at | First action |
| --- | --- | --- |
| The chosen direction is unclear or has changed substantially | 00 | Revisit the affected choices with the user. Preserve unrelated decisions. |
| Readers see the objects but miss the idea or infer an impossible action | 00 or the first lost cue | Compare the chosen concept with its first reading and intended context. Reopen the mechanism if already unclear there. Otherwise repair the first version that lost it. |
| A 00a candidate misses a requirement | 00a, 00 or 01 | Offer a scoped redraw only for a specific repair. Revisit the brief for a changed premise, or plan the required layout. No automatic fallback to another backend. |
| The picture fails as a whole | 05, 07, 08 or 11 | Compare the guide, cleanup, redraw and assembly to locate the first failure. If unclear, record the rejection and test one suspected cause. |
| A convincing picture depicts a different action, structure or effect | First affected step | Identify the failed Must and trace its visible evidence back through the versions. Restore the last sound relationship and recheck the whole. If only a text-only comparison fails, record the result there. |
| The concept or intended impression changes | 00 | Update the Visual Brief and revisit the Visual Development Board for any open visual decisions. Preserve unaffected cues. |
| Composition, camera or pose | 02 | Recheck the 2D layout. Use 3D only as needed for the affected structure. Renew approval for a changed production render. |
| A disputed proportion or contact already appears in the mannequin | 02 | Correct the form or replace the figure in a copy of the selected setup. Compare both views and obtain approval of the revised render. Remove superseded cues from later instructions. |
| The board review reveals a conflict | 00 or 02 | Reopen 00 for a changed direction or 02 for a changed layout. Repeat the board review after renewed render approval. Keep in-scope design refinements in the rough brief. |
| Only the 3DCG preview loses a cue | 02a → 03 | Keep the approved setup. Describe the lost cue in the rough brief. If the render itself is at fault, revisit 02. |
| A support, overlap or attachment breaks | 03 | Locate the first change against the layout, checked structure and colour pass. Return it to its artist. Recheck affected evidence before mixing. Reopen 02 if the approved layout itself must change. |
| The roughs lack useful alternatives | 03 | Clarify anchors and reopen the disputed choice for independent passes. |
| Expression, gaze, hair, clothing or contours need drawing changes in the roughs | 03 → 04–05 | Update the affected cues and return each source to its artist. Reopen Rough Mixer with the current three. Reopen direction or layout first if affected. |
| Only the rough weights, exposure or lighting effects change | 04 → 05 | Reuse the same three passes in Rough Mixer. Review the chosen image before cleanup. |
| Misregistration, an incorrect baseline or a stale mix | 04 | Check the three input versions, frame and equal mean. Reopen the current mixer. Recheck the chosen weights, lighting and full export at 05. |
| Anatomy or contact already fails in the guide | 05 | Check the landmarks and supporting structure against permitted evidence. |
| An img2img pass ignores or crops the guide | 06 | [Check the actual input](techniques/model-assisted-cleanup.md#check-an-img2img-pass), resize mode and frame before tuning the prompt. |
| Cleanup loses a cue or introduces a line or paint defect | 06 | Keep the sound guide. Adjust the MAC instructions or [test lower strength](techniques/model-assisted-cleanup.md#explore-stage-1-candidates) with a matched seed. Recheck the whole picture and the cue at 07. |
| Stage 2 changes a required cue or adds no visible benefit | 07 | Restore the intact Stage 1 image. If the fault was already present there, trace it back to the guide or first cleanup. |
| A contour aligns but the expression changes in the redraw | 08 | [Compare edge softness](techniques/code-reconstruction.md#preserve-edge-softness) and visible stroke length at matched scale. Keep confirmed landmarks fixed. |
| The redraw loses a feature or depends on a raster where editable marks are required | 08 | Compare the isolated marks with the source and rebuild missing forms. When the raster already meets the brief and file requirements, it remains a delivery candidate. |
| The user wants another treatment or a different mix | 07 or 09 | Compare existing options first. Return to 06 for an agreed alternative, 08 for editable marks or 09 for a local swap. Repeat 11 on the result. |
| A seam, overlap or contact fails only after assembly | 09 | Inspect stacking order, masks and edge ownership. |
| The parts match their targets but the interaction reads incorrectly | First affected step | Compare the pair across layout, guide, cleanup, redraw and assembly. Revisit the choice of target if needed. Recheck the interaction and the full scene. |
| The intended impression is lost | 00, 01, 05, 06, 08 or 10 | Clarify an unclear brief at 00. Otherwise compare guide, cleanup, redraw and finish to locate the first change in expression or emphasis. |
| The edit meets the criterion but viewers repeatedly reject the result | 01 | Revisit the criterion against the original brief and feedback. Keep the rejected examples. [Test the revised criterion](CAPABILITIES.md#testing-a-review-criterion) on new work before relying on it. |
| A local finish adjustment is needed in a completed image | 10 | Use [Finish Studio](library/python-svg/drawing/STUDIO.md) to isolate the change in line weight, colour or light. Compare the whole before and after. |
| The export alone differs from the reviewed picture | 12 | Check bounds, fonts, dependencies and renderer settings. Recheck the exported image at 11. |

### When to stop retrying

If a submission may still be pending, [reconcile its outcome](techniques/model-assisted-cleanup.md#check-an-img2img-pass) before considering another. For a known failure, check the actual input and name a plausible cause, one change and the visible improvement to test. Compare the result with the prior version. Keep accepted work intact.

For both self-critique and independent critique, [consider a structural change](techniques/corrections.md#when-the-same-fault-returns) as soon as the same fault is verified again after an attempted repair. Record why you would change the underlying relationship, try a local repair or stop. Keep essential contacts together. Seek user agreement before changing the agreed composition or pose.

Stop when the retry budget runs out or there is no new hypothesis or evidence to test. If the requirement remains unmet, preserve the best available draft and report the defect, attempts and what would enable further work.

## Working files

When the user wants a process history or material for a later article, [enable the local production log](library/project_state/production-log.md) at project setup. Check the asset history and reviewer decisions at each handoff. Sync after work outside the integrated tools. Keep raw logs and working notes local and outside Git.

By default, the dedicated publishing repository owns article drafts, revisions, previews and publication. A request to collect material for a later article ends with local notes and assets here. Follow the [article handoff](library/project_state/production-log.md#article-handoff) only on explicit instruction. A commit or push request for this repository excludes logs and work in other repositories.

Choose the project folder before saving board material at 00 or running scripts. Keep a permitted snapshot and the Visual Brief with the project. For a bridge note, keep its editable vault location in local notes. At 12, check the saved paths and links. Use `studies/` for experiments and `artworks/` for independent work. For [private work](#private-workspace), place the example below under `private/`. Create folders only when used.

```text
artworks/<title>/
├── visual-brief.md  # When recording a board decision
├── plan.md
├── rough/       # A, B, C, equal mean, mixer rounds and selected Stage 1 guide
├── cleanup/     # Stage 1 originals, optional Stage 2 and comparisons
├── src/         # Optional production scripts
├── artwork.svg  # When an editable SVG is part of delivery
├── artwork.png
└── README.md    # Decisions, comparisons, credits and limits
```

For raster delivery, save the selected PNG or WebP as the artwork. For SVG work, the saved SVG includes final hand edits. A production script is optional and may not reproduce them. For Canvas experiments, save a representative frame. For public projects, keep temporary renders in `scratch/` and extra exports in `exports/`.

### Private workspace

Read `private/AGENTS.md` for local rules and `private/README.md` for the project index when available. Both are Git-ignored. On a fresh checkout, use the same layout and create directories as needed.

Reserve the root of `private/` for those two files and six categories. Use `artworks/<title>/` for pictures, `studies/<question>/` for standalone experiments, `references/` for originals, `publishing/` for local source notes, diagram sources and archives, `notes/` for general notes and `forge-neo/` for local backend configuration. Keep `private/forge-neo/PROFILE.md` at its [designated location](techniques/model-assisted-cleanup.md#forge-neo-profile).

Keep versions, comparisons, temporary renders and exports inside the owning project. Give each contributor an explicit output path. Update the local index when a project is added or moved. Share only cleared files.
