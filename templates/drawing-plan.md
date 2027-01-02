# Drawing plan · Title

Use only the prompts that affect the work. A short plan can live in the [study notes](study.md) or the working conversation. See [planning examples](../techniques/production-planning.md#same-subject-different-plans).

**[Workflow](../WORKFLOW.md)** — Which [purpose](../workflows/README.md) leads? Which secondary checks apply? Where does this work start and end? For an original illustration, plan MAC and review, then choose raster or editable delivery. For a correction or experiment, name the narrower scope and why.

**[Working files](../WORKFLOW.md#working-files)** — Is the work public or private? Which project owns it? Where should each contributor save their outputs? Keep private paths in the local plan.

**[Project State](../library/project_state/README.md) (if used)** — Which goal ID should the next agent open? Which artifact revisions and open questions need to survive the handoff?

**Intent** — Study or artwork? Who is the picture for? What should they notice or feel at delivery size? Which pose, framing or other constraints must survive? Where are you guessing about the audience?

**[00 · Visual Brief](visual-brief.md)** — What is already agreed? Which [Visual Development Board](../techniques/visual-brief.md) page, snapshot and user guides define the intended result? Which required cues, freedoms and exclusions will the roughs share? Which images may contributors see?

**[Priorities](../techniques/visual-brief.md#priorities-and-visible-evidence)** — What must survive? How would a plausible error change the reading? When can you check it? Record essential exclusions, trade-offs and flexible details.

**[Concept comparison](../techniques/concept-board.md) (if needed)** — What was tried, what did a reader infer, which sketch was selected and what remains untested? Which cue must be legible at narrow width?

**[Direction approval](../WORKFLOW.md#from-brief-to-delivery)** — Which choices are fixed? What work does the recorded decision cover? When using 3D, identify the chosen render and its separate approval. [Verify on resume](../WORKFLOW.md#who-decides).

**[Layout choice](../techniques/3d-reference.md#when-to-use-3d)** — What does the 2D layout already settle? If 3D is required or needed, which spatial question will it answer and which parts must be modelled?

**[Figure checks](figure/brief.md) (if applicable)** — Identify the design cues, pose, support and any provisional mannequin features. For another subject, name its defining relationships.

**[02 · Return to the same board](../techniques/visual-brief.md#return-to-the-board-at-02) (3D)** — Identify the 00 page, the approved render ID and revision, and the saved comparison. What did the user mark or say? What stays fixed, what should the artists redraw and which choices remain open? Record any renewed approvals and link the updated rough brief.

**[02a · Direct 3DCG preview](../techniques/3d-reference.md#direct-cleanup-preview) (optional)** — What would a preview clarify before the roughs? Which approved camera render may the selected backend receive? Which matched crops would reveal a change in support or expression? What should the roughs clarify?

**[Text-only comparison](../WORKFLOW.md#optional-text-only-comparison) (optional)** — Which question warrants a separate run? Matched settings or exploration? Record the permitted tool, shared controls, allowed changes, trial limit and stopping condition. Keep these results out of the independent roughs.

**[Hierarchical Goal Decomposition](../techniques/production-planning.md#hierarchical-goal-decomposition)** — Start with the next [goal](../GLOSSARY.md#reading-a-workflow) you can test. The overall effect can remain tentative. Use the stage and goal ID from the workflow where available. Add a row for each independently testable goal, including repeated instances such as separate roughs. Judge the whole independently at delivery size.

If a choice belongs to the user, [plan the comparison or control](../techniques/production-planning.md#help-the-user-decide) that would help them decide. What can the agent verify before asking? What stays fixed while the user explores? Record any required approval separately from the choice.

| Stage and goal ID | Scope | Intended outcome | Criteria | Source and limits | Agent check | Reopen if… |
| --- | --- | --- | --- | --- | --- | --- |
| … | Local · one feature | … | … | … | … | … |
| … | Relational · parts seen together | … | … | … | … | … |
| … | Global · whole picture | … | … | … | … | … |

**[Goal for a revision](../techniques/production-planning.md#define-the-goal)** — What visible change would help? What must survive? What would make you undo the edit, try another approach or stop?

**[Capabilities](../CAPABILITIES.md#production-evaluation-and-correction)** — For the feature most at risk, who can draw it, who can recognise a fault and who can correct it while preserving the rest? Record evidence or uncertainty for each. Which [earlier case](study.md#correction-cases) suggests a test?

**[Independent critique trial](../techniques/corrections.md#independent-critique)** — What ambiguity or recurring fault warrants a fresh reading? At which stage? Who may see the render, what will you withhold and how will you check the observation if isolation is unavailable?

**[Style](../styles/README.md)** — Which treatment fits the brief? Which cues should the roughs, cleanup and redraw share, and what can vary?

**Deliberate departures** — Before drawing an exaggeration, what effect do you want? What visible outcome would count as a failure even if the exaggeration is intentional?

**Starting point** — Which [capability](../CAPABILITIES.md) or accepted drawing applies? What changes this time?

**[Drawing as Code](../DRAWING_AS_CODE.md)** — Which mark, shape or relationship should you be able to change independently? What would you look for in the render to decide whether to keep the edit?

**[02–07 · Shadows](../techniques/materials-and-lighting.md#shadows-in-the-rough) (lit roughs)** — Which surfaces turn away from the key light? Which cast directions, receiving surfaces, contacts and gaps must survive the blend and cleanup? Would a [Blender pass](../library/mannequin/scene-builder.md#lighting-guides) clarify a specific overlap?

**[03 · Starting from scratch](../techniques/production-planning.md#starting-from-scratch)** — What goes into the [common rough brief](rough-brief.md)? For a figure, which design cues and landmarks must survive the pose? Where does the brief call for more or less than [moderate detail](../techniques/figure-drawing.md#default-detail-for-colour-roughs)? Link a [Character Design Sheet](character-design.md) if useful. What choices remain open to three independent artists? Where will you save the three originals and their unblurred equal-weight blend? What will you compare across all four? Record any exception.

**[04–05 · Rough Mixer](../techniques/ensemble-rough-sketching.md#choose-a-mix)** — Which three source versions, equal mean and page revision belong together? Record the user’s choice or delegation, settings and reviewed full-size PNG. Does the chosen mix preserve the required cues?

**[Cleanup backend](../techniques/model-assisted-cleanup.md#cleanup-backends)** — For each pass, ImageGen (default) or explicitly selected Forge Neo? May this backend receive the guide and all visible context? For Forge Neo, is the private profile usable? If unavailable, record the blocker and keep the guide. Omit connection details, model settings and prompts.

**[img2img check](../techniques/model-assisted-cleanup.md#check-an-img2img-pass) (if used)** — Which guide did the lead verify for submission? How will its framing survive resizing? For a comparison, which inputs stay fixed and which vary together?

**[Stage 1 exploration](../techniques/model-assisted-cleanup.md#explore-stage-1-candidates) (optional)** — What may be redrawn? What must survive? Where supported, how will you vary seeds at the starting strength? Which loss would justify a lower strength with matched seeds? How will the user compare whole images? When will you stop?

**[Production route](../DRAWING_AS_CODE.md#production-framework)** — Which parts need a shared pass? For Stage 1 of original work from scratch, submit the selected Rough Mixer guide, a locally repaired copy or a [layer guide](../techniques/model-assisted-cleanup.md#prepare-layer-guides). How does each input map back to the selected full frame? If using another Stage 1 guide or skipping cleanup, which [exception](../WORKFLOW.md#route-choices-and-exceptions) applies? Record the repair tried or restriction and the actual input.

| Part or group | Guide selected at 05 | Cleanup backend and planned raster or editable output | Evidence needed before assembly or delivery |
| --- | --- | --- | --- |
| … | … | … | … |

**[Specialist Model Delegation](../techniques/specialist-model-delegation.md) (if useful)** — What visual decision needs help? Which model fits it, and what may it see or produce? Is the return for consultation, exploration, a local decision or a layer reference?

| Drawing task | Lead keeps fixed | Specialist may change | Reviewer and rejection test | Fallback |
| --- | --- | --- | --- | --- |
| … | … | … | … | … |

**[Ensemble Rough Sketching](../techniques/ensemble-rough-sketching.md) (if used)** — How many independent passes? What frame, anchors and colour cues are shared? What must vary freely? How will you isolate the passes and combine them equally? Which disagreement would require a structural check? For a study, choose the single control in advance.

**[Model-Assisted Cleanup](../techniques/model-assisted-cleanup.md) (default)** — Which rough and inputs may the model see? What must stay fixed and what may it correct? Which parts stay under direct control?

**[Optional finishing pass](../techniques/model-assisted-cleanup.md#optional-finishing-pass)** — Can the intact Stage 1 image go to final review? If a second pass would help, what should improve, how will the model preserve the selected frame and what would make you keep Stage 1?

| Pass | Return and background | Shared anchors, light and overlap | Reject or repair if… |
| --- | --- | --- | --- |
| … | Lines, flats or lit colour · opaque or transparent | … | … |

**[Code Reconstruction](../techniques/code-reconstruction.md) (if used)** — Which marks need editing, and which source version, crop and scale will you use? List every layer and effect if the deliverable must be entirely vector. What is the candidate raster if a redraw is optional?

**[Fidelity check](../techniques/code-reconstruction.md#locate-a-change)** — Which expression, contact or soft edge is most vulnerable? What may be deliberately simplified? Which crop and wider view will distinguish cleanup changes from redraw losses?

**Reconstruction check (if used)** — Can the rebuilt marks render without the source? Which raster regions remain? For fully vector delivery, does the whole work render without raster references? What edit will you try and undo? Which matched views will show the isolated part, its surrounding structure and the complete picture? What would make you redraw a larger area?

**[Finish options](../techniques/finish-board.md#decide-what-to-keep) (if needed)** — What user feedback would prompt a different base model or a local mix? Which guides and models are authorized? Which versions, crops and Mood Board cues will the user compare? Could a treatment be rebuilt if the parts do not align? Which embedded images must stay in the working file only?

**[Interactive finish](../WORKFLOW.md#choose-parts-and-tune-the-finish) (if useful)** — Which parts can switch independently? Which must stay together? Which effects would benefit from sliders? For [materials and lighting](../techniques/materials-and-lighting.md), where should a highlight turn or break? List fixed choices, units, useful limits and the detail view that will reveal unwanted changes. Which canvas masks and paint groups can [Finish Studio](../library/python-svg/drawing/STUDIO.md) reuse?

**Assembly (if layered)** — Which contacts stay together? Which layer owns each shared edge? What will you compare between the first composite and the final render?

**[Shape uncertainty](../DRAWING_AS_CODE.md#shape-uncertainty)** — What must stay fixed? Where do you want a softer edge, and where do you need different shapes or positions? Which choice can wait for cleanup? What evidence will settle it?

**Main risk** — Which part could undermine the picture even if every proposal agrees? For a study, what will change and what stays fixed?

**[Perceptual Sensitivity Map](../techniques/perceptual-sensitivity-map.md)** — Use one line per critical relationship or mark the rough directly. Include a small supporting cue if losing it would change the action. Leave unsupported predictions open.

| Relationship | Where might attention go? | What change might be noticed, and when? | What could become unclear or misleading? | Early test or reference |
| --- | --- | --- | --- | --- |
| … | … | … | … | … |

**Inspection views** — Which tight crop isolates the issue? Which [local landmark](../techniques/perceptual-sensitivity-map.md#compare-landmarks) in the wider view helps distinguish a shift of the whole form from a change within it? What should stay unchanged at delivery size?

**References and reuse** — Which permitted photo, model, drawing or existing paths will inform which decision? What will be invented? Note any restrictions on viewing or sharing.

**Early check** — What will you draw first? What visible result would make you revise it before adding detail?

**[Visual quality first](../WORKFLOW.md#visual-quality-first)** — At 07, did the requested treatment preserve the structure? At 08, do visual fidelity and editability hold? At 11 and for any earlier finished candidate, does the picture stand on its own at delivery size? Record scope, reviewer and pass, fail or uncertain. Which step needs another pass?

**Style comparison (if needed)** — Among passing versions, which better fits the requested style? What cue carries that impression? What evidence is there about viewer preference, if any?

**[Fallback](../WORKFLOW.md#where-to-resume)** — Which step will you return to, and which checks must you repeat? If that check fails, what will you change while preserving the intent? Which challenge must remain visible? What new hypothesis justifies a retry, and [when will you stop](../WORKFLOW.md#when-to-stop-retrying)?

**[Separate findings](../library/visual_review/quality.md)** — Record picture quality first, then brief, structure, applicable style, editability and each Must with evidence. Keep the agent's assessment, technical checks and user response distinct.

**[Redraw comparison](../techniques/code-reconstruction.md#keep-improvements-by-part)** — Pin source and candidate. For each control record the gain, protected detail, effect, evidence and restore value. Which parts deserve a combined trial? What remains uncertain?

**Final check** — [Judge the whole](../techniques/production-planning.md#review-the-result) at delivery size against the original intent. After independent review, does the combined effect still fit the agreed Visual Brief? Did any successful local change weaken the scene? What should you keep, reopen or undo? Which judgments still need human feedback?

**[Delivery](../WORKFLOW.md#working-files)** — Which raster or editable deliverable was selected and by whom? Where will you keep it, any alternatives and the decision notes? Which references and intermediates must stay private?
