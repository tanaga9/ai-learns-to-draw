---
name: ai-drawing
description: Plan, draw, revise or evaluate illustrations in AI Learns to Draw. Use for figure work, concept exploration, editorial pictures, explanatory diagrams and drawing studies. Skip unrelated UI coding and requests solely to write an image-generation prompt.
---

# AI drawing practice

Resolve Markdown links relative to this SKILL.md file. Read [the medium guide](../../../techniques/media.md) if the handoff is undecided.

Run Python drawing tools with `uv run --locked python` in the repository. For setup or missing dependencies, see the [agent environment check](../../../library/README.md#agent-environment). Use Blender’s interpreter for its scripts.

Use the [project goal](../../../PHILOSOPHY.md) to frame the brief. Identify the intended viewer and the effect to preserve. When the brief leaves room, propose another way to achieve that effect. Before editing, [define a visible improvement](../../../techniques/production-planning.md#define-the-goal) and a reason to undo the change.

Follow [Drawing as Code (DaC)](../../../DRAWING_AS_CODE.md). Identify a visible choice and decide which marks need independent editing. Follow the [visual feedback loop](../../../DRAWING_AS_CODE.md#visual-feedback-loop). Open the rendered preview yourself and inspect it against the brief. After changing a mark, render again and compare both versions at delivery size. Use direct SVG edits, a script or both as appropriate. Keep a change only if the picture benefits. Record what the comparison taught you.

Before creating files or assigning roughs, identify the owning project. For private work, read `private/AGENTS.md` and check `private/README.md` at the repository root when present. Follow the [private layout](../../../WORKFLOW.md#private-workspace) even on a fresh checkout. Give subagents and scripts explicit paths inside the project. Keep alternate versions together. Check the saved paths and update the local index for new or moved projects.

For independent drawing, construct the composition and forms yourself. Do not present a traced or reconstructed image as independent construction. For a permitted reference or adaptation, record what was observed, reused, traced or generated and what the drawing actually demonstrates.

## Choose by purpose

For a planning question, explain the applicable approach. Start creating boards, registering project state or drawing only when the request includes that work.

Read the [workflow selector](../../../workflows/README.md) and the guide that answers the main brief. Use [common stages](../../../WORKFLOW.md) directly for other subjects. A filename, medium or the presence of a person alone cannot decide the route.

- [Figure illustration](../../../workflows/figure-illustration.md) — preserve identity, action and contacts. Use [Refined Anime](../../../styles/refined-anime/README.md) by default for new figure illustrations. Keep composure and understated charm together when using that style.
- [Conceptual illustration](../../../workflows/conceptual-illustration.md) — identify the message, visible event and plausible misreading. Check the first impression and the intended placement with copy.
- [Information graphics](../../../workflows/information-graphics.md) — verify the source rule or data, test what may change and identify a false inference.
- [Study](../../../workflows/study.md) — preserve the variable being tested, the controls and the agreed stopping point.

For mixed work use the primary success test plus the relevant secondary checks. Choose [style](../../../styles/README.md) separately, honour the requested treatment and preserve it for local edits. Use the [shared templates](../../../templates/common/README.md) and only relevant supplements.

At planning time, use the [Perceptual Sensitivity Map](../../../techniques/perceptual-sensitivity-map.md). For the intended task and size, identify likely attention, a change someone might notice and the consequence for the brief. Include easily overlooked contacts if the action depends on them. Pick an early test, permitted support and a fallback for the most consequential uncertainty. Predict attention for each picture independently of the project's priority order.

For a new drawing, identify the brief's fixed requirements and check [capabilities](../../../CAPABILITIES.md) for comparable evidence. In a study, isolate the skill being tested and keep it visible. For artwork, choose a supported composition and a fallback that preserves the requested action. If the subject is open, pick any [study idea](../../../IDEAS.md) that fits the brief. Stars are recommendations and the order is flexible.

For uncertain poses, reference choices or interacting risks, use [Planning a drawing](../../../techniques/production-planning.md). Decide which permitted sources or geometry to use, what to test in the rough and when to change course. A brief working plan is enough. Use the [template](../../../templates/drawing-plan.md) for a longer handoff.

Check the [technique index](../../../techniques/README.md) for a relevant comparison. For figures, check head landmarks, joint connections and object contact before detailing. Test explanations such as tilt or occlusion against visible landmarks. Flag unresolved concerns even when AI reviews agree.

For new 3D figures, check the [standard mannequin](../../../techniques/3d-reference.md#start-from-the-standard-mannequin) in the local reference index first. Use a project copy when it fits. Keep the saved scene on resume. Carry the intended character design and palette into the rough brief even when the mannequin uses temporary guides.

For shared camera, pose and light guides, use the [Blender Scene Builder](../../../library/mannequin/scene-builder.md). Inspect the contact and surrounding forms from a second angle before relying on a point-distance check.

For a [figure blockout](../../../techniques/3d-reference.md#decide-what-the-figure-establishes), distinguish fixed structure and contacts from contours left to drawing. Resolve a user-reported shape issue or record their explicit decision to defer it. Check the affected area again in the rough mean and cleanup. When replacing the figure, [compare the saved setups](../../../library/mannequin/scene-builder.md#compare-a-figure-revision), show the revised render and renew approval at 02. Check later instructions for superseded cues.

For a [user-adjusted Blender camera](../../../techniques/3d-reference.md#user-adjusted-blender-camera), preserve the starting scene and [compare the saved camera](../../../library/mannequin/scene-builder.md#check-a-saved-camera-edit). If the edit is unsaved or missing from the saved view, stop and ask the user to save in Blender and tell you when ready. Do not save on their behalf or use an autosave. After saving, reopen the intended file, verify the active camera and show the render. Preserve the user's angle when proposing a framing correction and confirm the exact crop separately.

## Visual Brief & Visual Development Board

Start at [00](../../../techniques/visual-brief.md) before production. Use one editable Visual Development Board to clarify an uncertain idea, combine references or let the user sketch. Also use one on request or when planning 3D. Reuse the page for local edits. Settled 2D work can go directly to the brief. Opening the board alone does not start drawing. Save its location, page and 00 snapshot. Preserve the Mood Board references and editable user guides. Respect reference restrictions.

Choose [priorities](../../../techniques/visual-brief.md#priorities-and-visible-evidence) for the intended task. Use the figure defaults only when applicable. State the evidence for each required cue and exclusion.

Name the visible relationships that distinguish the intended reading from a plausible alternative. Judge the picture independently first, then check fidelity. A failed Must blocks selection. Recheck an uncertain Must or label the result a draft. Record what each step contributed and the limits of the evidence.

When a board is needed or requested, follow the [editor order](../../../techniques/visual-brief.md#editor-order-and-stop-condition). Use Obsidian Tldraw Bridge first with its installed skill, then tldraw Offline only if the bridge is unavailable. If neither works, notify the user and stop at the affected step. Never replace the board with a contact sheet or another editor.

Use [Reference Board](../../../library/reference_board/README.md) for permitted candidates. Arrange movable images and annotated combinations in tldraw, inspect the saved board and invite edits. Record the chosen mix and exclusions in the [Visual Brief](../../../templates/visual-brief.md). Wait for explicit agreement on proposed directions. Obtain agreement on the scope before making exploratory 3D views. Keep production render approval separate.

On the Visual Development Board, Concept Board and Finish Board, offer [movable selection badges](../../../techniques/visual-brief.md#selection-badges) for use, hold and skip. After the user marks a board, inspect the latest saved page and preview. Read a corner mark within the card's labelled purpose and a detail mark within that region. Preserve earlier choices, leave unmarked options neutral and check consequential ambiguities with the user. Keep marks separate from explicit approval.

For figures, invite the user to draw a guide on or beside existing Mood Board references. Read back the saved marks and include the agreed cues in the Visual Brief. Leave open camera choices for 02. A style choice, open framing or a user guide alone never triggers new composition sketches.

Apply the [reference priorities by feature](../../../styles/refined-anime/README.md#reference-priorities-by-feature) in one shared rough brief. Use the agreed brief and permitted references for face, expression, hair volume, outfit, palette and mood. Mark stand-ins at 02. Follow the approved layout for camera, pose, weight and contacts. Adapt hair flow, drape, overlaps and shadows to the pose. Check each rough and the mean for copied stand-ins.

### Optional composition sketches and open explanations

Use the [Concept Board](../../../techniques/concept-board.md) at 00 for an open explanation or an explicit request to draw composition options. Agree on a limited brief and run [`uv run --locked python -B -m library.project_state gate ROOT concepts`](../../../library/project_state/README.md#explore-and-select-a-concept) before drawing, assigning or resuming thumbnails. Stop on failure. Keep the board editable in tldraw under the same editor and stop rules.

- For [Refined Anime](../../../styles/refined-anime/README.md#optional-composition-sketches-at-00), draw composition sketches only on explicit user request. Verify the editor first. As lead, draw and revise [three distinct compositions](../../../techniques/concept-board.md#compare-compositions) with DaC by default. Use [ImageGen at 00](../../../techniques/concept-board.md#optional-imagegen-at-00) only on user request or when DaC work stalls on a specific visual problem. Explain a stall and confirm any change of scope. Check `concepts` and sharing before each submission. Inspect each result and place A, B and C side by side as movable images on the Concept Board. Invite [freehand guides](../../../techniques/concept-board.md#freehand-guides), read back the saved marks and show any revised composition alongside them. Wait for one user selection.
- For an open explanation, compare different visible actions at equal finish. Record the initial reading before revealing explanatory notes. Never blend different explanations. If the comparison is the deliverable, stop after recording it.

For production after a comparison, bind the selected sketch or agreed composite to the full direction. One reply may settle both if it covers the exact combination. A settled concept needs no extra exploration. Apply the independent rough and mean rules only to the selected production composition.

If the user [selected a Refined Anime composition sketch](../../../styles/refined-anime/README.md#share-the-selected-image), give the 3D artist and all three rough artists the selected image itself. Verify sharing, file access, artifact ID and revision in each session. At 02 show the camera render beside the image. At 03 send both the selected image and the approved render or agreed 2D layout. Exclude board marks, other candidates and peer work. Never trace the reference or include it in the mean or cleanup inputs.

### Require agreement before production

For each new illustration, show one short summary of the intended effect, subject, visible action or relationship, framing, light, mood, exclusions and creative freedom. Include gesture and support where relevant. Ask only about consequential gaps. A clear user instruction settling the whole combination suffices. Otherwise wait for an explicit answer. Keep provisional choices within their stated scope.

Use the [approval gate](../../../library/project_state/README.md#check-user-approval) even without a board. The lead records the user's actual decision. Run `uv run --locked python -B -m library.project_state gate ROOT STAGE` for `direction` at 00, then for `layout`, `preview`, `rough`, `cleanup` or `comparison` before that work, including assignments, ImageGen and resumed work. Stop on failure. On a material change, pause affected work immediately, update the brief and revision, show the revised combination and wait for agreement. Keep other details in place.

### Refined Anime 00a Early txt2img

Offer [00a](../../../WORKFLOW.md#00a-early-txt2img) at direction approval when text alone can meet the commission. Skip for independent work, required 3D or strict spatial control. Follow [Project State](../../../library/project_state/README.md#00a-early-txt2img) for the exact scope. Check `early-txt2img` before each submission and verify sharing separately. Use only the agreed text and an authorized backend. For explicitly selected Forge Neo use [the shared client](../../../library/forge_neo/README.md#early-txt2img) with `--mode txt2img --early` at prepare and generate.

Review each original independently and show the labelled set. Wait for the user's actual decision. Verify `early-delivery` for an unchanged original at 11–12 or `early-redraw` before [08](../../../techniques/code-reconstruction.md#redraw-from-00a). Keep the redraw separate and show it for a fresh decision. If more trials are requested stay within scope. For changed direction reopen 00. For the full route continue at 01 without feeding these images into roughs or MAC. Comparison-only trials never qualify.

## Choose a production route

At 00 use the [route adviser](../../../library/workflow/README.md#route-advice) when the choice needs explanation. Propose a route, the cue it protects and a fallback before direction approval. Classify any required guide and unresolved spatial question explicitly. An offer never authorizes generation.

On the full route, [choose the layout](../../../techniques/3d-reference.md#when-to-use-3d) by the spatial question in the intended crop. Stay in 2D when the references settle perspective, depth and contacts. Use 3D when the brief requires it or the remaining uncertainty calls for it. A head, hand or prop and its support can suffice. Use the same render approval and board review for partial 3D, limited to its scope.

At 03, both routes converge on [one rough brief](../../../templates/rough-brief.md). Carry forward settled cues without asking again. Give each feature its controlling reference and settle consequential conflicts before assigning artists. Keep unaffected features anchored to the agreed 2D layout and design.

If credible evidence suggests direct production has improved, read and record the current date from a clock. From 2030-01-01, use the [review criteria](../../../CAPABILITIES.md#reviewing-direct-dac) to propose a change supported by human comparisons. Keep the [default](../../../WORKFLOW.md#when-to-reconsider-the-default) unless the user approves a revision.


Follow the [standard workflow](../../../WORKFLOW.md). Agree on direction before production. If a recognizable real-world pose is important and unspecified, compare permitted references with the user before building the pose. At 01–02, plan and test the composition. If using 3DCG, show the chosen render and wait for explicit user approval before a direct cleanup preview, drawing or assigning roughs, or starting production cleanup. Record the version and scope. Show substantial changes for renewed approval. Compare the three roughs and mean at 03–05, use the selected cleanup backend at 06 and evaluate at 07. The lead verifies the guide at 05 and checks the agreed crop and essential contacts against the submitted input at 07. Apply 08–10 when reconstruction, assembly or refinement serves the brief. Review and deliver the selected candidate at 11–12. For a correction, [resume at the source of the fault](../../../WORKFLOW.md#where-to-resume), keep unaffected layers stable and repeat the relevant checks.

After production render approval, [return to the same board at 02](../../../techniques/visual-brief.md#return-to-the-board-at-02) before 02a or 03. Reopen the saved page and check the latest marks. Add the approved render next to the original guides, preserve earlier versions and show the saved comparison. Invite edits on the board or in chat. Resolve consequential differences, record the [design review](../../../library/project_state/README.md#record-the-board-review) and carry the agreed cues into the shared rough brief. Check the board and render versions on resume. Repeat the review after renewed render approval. Skip this return for 2D-only layouts.

At [02a](../../../techniques/3d-reference.md#direct-cleanup-preview), optionally test a direct cleanup of the approved production render before assigning roughs. Use it for a user request or a specific question about the intended treatment. Follow the same backend and sharing checks as production. Show the labelled preview beside its input and record any cues to clarify. Continue at 03 with the approved setup and written observations. Keep the preview image out of the independent sessions and production inputs.

For the selected production composition of an original picture [starting from scratch](../../../techniques/production-planning.md#starting-from-scratch), assign three drawing subagents one rough each. Use fresh sessions, separate files and a common brief with shared framing and pose. Keep the lead's production rough and peer work out of view. Save the originals. At 04 [open Rough Mixer](../../../library/rough_mixer/README.md#prepare-a-round) as soon as the three current roughs are ready, including after revisions. Compare all three with their unblurred equal mean. Let the user adjust weights and light or keep the mean. Wait for a choice unless already given or delegated. At 05 verify the [selected PNG](../../../techniques/ensemble-rough-sketching.md#choose-a-mix) at full size. Use that exact guide for Stage 1 of MAC, including ImageGen. If a smaller frame is required, [fit and verify a smaller guide](../../../library/rough_mixer/README.md#fit-a-smaller-cleanup-frame) and record both revisions. For separate passes, [prepare layer guides](../../../techniques/model-assisted-cleanup.md#prepare-layer-guides) and record how each maps to the selected full frame. If a structural conflict obscures a required relationship, preserve the original mean and test a local repair on a copy first. Follow the [guide exceptions](../../../WORKFLOW.md#route-choices-and-exceptions) if the repair fails or the brief restricts the guide. Respect delegation limits, fixed designs and solo tests. Record any skipped step and which image was submitted.

Use the [production framework](../../../DRAWING_AS_CODE.md#production-framework) to choose the steps that help the brief. Decide separately on style, permitted construction aids, how to obtain the rough, how to finish each layer and which marks need editing. Use MAC and visual review by default. A reviewed raster can be the final artwork. Use CR when a deliverable requires editable marks or a redraw has a specific purpose. Record a [specific exception](../../../WORKFLOW.md#route-choices-and-exceptions) for a direct pass. Inspect each handoff and return to the first stage where a required relationship changed.

## Concept diagrams

For a [concept diagram](../../../techniques/concept-diagrams.md), identify the action, what stays fixed and one forbidden move. When the explanation is open, [explore visual metaphors](../../../techniques/visual-metaphor.md) within the agreed scope. For independent invention, keep worked examples out of the artist's inputs and record any ideas supplied by the brief.

[Compare concepts separately](../../../techniques/production-planning.md#compare-concepts-before-roughs) before applying ERS to one composition. Preserve rejected ideas and their failure tests. Check the selected rule at delivery and narrow widths. Separate what the parts can do, what a new reader understood and what the user accepted. Leave [untested capabilities](../../../CAPABILITIES.md#evaluating-concept-diagrams) open.

## Hierarchical Goal Decomposition

For a project with `project-state.json`, [read the goal status](../../../library/project_state/README.md#operations) before resuming. Use `plan` to separate rebuilds from visual rechecks. For [required user approvals](../../../WORKFLOW.md#who-decides), the lead records and [checks the current human decision](../../../library/project_state/README.md#check-user-approval) for the exact revision and scope. An agent’s `keep` cannot establish consent. Keep missing evidence and uncertain submissions open.

Use the [Reference Board](../../../library/reference_board/README.md) to query registered material for the intended use and destination. Request a contact sheet when the crop needs to be seen alongside its source.

Use [HGD](../../../techniques/production-planning.md#hierarchical-goal-decomposition) when you can settle part of a drawing before you know exactly how the whole should look. Keep the intended effect in view. For a small correction, one decision and its consequences may be enough.

1. Name the local target, its source and the limit of the evidence. A pose guide can constrain reach. Select a proposed expression in context before using it as a redraw target. Add support when needed within the brief and the approved scope of each pass.
2. Identify the relationship most at risk. Check both sides together as soon as rough placeholders exist. Repeat after cleanup, reconstruction and assembly. If the relationship fails, preserve the previous version and revisit the earliest affected decision.
3. Inspect the whole at delivery size. Keep, revise or undo the local choice based on the scene. If the intended effect is still uncertain, keep alternatives and say what remains unknown. Never infer global success or human preference from local matches.

When a preference depends on seeing the alternatives, [make the comparison or control an intermediate goal](../../../techniques/production-planning.md#help-the-user-decide). Check that it isolates the intended choice and preserves the user's selection. Review the resulting picture separately.

## Specialist Model Delegation

Use [Specialist Model Delegation (SMD)](../../../techniques/specialist-model-delegation.md) for a specific drawing decision when the brief permits it. Decide separately whether the selected rough needs specialist help.

1. Check [production, evaluation and correction](../../../CAPABILITIES.md#production-evaluation-and-correction) separately. Name who can draw the feature, verify it and repair it without disturbing the rest. If evaluation is weak, line up a permitted reference, construction check or human review. Leave unsupported judgments open.
2. Choose a specialist for a concrete task such as proposing sleeve folds or cleaning a silhouette. Define fixed landmarks, allowable changes, rejection criteria and a fallback. Preserve the rough and respect reference and sharing limits even for consultation.
3. As lead, inspect the return in context, compare it with the original and decide whether to keep, revise or reject it. Recheck the integrated drawing at delivery size. Record assistance and distinguish reference use, generated pixels and reconstruction. Keep evidence of unaided drawing and fault detection separate.

## Ensemble Rough Sketching

Set [change limits](../../../library/visual_review/structure.md#change-limits) for each pass in the shared brief. Distinguish fixed cues, adaptations, artist choices and exclusions. For requested process histories, [enable the local log](../../../library/project_state/production-log.md) and check the inventory and decisions before handoff.

Keep production logs local and outside Git. Collecting material for a future article ends with local notes and assets. Follow the [article handoff](../../../library/project_state/production-log.md#article-handoff) only when requested. Manage drafts and publication in the dedicated publishing repository.

At 03, [check structure before colour](../../../techniques/ensemble-rough-sketching.md#check-structure-before-colour). After the rough gate, [transfer the saved camera and compare](../../../library/visual_review/structure.md) for 3D. On either route, collect separate constructions first. Review each whole and matched contact crop, return critical uncertainties to its artist and verify the current review before colour. Recheck against both structure and layout in grayscale and colour. Mix only completed roughs.

Plan for [shape uncertainty](../../../DRAWING_AS_CODE.md#shape-uncertainty) per feature. Keep an approved contour sharp. Blur a copy to soften an edge or use independent proposals to explore alternative shapes. If both matter, compare the unblurred blend with a separately blurred copy.

Use [Ensemble Rough Sketching (ERS)](../../../techniques/ensemble-rough-sketching.md) when several independent interpretations of one composition would help choose contours.

For [rough revisions](../../../techniques/ensemble-rough-sketching.md#revise-the-independent-passes), recheck the rough gate and resume each affected subagent with its own source, including for minor edits. Send shared changes to all three. Keep peer and lead edits and the mean out of view. If a session is unavailable or compromised, use an isolated replacement and record it. Preserve every round and repeat 04–05 with the latest three independent passes.

For figure colour roughs going to cleanup, give all three artists the same [moderate level of detail](../../../techniques/figure-drawing.md#default-detail-for-colour-roughs) by default. Draw the main contours, overlaps, facial features, hair masses, garment structure and local colours. Include small marks where the brief depends on them. Once the expression, action, contacts and design read clearly, leave surface polish to cleanup.

For lit roughs, share the key direction and softness. Each artist draws [broad form shadows, major cast shadows and contact shadows](../../../techniques/materials-and-lighting.md#shadows-in-the-rough). Leave AO and second shadow values to cleanup unless needed for a specific cue. Keep optional [Blender passes](../../../library/mannequin/scene-builder.md#lighting-guides) out of the blend and model inputs. Check shadow direction, receiving surfaces and actual support in the mean and again after cleanup.

1. Freeze a [common rough brief](../../../templates/rough-brief.md), canvas, anchors, permitted guides and areas of freedom. For a figure, [adapt the agreed design to the pose](../../../techniques/figure-drawing.md#carry-a-design-into-the-roughs). Keep simple cues inline or use a [Character Design Sheet](../../../templates/character-design.md). For independent agent passes, use authorized fresh sessions with separate output files. Give each only the shared instructions and guides. Keep peers’ drawings, code and feedback out of view until all passes are complete. Disclose any limits on independence.
2. Check framing and pose compatibility. Run `uv run --locked python -B -m library.rough_mixer prepare ROUND A B C` with a fresh project folder and three registered opaque sRGB images. This saves the equal mean and opens the local page. Include matched mattes for cast shadows and reflected light when available. Record any alignment or blur separately.
3. Prioritize disagreements that could change the action or expression. [Compare landmarks](../../../techniques/perceptual-sensitivity-map.md#compare-landmarks) in the shared frame and relative to the supporting form. Recheck critical contacts, counts and gaze even where all passes agree. Resolve contradictory structures before direct drawing or MAC.
4. For an adjusted guide, [replay the settings](../../../library/rough_mixer/README.md#render-a-selection) against the current sources. Record the decision separately from downloads. Reopen 04 on any input change. Compare the selected full frame with the mean and each rough. Describe visible matches without inferring which line a model chose. For a controlled comparison, select the single control before seeing the roughs. Label comparisons added after inspection and record which variables changed together.

## Model-Assisted Cleanup

Select the [cleanup backend](../../../techniques/model-assisted-cleanup.md#cleanup-backends) at planning time. Default to ImageGen. For explicitly selected Forge Neo, use only the repository’s `private/forge-neo/PROFILE.md` for connection instructions, model recommendations and prompts. If missing or inadequate, report Forge Neo as unsupported without probing. If blocked, preserve the guide and stop before sending it elsewhere. Keep profile contents and run settings private.

For Forge Neo use the [repository client](../../../library/forge_neo/README.md). Read the local profile and inspect the single guide for cleanup. Run `probe` and `prepare` before `generate`. Review each resolved request, including adapter roles and triggers, then submit at most once per case. No external skill or notebook is required.

For an agreed [text-only comparison](../../../WORKFLOW.md#optional-text-only-comparison), select `--mode txt2img` explicitly in Forge Neo. Separate matched trials from exploration. Keep comparison outputs out of production and never use this route as a fallback.

For [img2img](../../../techniques/model-assisted-cleanup.md#check-an-img2img-pass), check the actual guide, frame and selected model before submission. Compare trials within a stage from the same guide. Separate requested settings, returned metadata and observed effects. Keep personal presets private. Never automatically repeat a submission with an unknown outcome.

When the brief permits a model to resolve a rough, follow [Model-Assisted Cleanup (MAC)](../../../techniques/model-assisted-cleanup.md). Keep any task being tested as independent drawing outside the model pass.

1. Design the rough and choose line-only, flat colour or lit output. Name what must survive and what the model may correct. Preserve a common frame and light direction across separate passes.
2. Keep dependent contacts together. For separate layers, plan overlap and transparency. Compare each return with its submitted guide before accepting it. Preserve accepted layers. [Retry](../../../WORKFLOW.md#when-to-stop-retrying) only with a new hypothesis or evidence. If blocked, report the remaining defect and preserve the draft.
3. For layered work, save a provisional composite in code for comparison. Check edges against the background, then refine placement, focus and colour. Compare at matching size and inspect sensitive joins. Save the selected full raster or composite and identify generated pixels, direct edits and remaining limitations in the notes.

## Alternative cleanups and final selection

For [Stage 1 from agent roughs](../../../techniques/model-assisted-cleanup.md#explore-stage-1-candidates) in Forge Neo, check the selected profile's rough strength and any comparison guidance in `private/README.md`. Respect explicit overrides. For an open choice, vary seeds first on the same reviewed guide. If a required cue drifts, compare lower strength with matched seeds. Close preservation can retain flaws the agent missed. Show whole candidates to the user and flag lost requirements separately. Record quality first, fidelity second and style separately. Keep settings private. Stop once the question is answered.

At 07, open the [project gallery](../../../library/visual_review/README.md#project-gallery) once two cleanups are comparable. Append later batches in the same gallery. Keep one stage, guide and frame per set. Preserve IDs, known parent links and matched details. Use the checked case reader for Forge Neo. [Validate and save returned marks](../../../techniques/model-assisted-cleanup.md#shortlist-with-the-user) before extending the set. Keep the user decision separate and honour a requested Finish Board.

For a full illustration, keep one passing Stage 1 return exactly as generated. The whole image can go directly to 11–12. If the user asks for polish or a specific gain warrants a [Stage 2 finishing pass](../../../techniques/model-assisted-cleanup.md#optional-finishing-pass), use that intact frame alone as input. Recheck permissions, preserve the input closely and save the result separately. Repeat 07, compare both whole images and matched details, and keep Stage 1 if the benefit is unclear or a required cue changes. Record the selection before any local edits or mixing.

After evaluating A, a user comment or concrete visual question may call for [another base model](../../../techniques/model-assisted-cleanup.md#another-base-model). Compare existing results first. Use the same reviewed guide in a separate approved case and repeat 06–07. Check actual model selection and report unsupported or unverified choices. Never silently change the backend, model or sharing scope.

At 07–11, use a [Finish Board](../../../techniques/finish-board.md) for user-directed comparisons. Try Obsidian Tldraw Bridge first, then tldraw Offline. If neither works when a board is needed, notify the user and stop there. Preserve the original Mood Board for optional comparison. Record the user's choice of whole image or regions. For a mix, use [SVG raster layers](../../../library/python-svg/drawing/README.md#combine-cleanup-images) to clip registered sources over editable vectors. Toggle and inspect each region, then judge the whole again. Keep hidden originals out of unauthorized deliveries.

### Part selection and sliders

[Record how each candidate contributes](../../../techniques/finish-board.md#decide-what-to-keep) by region. Distinguish a whole image, a registered patch, a treatment used only as reference and an unused option. For [materials and lighting](../../../techniques/materials-and-lighting.md), shape reflected light, sheen and glints separately. Check the turn of the form, interruptions at folds and contact with adjacent surfaces.

At 09, offer the user [per-part switches](../../../techniques/finish-board.md#choose-parts) for a mix. Compare landmarks before assigning sources. Combine dependent parts or leave the base intact when registration fails. At 10, offer [live sliders](../../../techniques/finish-board.md#tune-the-effect) for open visual settings. Provide a local [finish panel](../../../library/python-svg/drawing/README.md#interactive-finish-controls) when useful. It complements a requested board. Keep its hidden sources private.

For version comparisons, tone, texture or local corrections, generate [Finish Studio](../../../library/python-svg/drawing/STUDIO.md) from the master. Reuse its masks and paint groups before writing custom controls. Preserve named alternatives and the session JSON. Pins and mask overlays belong to review only.

Show the whole and matching details. Test each choice, the slider limits and reset. Give the user an easy way to copy the region map and values into chat. Apply a clear reply directly to the matching master, keeping other decisions fixed. Check the replay against the preview at 11 and record the scope at 12. A preview is a trial until selected. When the user ends refinement, save that exact finish.

## Code Reconstruction

At 00a, 07, 08 and 11 use [separate findings](../../../library/visual_review/quality.md). Evaluate the picture first, then brief, structure, applicable style, editing tests and each Must. Keep user preference independent. For a redraw preserve the original, test each change and its protected details, restore weaker or neutral edits and show uncertain pairs. Recheck a partial mix as a new whole before proposing it.

Use [Code Reconstruction (CR)](../../../techniques/code-reconstruction.md) to rebuild a permitted reference, including a MAC return, as editable drawing operations. Choose the regions that need editable controls and record which areas remain raster. For fully vector delivery, rebuild all visible adopted material. When both a cleanup and a redraw exist, compare them at matching scale and preserve the user's selection. Where the required format permits it, deliver the reviewed raster if it better meets the brief.

1. Record the source frame, crop and scale. Mark the relationships that carry identity or action. Decide what to preserve, correct or simplify before drawing.
2. Build named shapes, clips and strokes. Separate reusable marks from adjacent skin, hair or other context. For a turned face, construct the far eye from its own landmarks. Check both eyes together.
3. Render the rebuilt part without the reference. Test the intended edit and undo it. Compare the source and reconstruction at matched bounds, native size and in context. Fix geometry before softening a seam. Verify any vector-only claim against the actual assets.
4. For fully vector delivery, render the whole without access to the generated references and check for missing details, masks and effects. For selective work, verify the rebuilt marks separately and disclose retained pixels. Save the editable work, a matched comparison and notes distinguishing source-derived geometry, generated material, retained pixels and edits. Report remaining differences and untested controls.

[Locate the first change](../../../techniques/code-reconstruction.md#locate-a-change) in matched views. Compare each redraw with its own cleanup before attributing a difference to the backend. When geometry holds but the expression shifts, isolate edge contrast, length or softness. Verify unique SVG IDs, local edit bounds and restoration after undo.

## Drawing and review

Consult [comparable corrections](../../../library/project_state/production-log.md#correction-cases) within the reference limits when planning a repair. For recurring faults, ambiguous required cues or disputed readings, [trial an independent critique](../../../techniques/corrections.md#independent-critique) before suggesting an edit. Record your own verdict, then give a fresh permitted reviewer only the whole render and a neutral question. Save the answer before showing the brief or details. Verify the observation yourself. If isolation is unavailable, record the limitation and use the ordinary checks.

In both self-critique and independent critique, [consider a structural change](../../../techniques/corrections.md#when-the-same-fault-returns) when the same fault is verified again after a repair attempt. Record the option and why you chose it, stayed local or stopped. In a comparison, apply this within each run's history, scope and remaining budget.

For each [consequential repair](../../../WORKFLOW.md#review-a-correction), preserve the original. As lead, append a [local case](../../../templates/study.md#correction-cases) with the tested versions, critique, operation, protected cues, regressions and whole-picture decision. Include undone attempts. Keep unaided recognition, prompted correction and human acceptance separate.

For registered artwork, use the [Visual Review Toolkit](../../../library/visual_review/README.md) to render the whole before inspecting matched detail and context. Treat differences outside the intended edit as locations to check.

[Review the whole first](../../../WORKFLOW.md#visual-quality-first) at delivery size, using a provisional assembly for isolated parts. At 07 check the requested treatment and structure. At 08 check fidelity and editing controls. At 11 and whenever a finished candidate exists, judge the illustration on its own before discussing style or ranking alternatives. Then compare it with the required cues, exclusions and overall impression in the Visual Brief. Record scope, reviewer and pass, fail or uncertain. On failure, revisit the affected step. If uncertain, seek evidence or present a draft. Preserve human rejection without recasting it as a style preference.


Check the edit against the intended change, then decide whether it helped the whole picture. Keep, revise or undo it. Stop refining once the goal is met. Preserve uncertain alternatives. For a [study of the agent’s judgment](../../../CAPABILITIES.md#testing-a-review-criterion), record its prediction before feedback on a new picture. Compare style fit and personal preference separately, including ties or rejection of both. Keep missing feedback explicit.

For an original drawing, translate the brief into a focal point, value groups and a silhouette. Sketch a small composition before committing to texture. Before exaggerating a feature, name the effect and what must remain readable. For a reference study, identify which landmarks should stay fixed and record any inherited coordinates. For a correction, isolate the affected marks.

Check the [drawing tools](../../../library/README.md) for reusable brushes. For Python-generated SVG, see the [runnable examples](../../../library/python-svg/README.md). For SVG edits, keep meaningful group IDs and check clip references after moving paths. If repeated strokes compete with the subject, try the [strand test](../../../techniques/strand-groups.md).

For layered SVGs, see [Drawing](../../../library/python-svg/drawing/README.md). Keep explicit layer handles, share a clip with its source shape and check validation notes before rendering. Place project-specific motifs in the artwork script. Try [pen presets](../../../library/python-svg/linework/README.md#pen-presets) directly on a good quadratic or cubic before fitting it.

For SVG linework, default to [D, selective line weight](../../../techniques/linework.md). First check the centre lines. Use [Adaptive French Curve (AFC)](../../../library/python-svg/linework/README.md) on uneven sweeps. Inspect fit reports and compare landmarks, corners and pen lifts with the guide. Keep the original wherever fitting weakens the drawing.

Choose a uniform width per small ring, rigid detail or dense hatch. Use [Faux G-Pen](../../../techniques/strand-groups.md#faux-g-pen) on open gestures such as upper lids, hair tips and folds. Place the swell deliberately. Carry pressure through smooth joins and split at intentional corners. Keep thin strands unfilled with shared endpoints. Reserve filled outlines for precise contour control. When unsure, compare both treatments on the same centre line at display size and inspect joins and tips close up.

Use [kasure (dry brush)](../../../techniques/strand-groups.md#kasure-dry-brush) to show the direction of a mark or the texture of a surface. With Faux G-Pen, vary the spacing of interior strokes to let the paper show through while keeping the outer contour fixed. Check the effect at the intended size and preserve deliberate gaps during cleanup.

Before breaking a line, [check what disappears when you hide it](../../../techniques/strand-groups.md#choosing-which-marks-to-break). For repetitive textures, keep the main flow fixed and try [uneven clusters](../../../techniques/strand-groups.md#varying-a-repeated-shape) before varying individual tips.

Inspect the whole image at delivery size before cueing a specific issue. At thumbnail size, compare the intended focal point with what catches your eye first. If they differ, [adjust one competing edge](../../../techniques/edges-and-focus.md#check-the-focal-point) and compare at the same size.

For [Refined Anime review](../../../styles/refined-anime/review-checklist.md), judge the combined effect of the marks. If the tone drifts, preserve a cue that matters to the story and vary one other cue. Blush can remain vivid. Keep case-specific feedback with the work and follow the [style maintenance guide](../../../styles/README.md#maintain-a-guide) before generalizing.

For a suspected fault, [crop tightly](../../../techniques/perceptual-sensitivity-map.md#inspect-and-correct-a-small-area) around the mark, then widen the view to include the structures that constrain it. Edit the source locally. Compare identical crops before and after, then check the full export for changes in action, expression and adjacent features. Record whether the issue surfaced spontaneously, after prompting or only under enlargement. Revisit the plan when feedback contradicts a prediction.

For local SVG revisions, [compare matching crops](../../../library/python-svg/drawing/README.md#compare-local-changes) and check pixel changes outside the planned edit. Use the same renderer and framing. Review the complete result even if no other pixels changed. Report automated checks separately from visual judgments. Treat your preferred version as an AI choice unless a person explicitly accepts it.

For affected interactive gallery pieces, check that the drawing loads and controls visibly respond. If rendering is unavailable, say exactly what remains unchecked.

When [reviewing the result](../../../techniques/production-planning.md#review-the-result), lead with any visible failure and its effect on the brief. Never invent intent or use style to dismiss a flaw. Give no allowance for difficulty, effort, AI involvement or SVG constraints. Keep uncertain findings open. Separate possible causes from observations, propose a specific correction and recheck the affected feature after any edit.

When the user keeps a version, [distinguish an accepted variation, a known defect left in place and a decision to stop refining](../../../WORKFLOW.md#record-the-users-judgment). Record only the stated scope in the [study notes](../../../templates/study.md#user-decisions). Respect a request to stop and preserve the original verdict on any unmet requirement.

For a new study, save the selected finished work, a viewing image and a [study note](../../../templates/study.md) together. When the work is an SVG, keep the final SVG including manual edits. For Canvas, capture a representative frame. Retain useful scripts as optional records. Capture the most useful visible change and one unresolved question. When a comparison explains a choice, use the optional [drawing decision](../../../templates/study.md#drawing-decision-optional) to connect intent, edit, result and decision. Record failures even when the cause or remedy is unknown.

Keep case-specific findings in the study. When a result recurs on another subject, update the relevant technique note with the comparisons and any limits. Label untested explanations as working hypotheses. Link new techniques from the index. When evidence changes future plans, [update the register](../../../CAPABILITIES.md#maintaining-the-register). Only explicit human acceptance supports Confirmed status. Keep private assessments out of public entries.

If a follow-up question is worth revisiting, add it to [Study ideas](../../../IDEAS.md) or extend an existing entry. Keep private examples, links and identifying details out of shared notes.

When a drawing reveals a reusable operation or a limitation in a shared helper, follow the [library maintenance guide](../../../library/README.md#maintaining-examples). Keep subject-specific geometry in the study. [Prioritize library improvements](../../../library/README.md#compatibility) even when they break compatibility. Test current examples and affected live features. Leave historical scripts and artwork alone unless the task calls for revisiting them.
