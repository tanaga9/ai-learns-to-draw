# Drawing capabilities

Use this register to choose a starting point for a [drawing plan](templates/drawing-plan.md). Match the subject, viewpoint, technique and viewing size to the evidence. A working brush can still produce an unconvincing drawing.

## Reviewing Direct DaC

The working assumption for original finished illustrations is that unaided direct drawing is unreliable. The lead can also miss serious defects or lose a good feature during a repair. [Review each delivered candidate independently](WORKFLOW.md#visual-quality-first), including any redraw.

For a proposed change, compare both routes on several subjects and poses using the same rough per pair, brief, framing and output size. Show each result on its own before revealing the method. Record human judgments of whether each picture holds up, including failures and disagreements with the agent. Compare style only among passing results. Include the cleanup separately to identify losses in reconstruction. Propose only the scope supported by repeated human acceptance. A single preference or a model release is insufficient.

## Evidence for assisted work

Assess the usefulness of a step separately from the finished picture. A layout can settle occlusion without being a finished image. A preview can reveal a risk even when every return is rejected. In the [study](templates/study.md), link the evidence for each decision and state what would remain unknown without a matched alternative. An accepted final alone cannot establish that every step was necessary.

For [text-only comparisons](WORKFLOW.md#optional-text-only-comparison), distinguish a single successful example from repeatability. Record the full set of attempts, how the example was chosen and any changes to the search budget. Track the ability to detect a changed action, structure or effect separately from the ability to draw it. Follow the [register rules](#maintaining-the-register) before generalising beyond the study.

Record separately whether a backend completed a pass, the cleanup preserved the brief, the redraw retained the important visual cues, and the requested edit worked. A successful render or a reversible edit establishes only the tested operation. To investigate whether one cleanup is easier to reconstruct, compare redraws at a shared quality target and record correction passes, time and unresolved losses. A single pair cannot establish a ranking. See [backend comparisons](techniques/model-assisted-cleanup.md#comparing-backends).

To compare reconstruction by different agents or models, give each the same source, editability requirements, permitted tools and output size. Judge each result independently, then compare against the source and collect human feedback. A preference between a cleanup and one redraw establishes a result for that pair. A model that did not complete the same task remains untested.

When [checking parts of a picture separately](techniques/production-planning.md#hierarchical-goal-decomposition), record who selected each reference and what they endorsed. Reproducing a selected expression gives evidence about reconstruction. Choosing the right expression for an interaction and predicting whether viewers will like the full scene each need separate evidence.

## Production, evaluation and correction

Assess three capabilities separately for each important drawing decision. Name the artist, reviewer and editor, even when one agent plays all three roles. Record what each saw and what help they received.

- **Production** — Can the artist or agent construct the required form under these conditions? Distinguish independent drawing, model-assisted work and reconstruction.
- **Evaluation** — Can the reviewer detect a relevant failure and distinguish it from an acceptable variation? Specify the reviewer, viewing size, available cues and basis for checking the verdict.
- **Correction** — Given a specific fault, can the editor fix it while preserving the agreed cues and the whole picture? Identify the diagnosis supplied, the operation tried and any regressions. A prompted fix gives no evidence of unaided detection. An untouched first pass leaves correction untested.

### Production and evaluation

Use these two questions to choose a starting point. Plan separately for a repair if one becomes necessary.

| Production supported? | Evaluation supported? | Plan for this feature |
| --- | --- | --- |
| Yes | Yes | Draw directly and inspect the result in context. |
| No | Yes | Try permitted references or [specialist proposals](techniques/specialist-model-delegation.md). Set the rejection test first. |
| Yes | No | Keep the drawing editable. Arrange a separate check against construction, a matching reference or human feedback. |
| No | No | Establish a way to check the relationship first. Use a supported view if the brief permits it. Keep any unresolved judgment explicit. |

“Supported” depends on the task and its consequences. An observed effect may justify a rough trial while a critical contact still needs independent evidence. Missing evidence leaves a capability unverified.

### Test a correction

Start from a saved failing version. Fix the viewing size, target, protected relationships and assistance allowed. Judge the result on its own, then compare the same views. In the [case record](templates/study.md#correction-cases), separate the local effect, preservation and whole-picture judgment. A clearer grip that stiffens a required relaxed wrist fails the correction. A successful repair can still leave an unrelated problem open.

For repeated tests, give editors the same starting versions, diagnosis and attempt budget. Report fixes that preserved the required cues, unresolved faults, regressions and uncertain outcomes over all assigned cases. Count a regression even if a later attempt repairs it. Test unaided detection separately **before** giving the diagnosis. If repair evidence is weak, keep the original and test the smallest reversible change first.

## Evaluating conceptual illustrations

For an [editorial or conceptual image](workflows/conceptual-illustration.md), distinguish invention, depiction and the reader's inference. Keep the intended reading, an alternative interpretation and an agent prediction beside the [reading record](templates/concept/reading.md). Record which words appeared with the image. A client's preference or a successful rendering of all objects leaves comprehension untested until a reader supplies an interpretation.

## Evaluating concept diagrams

For a [concept diagram](techniques/concept-diagrams.md), specify the behaviour, the artist's inputs, the production route and the viewing size. Separate three questions when planning a study.

| Capability | Test | Limit of the evidence |
| --- | --- | --- |
| Invent an explanation | Compare [candidate mechanisms](techniques/visual-metaphor.md#look-for-different-mechanisms) and record which ideas the brief or examples supplied. | Several finishes can represent one idea. A repeated choice alone cannot establish why it recurred. |
| Draw the rule accurately | Use the visible parts to demonstrate a change and check for a forbidden action. Repeat at delivery size. | A construction check can establish physical feasibility. How a reader interprets it remains open. |
| Predict a reader's interpretation | Record the agent's prediction before collecting [first readings](techniques/concept-diagrams.md#read-it-at-the-size-people-will-see). Compare predicted successes and errors with the actual responses. | A reviewer who knows the rule can miss an ambiguity. Approval and visual appeal answer separate questions. |

Record evidence for each capability separately. Keep untested claims [Unverified](#how-much-can-a-plan-rely-on). Before extending a finding to new subjects, repeat the test on a different relationship with comparable input restrictions and viewing conditions.

## Testing a review criterion

Use this optional study to test [whether an agent can recognise an improvement](PHILOSOPHY.md#how-we-test-a-goal). A criterion should describe an effect a viewer can judge. A measurement can help locate a change, but it cannot establish that the change helped.

1. **Set the test.** Choose a fresh picture that did not shape the criterion. State the intended effect, what must survive, the viewing size and what result would count against the criterion.
2. **Record the agent’s judgment.** Inspect each version [on its own](WORKFLOW.md#visual-quality-first). Among passing versions, predict which fits the intended style better and why. Record the prediction before seeing feedback.
3. **Collect independent judgments when available.** Show the same images at the same size without revealing the agent’s verdict or which version is newer. Ask viewers familiar with the style to judge each picture first. For passing versions, ask “Which better captures the intended style?” and “Which do you prefer?” Allow ties, uncertainty and rejection of both.
4. **Check the prediction.** Compare answers to the same question. Retain misses and disagreements, including cases where the preferred image was less faithful to the style. If the criterion keeps favouring rejected edits, revise it and try a new picture. Record missing feedback as unverified.

Record the conditions in the [study notes](templates/study.md). Agreement on one pair supports a narrow observation. It cannot establish a community-wide preference or confirm that the agent will recognise the effect on a new subject.

For repeated trials, choose one [visual review question](docs/visual-review-benchmark.md#choose-a-question) and its reference judgment before selecting works. Measure recognition of exceptional work separately from detecting defects. A predicted grade and the reason for it need separate evidence.

When [comparing review methods](docs/visual-review-benchmark.md#8-comparing-review-methods), check recognition of comparable quality and recognition of a genuine advantage separately. If viewers always tie, report how often the method invented a preference and leave direction untested. A gain over ordinary review needs evidence beyond a constant response. Keep a method experimental until it succeeds on held-out families under the stated conditions. Record human acceptance separately.

## How much can a plan rely on?

- **Confirmed** — A person explicitly accepted the named result under the stated conditions. Reuse within those limits. A new pose or scale may need another check.
- **Observed** — A saved comparison shows a specific effect. Try it in the rough and check the result at delivery size.
- **Unverified** — Evidence is missing, conflicting or outside the task's conditions. Find support, test the difficult part early or choose a simpler approach that preserves the brief. Treat unlisted capabilities this way too.

## Public evidence

Each status applies only to its named task and capability. An unlisted counterpart remains Unverified.

| Task | Capability | Status | Evidence and limits | Check on the next drawing |
| --- | --- | --- | --- | --- |
| Vary Canvas strand density | Production | Observed | [Reeds](studies/001-reeds/README.md) changed plume density with the framing fixed. The recorded comparison used one browser. | Check whether the silhouette still reads against the new background. |
| Separate a handle opening from a highlight | Production | Observed | In [First light](studies/002-ceramic-cup/README.md), removing a narrow band preserved the strip above the handle at 600 px. | Hide outlines and inspect the opening at delivery size. |
| Mix uniform and tapered strokes on fitted curves | Production | Observed | [Waves](library/python-svg/waves.svg) keeps rings and horizontal lines fixed while six sweeps taper at 820 px. | Check corners and contact points on the actual subject. |
| Place a swell along an SVG stroke | Production | Observed | [Faux G-Pen](studies/003-stroke-width/README.md) showed three swell positions at 420 px on open curves. | Test a representative bend before inking the full contour. |
| Preserve dry-brush gaps | Production | Observed | [Bamboo](studies/003-stroke-width/README.md#b--dry-brush-on-bamboo) retained broad channels at 600 px while some fine gaps faded. | Compare the export with the full-size mark. |
| Project selected 3D anchors into SVG | Production | Observed | The [Blender block](library/mannequin/README.md) keeps the same world points across four views and hides the far eye marker in profile. | Compare with the render, then hide guides and assess the drawing independently. |
| Construct a face at a new angle | Production | Unverified | No public comparison establishes an accepted range of turns or tilts. | Check the eyes, lower face and skull against a matching view before shading. |
| Connect a posed arm to a gripping hand | Production | Unverified | A visible outline alone provides little evidence about hidden joints. | Trace the shoulder-to-wrist path and check digit contact against a pose reference. |
| Detect structural errors by AI review | Evaluation | Unverified | Consistent verdicts alone cannot establish accuracy. | Compare with independent human judgments on the same features. Record disagreements. |
| Clarify a grip while preserving a relaxed wrist | Correction | Unverified | No matched repair here establishes both effects. | Compare the hand, wrist and whole gesture at the intended size. |

## Maintaining the register

For correction, cite the failed version, help supplied and preservation test. Confirm only the specific repair a person explicitly accepted. Keep failed attempts and counterexamples with the evidence.

A person accepting a finished image does not confirm that a reviewer can detect faults. For evaluation claims, record the original verdict before revealing the check, include acceptable cases as well as faults, and report misses and false alarms. Confirmation requires explicit human acceptance of the scoped evaluation result. Credit an assisted result to its actual production route.

Keep [sensitivity predictions](techniques/perceptual-sensitivity-map.md) in the plan. A viewer spotting a problem in a marked crop is evidence about that prompted view. Record the viewing task, size and cue alongside the response. Keep detection, preference and acceptance of the full image separate.

When evidence changes a planning decision, update the narrowest relevant row. Link a saved study or review, name the conditions and describe what failed or remains unknown. Record the scope of human feedback in the source note. A preference for the palette says nothing about the pose. Repeated AI approval cannot confer Confirmed status.

Apply the [artwork review criteria](techniques/production-planning.md#review-the-result) to the specific claim. A useful experiment can document a failed result. Never count a failure or an uncertain judgment as evidence of success by relabelling it as a stylistic choice.

If a later review contradicts a claim, narrow its scope or lower the status and keep the counterexample with the evidence. Keep private evidence and assessments in private notes. Publish only independently supported public claims here.

For a new commission or experiment, see [Planning a drawing](techniques/production-planning.md).
