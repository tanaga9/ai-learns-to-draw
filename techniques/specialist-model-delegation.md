# Specialist Model Delegation (SMD)

[Standard workflow](../WORKFLOW.md) · 01–11 · Decide what to delegate and how to evaluate it

**Specialist Model Delegation is a drawing strategy within [Drawing as Code](../DRAWING_AS_CODE.md#production-framework).** The lead agent asks a model suited to a particular visual task for a proposal or a finished part. The lead keeps responsibility for composition, selection, integration and review. Use the strategy for a drawing decision such as a silhouette, gaze, lighting or line treatment.

## Choose the smallest useful task

Start with the [goal](production-planning.md#hierarchical-goal-decomposition). A 3D construction check may settle a question without delegation. If the goal concerns an interaction, include enough context to judge both sides. A model’s proposal becomes a target for reconstruction only after the lead selects it for a specified purpose. Check the resulting scene separately.

Check [production, evaluation and correction](../CAPABILITIES.md#production-evaluation-and-correction) for the specific feature. A model that produces attractive alternatives may also change the pose during a repair. Pick a specialist for the visible result you can test. When its suitability is unknown, try a small permitted sample before committing a layer.

| Purpose | Example request | What the lead does with the return |
| --- | --- | --- |
| Consultation | Show how light could fall across a folded sleeve. | Inspect the suggestion and record which cues informed the drawing, even if no pixels are kept. |
| Exploration | Propose two fringe silhouettes around the same face. | Compare them at delivery size. Keep either, combine selected ideas or reject both. |
| Resolution | Resolve competing cuff lines while preserving the wrist angle. | Check the overlap against the hand and sleeve before adopting a contour. |
| Production | Clean up a flat-colour background behind a fixed figure. | Check perspective, edges and colour in the composite. If reconstructed, check the rebuilt background without the generated reference. |

When [starting from scratch](production-planning.md#starting-from-scratch), the lead normally commissions three independent subagent roughs and saves their [ERS blend](ensemble-rough-sketching.md). Separate sessions can share a model family. Use the [reviewed Rough Mixer selection](ensemble-rough-sketching.md#choose-a-mix) for Stage 1 cleanup and follow the [layer guide procedure](model-assisted-cleanup.md#prepare-layer-guides) for separate passes. Test needed local repairs on a copy first and follow the [guide exceptions](../WORKFLOW.md#route-choices-and-exceptions).

[MAC](model-assisted-cleanup.md) delegates cleanup to the [selected backend](model-assisted-cleanup.md#cleanup-backends). The lead may keep a reviewed raster or [reconstruct regions that need editable marks](code-reconstruction.md#generated-outputs). Record which output and source material were used.

## Explore a missing effect

A failed attempt tells us what happened with the tested inputs. To investigate a model's ability to draw a particular effect, define a small comparison within the [approved route and scope](../WORKFLOW.md#who-decides). Check the permissions for each input and destination. Use the [text-only comparison rules](model-assisted-cleanup.md#text-only-comparison) when applicable.

1. **Locate the gap.** Describe one visible relationship and one feature to protect. For a glazed cup the bright patch might need to narrow around the handle while the grip and rim stay intact. Use the [material checks](materials-and-lighting.md#diagnose-a-material) for surface questions.
2. **Describe the result in different ways.** Separate the object, material, response to light or force, visible shape of the effect, surrounding influences and specific parts. Decide which descriptions apply. A material name alone may leave the treatment of a small attachment open.
3. **Explore, then isolate.** During exploration try a coherent combination. When one looks promising, return to that exact baseline for each omission, addition or change of emphasis. Keep unrelated wording, guide, framing, model stack and sampling controls fixed where supported. Compare the same explicit seeds across conditions. If repeatability matters, repeat the pairs on fresh seeds within the agreed budget.
4. **Check the actual returns.** [Group the recorded settings](../library/image_metadata/README.md#compare-a-folder) and check for confounds. Record target gains, losses in protected features and misses across the full set. A shared seed can still give a different pose. Compare corresponding features in context if they moved. Reserve a causal claim for the difference the test isolates.
5. **Choose the next operation.** [Diagnose the result](#diagnose-a-model-return) before another trial. When the broad effect works and only a boundary or amount needs adjustment, try a reversible local edit on an eligible source. Follow the [retry limit](../WORKFLOW.md#when-to-stop-retrying) and keep comparison-only images separate from production.

## Diagnose a model return

Compare the return with the actual input and the agreed target. If a fault was already in the guide, [return to its source](../WORKFLOW.md#where-to-resume). If a crop or changed view hides the feature, mark it unassessable and record the framing change separately.

| What happened? | Example | Next test within scope |
| --- | --- | --- |
| No visible change at the target | The handle still merges with the cup. | Check the submitted inputs. If the change was present, try describing the light gap between the two contours. |
| The effect appeared elsewhere | The rim brightened while the handle stayed dark. | Locate the effect relative to a landmark. If the rest passes, consider a masked repair with enough context to judge the join. |
| A visual cue became a new object or marking | A reflected window appears as a window painted on the cup. | Describe how the pale patch narrows around the curve. Test removing the object name separately. |
| The form or composition changed | The handle grew or the cup turned to reveal it. | Check the original view and grip. If they worked, restore that version and [compare local corrections](corrections.md#compare-correction-layers). If the construction fails, revisit it before changing the finish. |
| The target improved at a protected feature's expense | The handle reads clearly but a finger loses contact. | Record both findings. Reject the whole if it breaks a requirement. On an eligible baseline, try a smaller edit that preserves the contact. |

Several findings may apply to one image. Describe what changed before suggesting a cause. A new marking after a wording change is a reason to test that wording. It does not establish which word caused the marking. Record [the evidence and next decision](../templates/study.md#drawing-decision-optional), including a decision to stop. If a repair repeats the fault, [consider the structure](corrections.md#when-the-same-fault-returns).

## Before and after the handoff

1. **Check the brief.** Respect restrictions on references, generated imagery, sharing and reuse. Consultation also counts as reference use. Keep the skill being tested in an unaided study with the artist. Record any departure from the planned route.
2. **Define the choice.** Keep the original rough. Name the allowed change, fixed landmarks and visible reason to reject a candidate. Supply enough context to judge the relationship. Resolve conflicting anatomy, contact or direction before sending the rough.
3. **Check the return.** Compare the same bounds and scale with the input. Inspect the [sensitive detail and its support](perceptual-sensitivity-map.md#compare-landmarks), then the whole at delivery size. Use a permitted reference, construction or relevant human feedback where evaluation is uncertain. More generated versions cannot verify a disputed joint.
4. **Decide and record.** Keep, revise or reject the proposal. Restore the earlier drawing or use a supported alternative if a critical check fails. If no check is available, report the unresolved feature. Record the task, model if known, evidence, decision and any borrowed geometry or pixels in the [study note](../templates/study.md). Keep private inputs and derived images within the same publication boundary.

## Example · A hand holding a cup

The lead can construct the cup and handle but has little evidence for drawing a bent thumb or judging its contact. First check a permitted grip reference and mark where the thumb crosses the handle. Keep the cup rim, wrist axis and contact points fixed. A specialist may suggest how the cuff folds around the wrist. Include the handle and fingers in the crop so a changed grip is visible.

Reject a beautifully inked cuff if it hides the contact required by the brief. Restore the original wrist and try a simpler cuff. If the grip remains uncertain, record it separately. A successful fold study establishes no evidence of unaided hand construction.
