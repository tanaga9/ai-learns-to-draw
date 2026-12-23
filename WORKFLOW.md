# Standard production workflow

Use this sequence to take an original illustration from a brief to an editable work and a viewing copy. [Drawing as Code](DRAWING_AS_CODE.md) describes the practice. This guide sets out what to produce, what to check and [where to resume after a failed check](#where-to-resume).

**First ask whether the picture holds up on its own.** Inspect each candidate at delivery size before considering style or comparing versions. A better alternative can still fail. [Review visual quality first](#visual-quality-first).

**Default production route: Model-Assisted Cleanup (MAC) + Code Reconstruction (CR).** Use the reviewed guide for [cleanup](techniques/model-assisted-cleanup.md#cleanup-backends) with ImageGen by default or Forge Neo when selected, evaluate the result and redraw every adopted part in code. [Direct DaC has a narrower role](#route-choices-and-exceptions).

**Default art direction: [Refined Anime](styles/refined-anime/README.md).** Aim for a cool, stylish first impression with understated charm. Follow a different direction when the brief specifies one. Preserve the existing style in local edits. A technique study can isolate its question without adopting a full art direction.

## From brief to delivery

Read from top to bottom. The three roughs are parallel attempts. At 05, choose which layers to clean up together and which contacts must remain intact.

```mermaid
flowchart TB
    start([Start]) --> plan["01 · Plan the illustration"]
    plan --> layout["02 · Set the camera and composition"]
    layout --> brief["03 · Share the brief and anchors"]
    brief --> a["Subagent 1<br/>Rough A"]
    brief --> b["Subagent 2<br/>Rough B"]
    brief --> c["Subagent 3<br/>Rough C"]
    a --> blend["04 · ERS<br/>Blend the three roughs equally"]
    b --> blend
    c --> blend
    blend --> inspect["05 · Check and prepare the mean guide"]
    inspect --> model["06 · MAC<br/>ImageGen (default)<br/>or Forge Neo"]
    model --> judge["07 · Check the cleanup"]
    judge --> redraw["08 · CR<br/>Redraw adopted forms in code"]
    redraw --> assemble["09 · Assemble the layers"]
    assemble --> finish["10 · Refine line, colour and light"]
    finish --> review["11 · Review the whole and details"]
    review --> save["12 · Export and record decisions"]
    save --> done([Finish])

    classDef terminal fill:#334155,stroke:#1e293b,color:#fff
    classDef lead fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef sub fill:#dbeafe,stroke:#3b82f6,color:#172554
    classDef modelStep fill:#ffedd5,stroke:#f97316,color:#431407
    classDef cr fill:#f3e8ff,stroke:#9333ea,stroke-width:3px,color:#3b0764
    classDef check fill:#fef9c3,stroke:#ca8a04,color:#713f12
    class start,done terminal
    class plan,layout,brief,blend,assemble,finish,save lead
    class a,b,c sub
    class model modelStep
    class redraw cr
    class inspect,judge,review check
```

Green marks the lead's drawing and coordination, blue the independent proposals and orange the specialist pass. Purple marks reconstruction. Yellow marks review. Inspect each render throughout the process.

## Check parts and relationships throughout

Use [Hierarchical Goal Decomposition (HGD)](techniques/production-planning.md#hierarchical-goal-decomposition) within the existing steps. At 01–02, state the intended effect of the whole and identify any part or interaction that needs its own evidence. Add a reference or refine a tentative goal when the need becomes clear. Keep the original brief visible.

At 03–05, test relationships with rough neighbours in place. At 06–08, groups can progress separately through cleanup, evaluation and reconstruction. Check each return in a provisional composite, then check the editable redraw in the same context. Keep interacting forms together and follow the [guide and backend rules](#route-choices-and-exceptions) for each pass. At 09–11, revisit those relationships in the assembled scene and judge the whole independently.

## Visual quality first

At 07, 08 and 11, look at the whole picture before naming the style, explaining the method or showing a comparison. Does it stand as a finished illustration? For an isolated layer, judge it in a provisional assembly. Check the pose, expression, anatomy, contacts, composition and finish. An unconvincing result can fail even when the exact cause is unknown.

Record **pass**, **fail** or **uncertain**, and who judged it. On failure, return to the earliest affected step. If uncertain, seek the missing evidence or present the result as a draft. Only assess style fit after the picture passes this first check. Never turn a human rejection into a preference about style. Evaluate the redraw independently of its reference.

At 10–11, distinguish [a successful edit from a better picture](PHILOSOPHY.md#what-counts-as-improvement). Restore a required cue if the change loses it. Stop refining when the brief is met and the picture passes review. If you cannot judge a consequential difference, preserve both versions and report the uncertainty.

## Carry the style through production

- **01–05 · Plan and roughs.** Choose a clear silhouette, a focal point and a quieter cue for warmth. For example, give all three subagents the same upright stance and a glance toward a friend. Let each decide the exact lid curves. Check that the gesture survives the blend.
- **06–08 · Cleanup and redraw.** Describe the intended contrast in words alongside the guide. Compare the expression and emphasis before and after cleanup, then again after reconstruction. Apply the same criteria to direct drawing.
- **09–11 · Assembly and review.** Start with crisp contours, distinct shadow shapes and subtle gradients where useful. Check whether light, line weight and colour compete with the focal point. Use the [Refined Anime checklist](styles/refined-anime/review-checklist.md) at delivery size. Keep the treatments flexible.

## What to check at each step

| Step | Work and output | Before moving on |
| --- | --- | --- |
| **01 · Plan** | Write a [short plan](templates/drawing-plan.md) with the subject, [style](styles/README.md), delivery size and reference limits. [Define the goal](techniques/production-planning.md#define-the-goal) for the intended viewer. | Check [production and evaluation](CAPABILITIES.md#production-and-evaluation) separately. Pick the [most consequential uncertainty](techniques/perceptual-sensitivity-map.md), an early test and a fallback. |
| **02 · Compose** | Block in the silhouette, camera, value groups, lighting and layer order. Use [3D guides](techniques/3d-reference.md) for difficult spatial relationships when allowed. | Check the action at thumbnail size. Test weight, perspective and contact before detailing. Keep the design independent of mannequin proportions. |
| **03 · Propose** | Give [three isolated subagents](techniques/production-planning.md#starting-from-scratch) the same frame, anchors, pose and palette. Leave local choices open. Save each original rough. | Each pass must work without seeing the others. Check that the anchors align before combining. Record any limits on independence. |
| **04 · Blend** | Render in one frame and save the [ERS](techniques/ensemble-rough-sketching.md) mean with equal weights and no blur. | Compare A, B, C and the mean at matching scale. Identify disagreements and errors shared by all three. |
| **05 · Check the guide** | Prepare the mean for use as the cleanup guide. Preserve the original mean and test any needed local repairs on a separate copy. | Confirm that required relationships read in the guide, including which fingers cross a handle. Record the visible blocker and repair attempt if a [guide exception](#route-choices-and-exceptions) applies. |
| **06 · Clean up** | For [MAC](techniques/model-assisted-cleanup.md), submit the mean or its locally repaired copy as the input image to ImageGen or the selected backend. Save the returned lines, flats or lit image. | Verify the submitted image. Use [SMD](techniques/specialist-model-delegation.md) to specify fixed cues, permissible changes, rejection criteria and fallback. Keep interacting forms together. |
| **07 · Evaluate** | Compare each return with the guide and test overlaps in a provisional composite. Select the reference for each accepted part. | Reject changes that break identity, anatomy, contact, perspective or lighting. Record corrections to make during the redraw. |
| **08 · Reconstruct** | [Redraw](techniques/code-reconstruction.md#generated-outputs) every region retained from the generated image as editable marks, including backgrounds, shadows and effects. | Render without the generated files. Compare matching crops and the complete picture. Test and undo a local edit. Embedding or masking a PNG leaves this step unfinished. |
| **09 · Assemble** | Combine the editable layers and save the first assembly for comparison. | Check ownership of shared edges, occlusion, cast shadows, scale and light direction. |
| **10 · Refine** | Adjust focus, [line weight](techniques/linework.md), colour and highlights one decision at a time. | Compare at the same size against the goal from 01. Keep, revise or undo the change and explain what the viewer gains or loses. |
| **11 · Review** | Inspect the whole at delivery size, a thumbnail, native resolution and [sensitive crops](techniques/perceptual-sensitivity-map.md#inspect-and-correct-a-small-area) with surrounding structure. | Judge the picture on its own before checking style. Report unresolved defects and unverified judgments. A stylistic label cannot excuse a failure. Distinguish agent review from human acceptance. |
| **12 · Deliver** | Save the editable original, PNG or WebP preview and [notes](templates/study.md). | Reopen the work without generated references. Check the export size, visual result, provenance and sharing permissions. |

## Route choices and exceptions

- **Cleanup guide.** For an original illustration starting from scratch, use the unblurred equal-weight mean as the actual MAC input, including for ImageGen. When the mean obscures a brief-critical relationship, keep the original and test a local repair on a copy. Use another guide only if the repair still leaves a brief-critical problem or the brief restricts use or preparation of the mean. Record the visible problem, the repair attempted or applicable restriction, and the image actually submitted.

- **Cleanup backend.** At 01, plan for ImageGen unless Forge Neo is explicitly selected for local img2img. Before 06, follow the [backend selection rules](techniques/model-assisted-cleanup.md#cleanup-backends). Use the [shared img2img client](library/forge_neo/README.md) for Forge Neo. It is unsupported without a usable `private/forge-neo/PROFILE.md`. Preserve the guide and report an unavailable selection. Never switch backends or sharing scope silently.

- **Direct DaC.** Reserve a full direct pass for an explicit request, a controlled comparison or an exercise that excludes model help. Record the reason. Direct edits, construction aids and supporting marks remain available throughout.
- **Both backends.** Once a generated result contributes to production, 08 is required for all adopted material, even a small correction. Work in sections if useful. Keep generated references separate from the deliverable.
- **Standalone experiment.** A test that ends with the raster and has no further production may stop at 07. Save the evidence and limits. If the work resumes, complete 08 for the adopted material first.
- **Existing work or constrained study.** For a local correction, enter at the affected step and preserve the rest. For a supplied reference, start with the relevant structure checks. Respect restrictions on reference use, delegation and independent drawing. Record any skipped rough or blend and the reason.

## When to reconsider the default

As of December 2026, plan to use MAC + CR through at least the end of 2029. This is a working estimate for this project. No date predicts when direct drawing will be reliable.

If an agent sees credible improvement during planning, read the current date from a clock and record it. From **2030-01-01** onward, the agent may propose a targeted change using the [capability review](CAPABILITIES.md#reviewing-direct-dac). If the date is unavailable or the evidence is weak, continue with the default. The date and agent confidence alone never change the workflow. Keep this route until the user approves a revision.

## Where to resume

Find the earliest version that introduced the problem. Return to that step, preserve unaffected work and repeat the affected checks through delivery. Keep the original and revised views at matching scale.

| What failed? | Resume at | First action |
| --- | --- | --- |
| The picture fails as a whole | 05, 07, 08 or 11 | Compare the guide, cleanup, redraw and assembly to locate the first failure. If unclear, record the rejection and test one suspected cause. |
| Composition, camera or pose | 02 | Recheck the silhouette and spatial guide. |
| The roughs lack useful alternatives | 03 | Clarify anchors and reopen the disputed choice for independent passes. |
| Misregistration or unequal weights | 04 | Check frame, dimensions and the averaging operation. |
| Anatomy or contact already fails in the guide | 05 | Check the landmarks and supporting structure against permitted evidence. |
| An img2img pass ignores or crops the guide | 06 | [Check the actual input](techniques/model-assisted-cleanup.md#check-an-img2img-pass), resize mode and frame before tuning the prompt. |
| Cleanup departs from a sound guide | 06 | Narrow the delegated change or repair the guide. Recheck at 07. |
| A contour aligns but the expression changes in the redraw | 08 | [Compare edge softness](techniques/code-reconstruction.md#preserve-edge-softness) and visible stroke length at matched scale. Keep confirmed landmarks fixed. |
| The redraw loses a feature or still needs the raster | 08 | Compare the isolated marks with the source and rebuild missing forms. |
| A seam, overlap or contact fails only after assembly | 09 | Inspect stacking order, masks and edge ownership. |
| The parts match their targets but the interaction reads incorrectly | First affected step | Compare the pair across layout, guide, cleanup, redraw and assembly. Revisit the choice of target if needed. Recheck the interaction and the full scene. |
| The intended impression is lost | 01, 05, 06, 08 or 10 | Clarify an unclear brief at 01. Otherwise compare guide, cleanup, redraw and finish to locate the first change in expression or emphasis. |
| The edit meets the criterion but viewers repeatedly reject the result | 01 | Revisit the criterion against the original brief and feedback. Keep the rejected examples. [Test the revised criterion](CAPABILITIES.md#testing-a-review-criterion) on new work before relying on it. |
| Line weight, colour or light distracts | 10 | Isolate the treatment and compare it with the previous version. |
| The export alone differs from the reviewed picture | 12 | Check bounds, fonts, dependencies and renderer settings. Recheck the exported image at 11. |

## Working files

Choose the project folder at 01, before assigning roughs or running scripts. At 12, check the saved paths and links. Use `studies/` for experiments and `artworks/` for independent work. For [private work](#private-workspace), place the example below under `private/`. Create folders only when used.

```text
artworks/<title>/
├── plan.md
├── rough/       # A, B, C, unblurred mean and chosen guide
├── cleanup/     # Permitted references and provisional composite
├── src/         # Optional production scripts
├── artwork.svg
├── artwork.png
└── README.md    # Decisions, comparisons, credits and limits
```

The saved SVG includes final hand edits. A production script is optional and may not reproduce them. For Canvas experiments, save a representative frame. For public projects, keep temporary renders in `scratch/` and extra exports in `exports/`.

### Private workspace

Read `private/AGENTS.md` for local rules and `private/README.md` for the project index when available. Both are Git-ignored. On a fresh checkout, use the same layout and create directories as needed.

Reserve the root of `private/` for those two files and six categories. Use `artworks/<title>/` for pictures, `studies/<question>/` for standalone experiments, `references/` for originals, `publishing/` for article materials, `notes/` for general notes and `forge-neo/` for local backend configuration. Keep `private/forge-neo/PROFILE.md` at its [designated location](techniques/model-assisted-cleanup.md#forge-neo-profile).

Keep versions, comparisons, temporary renders and exports inside the owning project. Give each contributor an explicit output path. Update the local index when a project is added or moved. Share only cleared files.
