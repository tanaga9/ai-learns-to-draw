# Correct a drawing without losing what works

Use the [visual feedback loop](../DRAWING_AS_CODE.md#visual-feedback-loop) at the stage where a problem first appears. A consequential correction affects the reading, a required cue or a decision to keep or undo work. Routine adjustments can stay in the existing drawing notes.

## Independent critique

**Production trial.** Try this when the artist knows what an ambiguous gesture should mean, a fault keeps returning, or reviewers disagree about a required cue. Choose one question while a change is still possible. At 03, for example, a reviewer might see a hand hovering where the artist intended a grip. At 07, the same contact might disappear into shadow.

The lead first records a judgment without seeing the critique. Check the [applicable gate, sharing and delegation limits](../WORKFLOW.md#who-decides). Where delegation is permitted, assign a review-only agent in a fresh session without inherited conversation or access to production files. An unbriefed human reviewer can also give a first reading. Keep a solo study within its limits. If isolation or sharing is unavailable, record the limitation, use the usual lead review and leave independent detection untested.

Follow the [reviewer packet procedure](../docs/visual-review-benchmark.md#2-what-the-reviewer-sees). Send only the current step. Save the response before revealing more. Keep the revision mapping with the lead.

| Step | What the reviewer sees | What to record |
| --- | --- | --- |
| First impression | One whole render at delivery size under an opaque ID. Ask “What is happening? What do you notice first?” | The spontaneous reading and visible evidence. Withhold the brief, source code, history, other versions, expected fault and artist's explanation. |
| Brief check | Reveal the relevant agreed cues. Ask which are clear, missing or uncertain. | A verdict and visible reason for each cue. Preserve any change from the first reading. |
| Directed check, if needed | Show a permitted guide or a matched crop with context. Ask a neutral question such as “Where do the fingers meet the handle?” | What became visible only with help. Request one possible cause and a change to test **after** recording the observation. |
| Comparison, after a repair | Obtain separate first readings for each version in fresh contexts. Then show matched views with revision order hidden. | Which version meets the goal, what else changed and why. Allow a tie, rejection of both or insufficient evidence. |

An artist who already knows the issue can still check it. Label that check as informed. Record any leaked context and shared model family. An AI reading remains a prediction about a viewer. Only score a spontaneous miss if the cue was visible without the brief. For a controlled comparison, [freeze the predictions](../library/visual_review/benchmark/README.md) before collecting feedback.

## When the same fault returns

Use the same rule for self-critique and independent critique. After a repair attempt, the lead checks whether the same visible relationship still fails or fails again at the intended size. Match the effect across versions even if reviewers describe it differently. Two comments on one unchanged render count as one finding. A new problem in the same area gets its own diagnosis.

At the **second verified finding**, the editor considers a structural change before choosing another edit. Identify the arrangement that could be causing the problem. Compare one way to change that relationship with a local repair. For example, if a sleeve still hides the wrist after thinning its outline, consider changing how the cuff overlaps the hand. Check whether that would preserve the approved gesture.

Record the two versions, the structural option and why you chose it, kept the repair local or stopped. Use the [existing case or review](../templates/study.md#correction-cases). A sketch or extra render is optional and counts against the agreed budget. If the change would disturb an approved decision, follow the [resume and approval rules](../WORKFLOW.md#where-to-resume) first.

## From observation to edit

1. **Verify.** The lead checks the reported relationship in the whole and at matched scale. Preserve disagreements. A plausible diagnosis is a hypothesis. If the brief permits the variation, leave it alone. Record a false alarm if the evidence establishes one.
2. **Bound the change.** [Check for recurrence](#when-the-same-fault-returns) before choosing the repair. Name the intended effect, protected details and reason to undo. Pass only the verified observation and relevant limits to the editor. Return [rough revisions](ensemble-rough-sketching.md#revise-the-independent-passes) to their original artists in isolation. The critic neither edits nor approves the work.
3. **Test.** Preserve the baseline. Change one operation where possible. Inspect the new whole independently, then compare the target, surroundings and full frame at matching scale. Check for losses outside the edit. Reuse [separate findings](../library/visual_review/quality.md) and the existing stage checks.
4. **Decide.** Keep a supported gain, undo a loss or a neutral edit, or preserve uncertain alternatives. Record any remaining defect separately. [Resume and stop](../WORKFLOW.md#where-to-resume) under the usual rules. A disagreement alone never requires another generation.
5. **Reuse.** Save the [case](../templates/study.md#correction-cases) with the affected versions, including rejected attempts. Look up similar cases when planning the next repair. Match the relationship, scale and constraints. Keep prior cases out of independent first readings and held-out tests.

## Example

In [First light](../studies/002-ceramic-cup/README.md), a thin highlight merged with the handle at 600 px. Moving it up created a new tangent at the rim. Removing it preserved the strip of terracotta above the handle and left the broader light visible through the opening. The failed move suggests checking **both** neighbouring contours on the next drawing. The notes alone cannot establish who would have spotted the problem unaided.

The distinction between generation, critique and correction draws on [IntroSVG, §9.1](https://arxiv.org/html/2603.09312v1#S9.SS1). This trial uses the project's own first readings, preservation checks and human decisions. Its benefit over ordinary review remains [a study question](../workflows/study.md#test-an-independent-critique).
