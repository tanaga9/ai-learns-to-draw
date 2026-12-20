# Working in AI Learns to Draw

Write project material in English by default. Follow the user's language in conversation.

## Drawing as Code (DaC)

Follow [Drawing as Code](DRAWING_AS_CODE.md) as the project’s creative practice. Express visual decisions as explicit drawing operations. Choose the simplest way to control the marks that matter. Direct SVG edits are welcome. Follow the [visual feedback loop](DRAWING_AS_CODE.md#visual-feedback-loop). Inspect the rendered image yourself, revise against the brief and compare the new render with the previous one. Report any visual check you could not perform. Keep reusable operations in the library and subject-specific choices in the artwork.

## Drawing work

- When inventing an original picture from scratch, [start with three independent subagent roughs](techniques/production-planning.md#starting-from-scratch) in isolated sessions. Save the originals and their unblurred equal-weight blend before choosing a guide. Compare all four and prefer the blend for drawing or cleanup. Respect user restrictions and record why if you skip a pass, omit the blend or choose another guide. Model cleanup remains optional.
- Plan for [shape uncertainty](DRAWING_AS_CODE.md#shape-uncertainty). Name what stays fixed and what can remain open. Blur softens existing marks. Independent proposals can show alternative forms. Resolve conflicting anatomy or contact before delegating cleanup.
- Use the [production framework](DRAWING_AS_CODE.md#production-framework) to choose a route per layer. Plan construction aids, roughs, direct drawing or model cleanup, optional reconstruction and final review separately. Keep style and quality criteria consistent across routes.
- Choose a [style](styles/README.md) when the brief calls for one. For [Refined Anime](styles/refined-anime/README.md), preserve composure and understated charm together. Judge the combined effect at delivery size. Keep individual treatments flexible and one-off preferences local to the work.
- Use a [Perceptual Sensitivity Map](techniques/perceptual-sensitivity-map.md) when planning the rough. Distinguish likely attention, sensitivity to a particular change and its consequence for the brief. Test uncertain relationships with serious consequences early, including small or peripheral ones. A short note is enough.
- For a new drawing, check [capabilities](CAPABILITIES.md) and [plan the approach](techniques/production-planning.md). Preserve the challenge in a study. For finished artwork, prefer supported choices and test uncertain parts early. Keep the brief and reference restrictions intact. Use the [plan template](templates/drawing-plan.md) when helpful.
- Distinguish automated checks, AI visual judgments and human feedback. A passing test or an agent’s choice of version cannot establish human approval. Record what a person actually accepted before marking a capability Confirmed. Keep private evidence in private notes.
- For layered Python SVG work, use the [drawing tools](library/python-svg/drawing/README.md) where useful. Share geometry between a painted shape and its clip. Keep character construction and motif designs in the work. Check validation notes and inspect the rendered result.
- Default to [D, selective line weight](techniques/linework.md), for SVG linework. Choose a uniform width per mark for small, dense or rigid details. Use [Faux G-Pen](techniques/strand-groups.md#faux-g-pen) for expressive tapers before considering a filled outline. Use [Adaptive French Curve (AFC)](library/python-svg/linework/README.md) selectively to refine centre lines. Preserve landmarks, corners and pen lifts.
- Treat [kasure (dry brush)](techniques/strand-groups.md#kasure-dry-brush) as a drawing technique. Use deliberate gaps to suggest movement or texture. Preserve intentional breaks during cleanup.
- Respect the brief’s reference limits. For independent drawing, design the composition and construct the forms yourself. Do not use a generated picture as a tracing shortcut. Identify any reused geometry, tracing or generated imagery in the study notes so readers can interpret the result.
- Check [production and evaluation](CAPABILITIES.md#production-and-evaluation) separately for critical features. Use [Specialist Model Delegation (SMD)](techniques/specialist-model-delegation.md) only for permitted drawing decisions. Define fixed relationships, allowed changes, a rejection test and a fallback. The lead checks and integrates the result. Record assistance even when used only as reference. Keep unsupported judgments open.
- Use [Ensemble Rough Sketching (ERS)](techniques/ensemble-rough-sketching.md) when several proposals for one composition would help. Fix the shared brief and anchors, isolate the passes and preserve each rough. Average equally in a common frame. Inspect disagreements and shared errors before direct drawing or MAC. Record limits on independence and any registration or blur.
- Use [Model-Assisted Cleanup (MAC)](techniques/model-assisted-cleanup.md) when the brief permits generated imagery and a model can help resolve a rough. Define fixed cues and allowed corrections before generation. Keep the composition and final integration under DaC control. Compare the return with the rough and the adjusted composite with the first assembly. Disclose generated layers and their editing limits. Keep the skill under study independent when the brief tests unaided drawing.
- Use [Code Reconstruction (CR)](techniques/code-reconstruction.md) to redraw a permitted reference or MAC output as editable marks. Choose full or selective reconstruction by the intended edit. Test the edit, compare matching crops and the assembled picture, and report what remains raster. Disclose the source even when the redraw is entirely vector.
- For an original composition, design the large shapes first. For a local correction, preserve the rest of the drawing. Inspect the rendered result at the intended size and zoom in on the changed area.
- Preserve the finished artwork, a representative PNG or WebP preview and the study notes. For SVG work the saved SVG is the editable artwork. For Canvas experiments save a representative frame. Keep useful production scripts as optional records. Use relative paths and keep local account details out of shared files. Preserve existing artwork and references unless the user requests their removal.
- For a new experiment, start with [the study template](templates/study.md). Record observations separately from hypotheses. For an informative comparison, use the optional [drawing decision](templates/study.md#drawing-decision-optional) to connect the intended effect, edit, visible result and choice. Link a technique note when the result might transfer to other work.
- Use the [drawing skill](.agents/skills/ai-drawing/SKILL.md) for the drawing workflow. Documentation-only tasks need no rendering unless they affect the displayed work.

## Artwork review

- When a feature shifts, [compare its position](techniques/perceptual-sensitivity-map.md#compare-landmarks) both on the canvas and relative to its support. Prioritize consequences for the brief. Agreement between drawings cannot establish correctness.
- For a suspected local fault, [inspect a tight crop](techniques/perceptual-sensitivity-map.md#inspect-and-correct-a-small-area), then widen it to check the supporting structure. Compare the edit at matching bounds and scale, then recheck the whole at delivery size. Separate spontaneous observations from findings after prompting or zooming.
- [Judge the visible result](techniques/production-planning.md#review-the-result) against the brief at delivery size. Give no extra credit for effort or difficulty. Apply the same quality standard regardless of AI involvement or medium, including SVG.
- Never excuse a defect as style or invent intent after seeing the result. State deliberate departures before drawing them and check whether they actually work.
- Report visible failures directly. Mark unresolved or unchecked features as uncertain. Record the evidence, a possible cause and a concrete correction to test. Preserve human criticism even when AI reviewers agree with each other.

## Publication boundaries

Keep three hand-picked studies in the project README. When adding a public study, update the [gallery catalogue](site/build.py) and check the [Pages preview](site/README.md). Change the README selection only when curating the picks.

Keep private studies in `private/`. When preparing public files, inspect the staged paths, text, links and previews for references to private work. Keep identifying details, derived previews and local paths out of public materials unless the user explicitly clears them for publication. Git ignore rules alone cannot prevent a disclosure in another file.

## Organization

Use studies/ for experiments, artworks/ for finished independent pieces, techniques/ for transferable notes and library/ for reusable tools. Create folders when they have content. Keep temporary renders in scratch/ and extra exports in exports/. These last two locations are ignored by Git.

Prioritize the [evolution of shared drawing tools](library/README.md#compatibility). Break compatibility whenever it improves the library. Historical scripts and Canvas experiments have no replay or regeneration guarantee. Do not require old APIs, bundled libraries, migrations or matching renders. Keep current examples usable and check affected live gallery features, including interactive controls.
