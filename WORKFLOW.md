# Standard production workflow

Use this sequence to take an original illustration from a brief to a finished image and, when needed, an editable original. [Drawing as Code](DRAWING_AS_CODE.md) describes the practice. This guide sets out what to produce, what to check and [where to resume after a failed check](#where-to-resume).

**First ask whether the picture holds up on its own.** Inspect each candidate at delivery size before considering style or comparing versions. A better alternative can still fail. [Review visual quality first](#visual-quality-first).

**Default production route: Model-Assisted Cleanup (MAC) and visual review.** Use the reviewed guide for [cleanup](techniques/model-assisted-cleanup.md#cleanup-backends) with ImageGen by default or Forge Neo when selected. A reviewed raster can be the finished artwork. Use [Code Reconstruction (CR)](techniques/code-reconstruction.md) when editable marks are required or when a redraw serves a specific visual goal. [Direct DaC has a narrower role](#route-choices-and-exceptions).

**Default art direction: [Refined Anime](styles/refined-anime/README.md).** Aim for a cool, stylish first impression with understated charm. Follow a different direction when the brief specifies one. Preserve the existing style in local edits. A technique study can isolate its question without adopting a full art direction.

**Default subject and priorities.** Assume the main subject is a person. Apply the [figure illustration priorities](techniques/visual-brief.md#priorities-and-visible-evidence) throughout production unless the brief specifies otherwise. For a landscape without a figure, define the scene's essential relationships at 00.

- **Must** — Preserve the figure in this order of importance **face → sound anatomy → hair → clothing**.
- **Should** — Keep the agreed colour palette.
- **May** — Vary incidental background details.

## From brief to delivery

Start at **00 · [Visual Brief & Mood Board](techniques/visual-brief.md)**. Identify fixed choices and the desired impression. When key visual choices are open or the user requests a board, use [Reference Board](library/reference_board/README.md) to gather permitted images, compare combinations in tldraw and record the [agreed direction](templates/visual-brief.md). Try [Obsidian Tldraw Bridge](https://github.com/tanaga9/obsidian-tldraw-bridge) first, then tldraw Offline only if unavailable. **If neither is usable, notify the user and stop at 00.** No substitute board or bypass.

A concrete brief can establish the direction directly. When no board was requested, an agreed direction, local edit or restricted study may make one unnecessary. If the direction is unclear, propose a specific subject, composition and mood and wait for explicit agreement before production. Silence does not count. Reopen affected choices if direction changes substantially. No production blockout, roughs, drawing assignments or model submissions before agreement.

If the brief calls for a recognizable real-world pose or technique and leaves the exact choice open, research a few permitted visual references. Show the candidates with their sources and the differences that affect the picture. Confirm the pose and any important contact or variation with the user before building it in 3D. At 00, use existing views or obtain explicit agreement on a limited 3D exploration before creating comparison views. These do not replace the approval at 02.

Recommend a [3DCG blockout](techniques/3d-reference.md) at 02 for new illustrations, especially when camera, pose, contact or lighting affects the brief. It is optional unless the brief requires it. Once the first blockout is ready for selection, show the user the intended delivery-camera render and explain the choices it establishes. Include a second view when it helps judge a key relationship. Wait for explicit approval of that render before any cleanup preview, rough work or production cleanup. If feedback calls for a substantial change to the approved setup, show the revised render and obtain approval before resuming.

If the user [adjusts the camera in Blender](techniques/3d-reference.md#user-adjusted-blender-camera), verify the saved view at 02. If the edit is unsaved or missing, ask the user to save and pause before rendering. Preserve the selected perspective and check the entire frame for clipped features. Show any reframing as a separate option for approval.

For new 3D figures, use a project copy of the [standard mannequin](techniques/3d-reference.md#start-from-the-standard-mannequin) when it fits the brief. On resume, use the saved project scene. [Identify what the mannequin establishes](techniques/3d-reference.md#decide-what-the-figure-establishes). Distinguish fixed structure and contacts from provisional contours. If the user flags a shape, revisit it before carrying the guide forward. Record what changed or what the user explicitly left to drawing. Recheck that area in the rough mean and the cleanup.

### Who decides

At 00 and 07–11, offer [selection badges](techniques/visual-brief.md#selection-badges) on editable boards. Read back the marked cues and any open decisions from the saved revision. Keep the user's explicit agreement separate from the agent's interpretation. A clear answer in chat is enough.

For each new illustration, [summarize the direction](techniques/visual-brief.md#confirm-the-direction) in one message. Confirm the consequential choices together and leave minor details to the artist. An explicit instruction covering the whole direction suffices. A provisional choice of one element covers only that element. Record the actual user decision and run [Project State's approval gate](library/project_state/README.md#check-user-approval) before 01 and before each affected production step, including on resume. A failed check stops production. Research and discussion can continue.

If the user changes a key condition, pause affected work immediately. Preserve earlier versions, revise the brief and reopen the direction decision. Confirm the revised combination before continuing. If only the chosen camera render changes within the agreed scope, reopen 02 alone.

The lead checks the guide at 05 and judges each return at 07. These checks need no additional user approval unless the brief requires it or a choice reopens the agreed direction or setup. Permission to share inputs is a separate check. Record the lead's final assessment and any user selection separately.

When the user needs to see the options to decide, [make a comparison or an adjustable preview the intermediate goal](techniques/production-planning.md#help-the-user-decide). Verify that the user can judge the intended difference and recover the chosen result. Keep delegated choices with the lead.

### Standard route

Read the diagram from top to bottom. The three roughs are parallel attempts. At 05, confirm the cleanup groups and which relationships must remain intact. The dotted branch shows a separate comparison using the agreed brief. It can run later and ends in a review only.

```mermaid
flowchart TB
    start([Start]) --> intent["00 · Visual Brief<br/>Identify open choices"]
    intent --> needBoard{"Mood Board needed?"}
    needBoard -->|Yes| bridge{"Obsidian Tldraw Bridge<br/>available?"}
    bridge -->|No| offline{"tldraw Offline<br/>available?"}
    offline -->|No| stopBoard([Notify user and stop])
    bridge -->|Yes| gather["Find permitted images<br/>with Reference Board"]
    offline -->|Yes| gather
    gather --> mood["Compare combinations<br/>in tldraw with the user"]
    mood --> direction["Summarize the proposed direction"]
    needBoard -->|No| direction
    direction --> agreed{"User agreed to the<br/>current combination?"}
    agreed -->|No| pauseBrief([Pause and clarify the brief])
    agreed -->|Yes| accepted["Record agreement and check the gate"]
    accepted -. Optional comparison .-> textOnly["txt2img from the brief<br/>No image input"]
    textOnly --> assessText["Review against the brief<br/>Keep separate from production"]
    accepted --> plan["01 · Plan the illustration"]
    plan --> layout["02 · Set the camera and composition"]
    layout --> route{"Using a 3DCG blockout?"}
    route -->|Yes| layoutReview{"User approved the<br/>chosen render?"}
    route -->|No| brief["03 · Share the brief and anchors"]
    layoutReview -->|No| pauseLayout([Pause for layout review])
    layoutReview -->|Yes| needPreview{"Try a cleanup preview<br/>before roughs?"}
    needPreview -->|No| brief
    needPreview -->|Yes| preview["02a · Preview cleanup<br/>from the approved 3D render"]
    preview --> previewCheck["Compare with the render<br/>Record cues for the roughs"]
    previewCheck --> brief
    brief --> a["Subagent 1<br/>Rough A"]
    brief --> b["Subagent 2<br/>Rough B"]
    brief --> c["Subagent 3<br/>Rough C"]
    a --> blend["04 · ERS<br/>Blend the three roughs equally"]
    b --> blend
    c --> blend
    blend --> inspect["05 · Check and prepare the mean guide"]
    inspect --> model["06 · MAC · Stage 1<br/>ImageGen (default)<br/>or Forge Neo"]
    model --> judge["07 · Check the cleanup"]
    judge --> compare{"Explore another<br/>base model?"}
    compare -->|Yes| variant["06–07 · Same guide<br/>Review each result"]
    compare -->|No| select["Keep the chosen Stage 1<br/>image intact"]
    variant --> select
    select --> polish{"Try a finishing pass?"}
    polish -->|No| output{"Use an editable redraw?"}
    polish -->|Yes| second["06 · Stage 2<br/>Use Stage 1 alone<br/>Preserve it closely"]
    second --> decide["07 · Compare whole images<br/>Choose Stage 1 or 2"]
    decide --> output
    output -->|Yes| redraw["08 · CR<br/>Redraw the chosen forms"]
    output -->|No| raster["Keep the reviewed cleanup raster"]
    redraw --> layered{"Multiple layers?"}
    raster --> layered
    layered -->|Yes| assemble["09 · Assemble the layers<br/>Offer per-part choices for a mix"]
    layered -->|No| refine{"Needs refinement?"}
    assemble --> refine
    refine -->|Yes| finish["10 · Refine line, colour and light<br/>Offer sliders for open settings"]
    refine -->|No| review["11 · Judge the whole, then<br/>check the Visual Brief"]
    finish --> review
    review --> consult{"Use a Finish Board?"}
    consult -->|Yes| choose["Choose with the user<br/>Recheck the selected image"]
    consult -->|No| save["12 · Export and record decisions"]
    choose --> save
    save --> done([Finish])

    classDef terminal fill:#334155,stroke:#1e293b,color:#fff
    classDef lead fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef sub fill:#dbeafe,stroke:#3b82f6,color:#172554
    classDef modelStep fill:#ffedd5,stroke:#f97316,color:#431407
    classDef cr fill:#f3e8ff,stroke:#9333ea,stroke-width:3px,color:#3b0764
    classDef check fill:#fef9c3,stroke:#ca8a04,color:#713f12
    class start,done,stopBoard,pauseBrief,pauseLayout terminal
    class intent,gather,mood,direction,accepted,plan,layout,brief,blend,select,raster,assemble,finish,save lead
    class a,b,c sub
    class preview,model,variant,second,textOnly modelStep
    class assessText,agreed check
    class redraw cr
    class needBoard,bridge,offline,route,layoutReview,needPreview,previewCheck,inspect,judge,compare,polish,decide,output,layered,refine,review,consult,choose check
```

Green marks the lead's drawing and coordination, blue the independent proposals and orange the specialist pass. Purple marks reconstruction. Yellow marks review. Inspect each render throughout the process.

### Optional 3DCG preview before roughs

After the user approves the production camera render at 02, go straight to 03 unless the user requests a preview or a quick test would guide the roughs. For example, will the hand still read against the coat once the model adds folds? Skip 02a if the project uses no blockout or the brief excludes model assistance.

At **02a**, [try a direct cleanup preview](techniques/3d-reference.md#direct-cleanup-preview) using only that render. Show the labelled result beside the approved view. Carry useful observations into the brief at 03. Keep the generated image separate from the three independent roughs, their mean and both production cleanup stages. If the proposed direction or setup changes substantially, [renew the relevant approval](#who-decides) before continuing.

### Optional text-only comparison

When the user requests it or an agreed study calls for it, test how much of the brief a model can express through text alone. Use the [same priorities](techniques/visual-brief.md#priorities-and-visible-evidence), subject, frame dimensions and review criteria. Pick a question and a trial budget before generating. Use an existing result if it answers the question. A finished project can be compared without reopening production.

- **Matched settings.** Pair each text-only run with a named production pass. Reuse the checkpoint, modules, adapters, triggers, positive and negative prompts, seed and sampling settings where supported. Record mismatches and unknowns. Image guidance and denoising strength do not carry over. A common seed cannot guarantee a common composition.
- **Exploration.** Adapt the wording or seeds to target a missing relationship. Record what changed and why. Keep all outcomes, including failures. Report how the closest example was selected. Keep this set separate from the matched pairs.

Use only an explicitly authorised backend and sharing scope. For Forge Neo, follow the [profile rules](techniques/model-assisted-cleanup.md#forge-neo-profile) and [text-only instructions](library/forge_neo/README.md#text-only-comparisons). Submit no image, mask, spatial control or second pass. Distinguish the roles of permitted adapters and clarify consequential ambiguity before preparing requests. Never fall back to txt2img after a failed cleanup.

Prefer to run after the independent roughs are saved. Keep prompts derived from outputs, generated pixels and findings out of the rough assignments. These images never feed the mean, cleanup, finishing or composite. Judge each independently, then compare the full frames at equal scale. Use matching crops only for aligned landmarks. Record the limits of comparing a single generation with a selected or polished result. A failure here leaves the approved production path intact.

### Choosing a cleanup

At 06–07, give cleanup room to redraw weak marks in an agent rough. Preserving the rough closely can carry forward faults the agent missed. For Forge Neo, start [Stage 1](techniques/model-assisted-cleanup.md#explore-stage-1-candidates) at the selected model's configured rough strength. When exploring candidates, try several seeds on the same reviewed guide first. If a required relationship drifts, compare a lower strength using the same seeds. Respect any requested settings or limit on returns.

Judge each whole picture at delivery size before checking the guide. Record quality, fidelity and style separately. Show the user the full candidates and flag any lost Musts. A count of preserved details cannot rank the illustrations. Stop when the choice is settled.

At 07, offer the [interactive candidate viewer](library/visual_review/README.md#compare-cleanup-candidates) when the user wants to compare returns or a batch is hard to review on a single sheet. Use one stage and guide per set. Give each candidate a stable ID and prepare matched views of the critical details. [Check the returned marks](techniques/model-assisted-cleanup.md#shortlist-with-the-user) before acting. A requested Finish Board still follows the tldraw procedure.

**Keep Stage 1 intact.** For full-image cleanup, choose one passing return and keep the entire frame as generated. Save the original before any editing, masking or mixing. If it meets the brief and delivery requirements, take it straight to 11–12. If none passes, [locate the problem](#where-to-resume) before selecting a finish.

**Stage 2 is optional.** When the user requests further polish or a specific improvement is worth testing, run a [finishing pass](techniques/model-assisted-cleanup.md#optional-finishing-pass) using only the selected Stage 1 image. Preserve its composition and treatment closely. Save a separate candidate, repeat 07 and compare both whole images. Keep Stage 1 if the gain is unclear or a required cue drifts. A request for a regional mix takes the separate assembly route at 09.

### Optional comparisons after cleanup

At 07 or in response to later feedback, [try another base model](techniques/model-assisted-cleanup.md#another-base-model) when there is a specific question and the route is authorized. Keep A, run a separate 06–07 from the same guide for B and judge each independently. A new generation is unnecessary when existing versions answer the question.

At 07–11, use a [Finish Board](techniques/finish-board.md) when requested or helpful. Follow the [tldraw priority and stop rule](techniques/visual-brief.md#editor-order-and-stop-condition) at the current step. Show whole candidates, matched details and any working mix. Keep the original Mood Board available for comparison after standalone review. Record the user's selection. If it changes the work, repeat the affected steps and final review before export. These options leave direct raster delivery available.

### Choose parts and tune the finish

At 07–10, [decide what to keep](techniques/finish-board.md#decide-what-to-keep) from each candidate. Use a whole image, take a registered region, rebuild a treatment on the selected forms or leave the candidate unused. A lighting idea can survive a change in pose. Record reference use separately from reused pixels or geometry.

At **09**, offer [per-part choices](techniques/finish-board.md#choose-parts) when the user wants a mix. At **10**, offer [sliders](techniques/finish-board.md#tune-the-effect) when the user wants direct control or the remaining question is a matter of degree. Either can be useful alone. Use the [local SVG controls](library/python-svg/drawing/README.md#interactive-finish-controls) for immediate feedback on the working master. A requested board still requires tldraw. A precise direction in chat is enough to make the edit directly.

For interactive refinement at **09–10**, start with [Finish Studio](library/python-svg/drawing/STUDIO.md) on a copy of the selected SVG or PNG. Reuse existing masks and paint groups. Compare named versions at matching scale, adjust color and texture, and use a local mask or review pin where needed. Add artwork-specific controls only for decisions the common tools cannot express.

At **11–12**, [replay the user's choices](techniques/finish-board.md#apply-the-selection) on the matching revision. Recheck the whole and the affected boundaries. Preserve the selected state separately. When the user calls it finished, export that exact result and record any remaining reservations. End refinement there.

## Check parts and relationships throughout

Use [Hierarchical Goal Decomposition (HGD)](techniques/production-planning.md#hierarchical-goal-decomposition) within the existing steps. At 01–02, state the intended effect of the whole and identify any part or interaction that needs its own evidence. Add a reference or refine a tentative goal when the need becomes clear. Keep the original brief visible.

At 03–05, test relationships with rough neighbours in place. At 06–08, groups can progress separately through cleanup, evaluation and any reconstruction. Check each return in context. If redrawing, check the editable marks in the same context. Keep interacting forms together and follow the [guide and backend rules](#route-choices-and-exceptions) for each pass. At 09–11, revisit those relationships and judge the complete candidate independently.

## Visual quality first

At 07, 08 and 11, inspect the whole at delivery size before discussing style, method or comparisons. Place isolated work in a provisional assembly. Record what you are judging.

Then judge **fidelity to the brief** separately. Describe what the subject, action or scene actually communicates. Check each [Must, Should and May](techniques/visual-brief.md#priorities-and-visible-evidence) against the agreed version, even if the first impression was strong. Trace the relationships that distinguish it from a plausible alternative. Record visible evidence for each Must, including exclusions. A failed Must blocks selection and an uncertain Must needs evidence or a draft label. State trade-offs on Should cues. Leave May choices free. Keep human selection distinct from both judgments.

- **07 · Cleanup.** Did the pass deliver the requested lines, flat colours or lighting while preserving the action, framing and essential relationships? A line pass can succeed while colour is still pending.
- **08 · Reconstruction.** Did the chosen forms retain their visual quality in context? Test the requested edits and check the required format.
- **11 · Finished illustration.** Does the picture stand on its own? Check pose, expression, anatomy, contacts, composition and finish. Apply this same test to any finished candidate at 07 or 08. A successful intermediate pass alone cannot establish final quality.

Record **pass**, **fail** or **uncertain**, the scope and the reviewer. On failure, [return to the earliest affected step](#where-to-resume). If uncertain, seek the missing evidence or present a draft. Assess style fit only after the candidate passes visual review. An unconvincing picture can fail even when the cause is unknown. Preserve human rejections without recasting them as style preferences.

At 10–11, distinguish [a successful edit from a better picture](PHILOSOPHY.md#what-counts-as-improvement). Restore a required cue if the change loses it. Stop refining when the brief is met and the picture passes review. If you cannot judge a consequential difference, preserve both versions and report the uncertainty.

When both a cleanup and a redraw exist, compare them at matching size and review brief-critical details in matching crops. Keep the stronger candidate that meets the delivery requirements and record the user's choice separately from the agent's judgment. Once the user selects a reviewed result that meets the brief, save that version and stop optional generation and redraw. A raster selection still needs delivery review. If an editable deliverable is required and the redraw falls short, report the quality gap and address it within that requirement.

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

- **01–05 · Plan and roughs.** Choose a clear silhouette, a focal point and a quieter cue for warmth. For example, give all three subagents the same upright stance and a glance toward a friend. Let each decide the exact lid curves. Check that the gesture survives the blend.
- **06–08 · Cleanup and optional redraw.** Describe the intended contrast in words alongside the guide. Compare the expression and emphasis before and after cleanup. Repeat the comparison when reconstructing. Apply the same criteria to direct drawing.
- **09–11 · Assembly and review.** Start with crisp contours, distinct shadow shapes and subtle gradients where useful. Check whether light, line weight and colour compete with the focal point. Use the [Refined Anime checklist](styles/refined-anime/review-checklist.md) at delivery size. Keep the treatments flexible.

## What to check at each step

| Step | Work and output | Before moving on |
| --- | --- | --- |
| **00 · Visual Brief** | Identify the choices that need comparison. [Select the editor](techniques/visual-brief.md#editor-order-and-stop-condition) before preparing a board. Show movable references, proposed combinations and specific cues. | Record the user's chosen mix, [priorities and visible tests](techniques/visual-brief.md#priorities-and-visible-evidence), reference-only details, open choices and exclusions. Check the recorded agreement with `gate ROOT direction` before 01. |
| **01 · Plan** | Carry the agreed direction into a [short plan](templates/drawing-plan.md) with the subject, [style](styles/README.md), delivery format, size and reference limits. [Define the goal](techniques/production-planning.md#define-the-goal) for the intended viewer. | Check [production and evaluation](CAPABILITIES.md#production-and-evaluation) separately. Pick the [most consequential uncertainty](techniques/perceptual-sensitivity-map.md), an early test and a fallback. |
| **02 · Compose** | Block in the silhouette, camera, value groups, lighting and layer order. Recommend a [3DCG blockout](techniques/3d-reference.md) for new illustrations when the brief allows it. | Check the action at thumbnail size. Test weight, perspective and contact. Use [lighting guides](library/mannequin/scene-builder.md#lighting-guides) if needed. When using 3DCG, show the chosen camera render and wait for the user's explicit approval before moving to roughs. |
| **02a · Preview (optional)** | [Test a direct cleanup](#optional-3dcg-preview-before-roughs) of the approved render before drawing or assigning roughs. Verify the backend and sharing scope first. | Check the intended effect, crop, contacts and any changes to the pose or lighting. Record what the roughs should clarify and resolve open user choices before 03. |
| **03 · Propose** | Freeze a [common rough brief](templates/rough-brief.md) for [three isolated subagents](techniques/production-planning.md#starting-from-scratch) with the agreed priorities, visible tests, frame, anchors, pose, palette, exclusions and permitted references. For figures, share the selected [design references](techniques/figure-drawing.md#carry-a-design-into-the-roughs) where permitted. Add landmarks for critical placements and flag mannequin features to replace. Default to [moderate detail](techniques/figure-drawing.md#default-detail-for-colour-roughs) in all three figure colour roughs. For lit scenes, draw [broad form shadows, major cast shadows and contact shadows](techniques/materials-and-lighting.md#shadows-in-the-rough) in each pass. Leave local curves open. Save each original. | Each pass must work without seeing the others. Check that the anchors align before combining. Record any limits on independence. |
| **04 · Blend** | Render in one frame and save the [ERS](techniques/ensemble-rough-sketching.md) mean with equal weights and no blur. | Compare A, B, C and the mean at matching scale. Check that [identifying cues survive](techniques/figure-drawing.md#check-the-design-across-passes). Look for doubled cast edges, lost contacts and errors shared by all three. |
| **05 · Check the guide** | The lead checks the mean and any [layer guides](techniques/model-assisted-cleanup.md#prepare-layer-guides) against the chosen composition. Identify the relationships to preserve and the forms cleanup may redraw. Preserve the original mean and test any needed local repairs on a separate copy. | Check each Must that the guide can establish, including overlaps, support and framing. Keep lighting passes out of the guide. If those read clearly, leave optional surface detail to cleanup. Identify when to test remaining cues. Check margins against the agreed crop and the backend's dimensions. Record the visible blocker and repair attempt if a [guide exception](#route-choices-and-exceptions) applies. |
| **06 · Clean up** | For [MAC](techniques/model-assisted-cleanup.md), define fixed cues, permissible changes, rejection criteria and a fallback using [SMD](techniques/specialist-model-delegation.md). Keep interacting forms together. | Before each submission, verify the guide, frame and sharing permissions for the selected backend. Use the reviewed rough guide for Stage 1 and only the selected Stage 1 image for optional Stage 2. Save each input and output. |
| **07 · Evaluate** | Judge each return in context, then compare it with its own guide at matched bounds. [Keep Stage 1 intact](#choosing-a-cleanup). If you try Stage 2, compare the gain and any losses against Stage 1 before choosing. | Repeat the visible tests for this pass. Check identity, action, structure, perspective, lighting and the agreed crop as applicable. For lit scenes, check [where shadows fall](techniques/materials-and-lighting.md#from-layout-to-cleanup). Inspect essential contacts, anatomy and adjacent forms up close. Fix required regressions or record the user's explicit acceptance of a changed requirement. |
| **08 · Reconstruct (optional)** | [Redraw](techniques/code-reconstruction.md#generated-outputs) the regions chosen for editable control. For a fully vector deliverable, include every visible layer and effect. | Compare with the cleanup in matching crops and as a whole. Test and undo a local edit. Verify that reconstructed marks render without the source and disclose any raster that remains. |
| **09 · Assemble (if layered)** | Save the first assembly. For a [mixed SVG](techniques/finish-board.md#assemble-in-one-svg), assign each region a source, including the option to keep the base. Offer switches for viable alternatives. | Toggle each contribution. Check shared edges, occlusion, cast shadows, scale, light direction and unintended changes elsewhere. |
| **10 · Refine (if needed)** | Adjust focus, [line weight](techniques/linework.md), colour and [material response to light](techniques/materials-and-lighting.md) one decision at a time. Expose open settings as bounded sliders. | Compare at the same size against the goal from 01. Check separation, contacts and highlights across folds. Test both limits, reset and the proposed values. Keep accepted settings fixed. |
| **11 · Review** | Inspect the whole at delivery size, a thumbnail, native resolution and [sensitive crops](techniques/perceptual-sensitivity-map.md#inspect-and-correct-a-small-area) with surrounding structure. | Judge the picture on its own first. Then compare the combined impression, required cues and exclusions with the Visual Brief and assess style. Use the [Finish Board](techniques/finish-board.md) for open choices and recheck any revised mix. Report unresolved defects and unverified judgments. A stylistic label cannot excuse a failure. [Record the user's judgment](#record-the-users-judgment) separately from the agent's review. |
| **12 · Deliver** | Save the selected final image, any requested editable original and [notes](templates/study.md). Keep source versions and working layers separate from cleared exports. Check even hidden images for restricted content. | Reopen the delivered files. Check the size, visual result, provenance and sharing permissions. For a vector-only work, verify it without the raster references. Record [what the steps contributed](CAPABILITIES.md#evidence-for-assisted-work) and what remains uncertain. |

## Route choices and exceptions

- **Stage 1 guide.** For an original illustration starting from scratch, use the unblurred equal-weight mean as the actual Stage 1 MAC input, including for ImageGen. When the mean obscures a brief-critical relationship, keep the original and test a local repair on a copy. For separate passes, [prepare layer guides](techniques/model-assisted-cleanup.md#prepare-layer-guides) from that mean or average the corresponding layers of all three roughs. Use another guide only if the repair still leaves a brief-critical problem or the brief restricts use or preparation of the mean. Record the visible problem, the repair attempted or applicable restriction, and the image actually submitted. For [Stage 2](#choosing-a-cleanup), the selected Stage 1 output is the guide by design.

- **Cleanup backend.** At 01, plan for ImageGen unless Forge Neo is explicitly selected for local img2img. Before 06, follow the [backend selection rules](techniques/model-assisted-cleanup.md#cleanup-backends). Use the [shared client](library/forge_neo/README.md) for Forge Neo. It is unsupported without a usable `private/forge-neo/PROFILE.md`. Preserve the guide and report an unavailable selection. Never switch backends or sharing scope silently.

- **Direct DaC.** Reserve a full direct pass for an explicit request, a controlled comparison or an exercise that excludes model help. Record the reason. Direct edits, construction aids and supporting marks remain available throughout.
- **Raster delivery.** With either backend, a reviewed cleanup that meets the brief can go directly to 11–12. Local raster refinements or a mixed-media assembly are also available when they serve the brief. Keep the original cleanup and state which pixels come from generation.
- **Editable delivery.** Use CR for the marks that need individual control. When the deliverable must be entirely vector, reconstruct every adopted raster region, including backgrounds and effects. Keep the reviewed raster as a quality reference.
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
| The picture fails as a whole | 05, 07, 08 or 11 | Compare the guide, cleanup, redraw and assembly to locate the first failure. If unclear, record the rejection and test one suspected cause. |
| A convincing picture depicts a different action, structure or effect | First affected step | Identify the failed Must and trace its visible evidence back through the versions. Restore the last sound relationship and recheck the whole. If only a text-only comparison fails, record the result there. |
| Composition, camera or pose | 02 | Recheck the silhouette and spatial guide. |
| A disputed proportion or contact already appears in the mannequin | 02 | Correct the form or replace the figure in a copy of the selected setup. Compare both views and obtain approval of the revised render. Remove superseded cues from later instructions. |
| Only the 3DCG preview loses a cue | 02a → 03 | Keep the approved setup. Describe the lost cue in the rough brief. If the render itself is at fault, revisit 02. |
| The roughs lack useful alternatives | 03 | Clarify anchors and reopen the disputed choice for independent passes. |
| Misregistration or unequal weights | 04 | Check frame, dimensions and the averaging operation. |
| Anatomy or contact already fails in the guide | 05 | Check the landmarks and supporting structure against permitted evidence. |
| An img2img pass ignores or crops the guide | 06 | [Check the actual input](techniques/model-assisted-cleanup.md#check-an-img2img-pass), resize mode and frame before tuning the prompt. |
| Cleanup departs from a sound guide | 06 | Identify the lost cue. Narrow the delegated change or [test lower strength](techniques/model-assisted-cleanup.md#explore-stage-1-candidates) with a matched seed. Recheck the whole picture and the cue at 07. |
| Stage 2 changes a required cue or adds no visible benefit | 07 | Restore the intact Stage 1 image. If the fault was already present there, trace it back to the guide or first cleanup. |
| A contour aligns but the expression changes in the redraw | 08 | [Compare edge softness](techniques/code-reconstruction.md#preserve-edge-softness) and visible stroke length at matched scale. Keep confirmed landmarks fixed. |
| The redraw loses a feature or depends on a raster where editable marks are required | 08 | Compare the isolated marks with the source and rebuild missing forms. When the raster already meets the brief and file requirements, it remains a delivery candidate. |
| The user wants another treatment or a different mix | 07 or 09 | Compare existing options first. Return to 06 for an agreed alternative, 08 for editable marks or 09 for a local swap. Repeat 11 on the result. |
| A seam, overlap or contact fails only after assembly | 09 | Inspect stacking order, masks and edge ownership. |
| The parts match their targets but the interaction reads incorrectly | First affected step | Compare the pair across layout, guide, cleanup, redraw and assembly. Revisit the choice of target if needed. Recheck the interaction and the full scene. |
| The intended impression is lost | 00, 01, 05, 06, 08 or 10 | Clarify an unclear brief at 00. Otherwise compare guide, cleanup, redraw and finish to locate the first change in expression or emphasis. |
| The edit meets the criterion but viewers repeatedly reject the result | 01 | Revisit the criterion against the original brief and feedback. Keep the rejected examples. [Test the revised criterion](CAPABILITIES.md#testing-a-review-criterion) on new work before relying on it. |
| Line weight, colour or light distracts | 10 | Isolate the treatment and compare it with the previous version. |
| The export alone differs from the reviewed picture | 12 | Check bounds, fonts, dependencies and renderer settings. Recheck the exported image at 11. |

### When to stop retrying

If a submission may still be pending, [reconcile its outcome](techniques/model-assisted-cleanup.md#check-an-img2img-pass) before considering another. For a known failure, check the actual input and name a plausible cause, one change and the visible improvement to test. Compare the result with the prior version. Keep accepted work intact.

If the same fault persists, try a local repair or isolate the affected group while keeping essential contacts together. Stop repeating a pass when there is no new hypothesis or evidence to test. Seek user agreement before changing the agreed composition or pose. If the requirement remains unmet, preserve the best available draft and report the defect, attempts and what would enable further work.

## Working files

Choose the project folder before saving board material at 00 or running scripts. Keep a permitted snapshot and the Visual Brief with the project. For a bridge note, keep its editable vault location in local notes. At 12, check the saved paths and links. Use `studies/` for experiments and `artworks/` for independent work. For [private work](#private-workspace), place the example below under `private/`. Create folders only when used.

```text
artworks/<title>/
├── visual-brief.md  # When recording a board decision
├── plan.md
├── rough/       # A, B, C, unblurred mean and Stage 1 guide
├── cleanup/     # Stage 1 originals, optional Stage 2 and comparisons
├── src/         # Optional production scripts
├── artwork.svg  # When an editable SVG is part of delivery
├── artwork.png
└── README.md    # Decisions, comparisons, credits and limits
```

For raster delivery, save the selected PNG or WebP as the artwork. For SVG work, the saved SVG includes final hand edits. A production script is optional and may not reproduce them. For Canvas experiments, save a representative frame. For public projects, keep temporary renders in `scratch/` and extra exports in `exports/`.

### Private workspace

Read `private/AGENTS.md` for local rules and `private/README.md` for the project index when available. Both are Git-ignored. On a fresh checkout, use the same layout and create directories as needed.

Reserve the root of `private/` for those two files and six categories. Use `artworks/<title>/` for pictures, `studies/<question>/` for standalone experiments, `references/` for originals, `publishing/` for article materials, `notes/` for general notes and `forge-neo/` for local backend configuration. Keep `private/forge-neo/PROFILE.md` at its [designated location](techniques/model-assisted-cleanup.md#forge-neo-profile).

Keep versions, comparisons, temporary renders and exports inside the owning project. Give each contributor an explicit output path. Update the local index when a project is added or moved. Share only cleared files.
