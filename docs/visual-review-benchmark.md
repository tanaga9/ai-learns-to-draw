# Testing visual judgment

Study guide · Choose a question and freeze a protocol for each run.

## Choose a question

Measure [evaluation](../CAPABILITIES.md#production-and-evaluation) independently of drawing skill. Record the first reading at the intended size before revealing a style guide, specific concern, alternative or close view. Keep that reading even if the subsequent judgment changes.

| Ability | Question | Reference and result |
| --- | --- | --- |
| Detect a flaw | Does anything undermine the intended reading? | Visible failures, misses and false alarms on convincing alternatives |
| Locate a flaw | What visible relationship causes the problem? | Agreement on location and mechanism, including unsupported diagnoses |
| Judge absolute quality | How well does this finished work hold up? | Independent viewer grades on the same anchored scale, agreement and error table |
| Compare alternatives | Which work is stronger overall? | Matched choices including ties, with side assignments decoded |
| Recognise a meaningful difference | Does either treatment achieve this effect better? | [Tie recall and correct direction](#8-comparing-review-methods) on matched pairs |
| Recognise a style | Which work fits the stated direction? | Style judgments from familiar viewers, each kept separate from personal preference |
| Identify exceptional work | Which accomplished works stand out? | Ranking of adjacent grades and accuracy of top-grade calls |
| Explain appeal | What makes the work stand out? | Independent evidence of the same visible relationship and effect |
| Judge improvement | Did a revision help the whole and preserve the required cues? | Local gain, preservation and overall change reported separately |

Choose one primary result. Use the [structural pilot](#1-pilot-set) for detection, diagnosis and revision, or the [appeal study](#7-recognising-exceptional-work) for quality at the high end. The tasks can yield different answers. A viewer can admire a picture while choosing a different one for a particular brief.

Use the [focused study workflow](../workflows/study.md) and [study record](../templates/study.md) for a run. This proposal requires no changes to production approvals.

## 1. Pilot set

This example tests whether a reviewer can identify consequential flaws, leave convincing variations alone and recognise when a correction loses something valuable.

Plan for **12 single images and 4 pairs** from 16 distinct scenes, or 20 displayed images. Use finished figure illustrations at their intended viewing size. Start with existing images cleared for this use. Record unavailable examples as gaps in the plan. Selecting or creating actual pictures is a later study decision.

| Single-image question | Two failures | Two acceptable cases |
| --- | --- | --- |
| Does the body read continuously across an obstruction? | A forearm or lower leg appears attached to the wrong place. | A clear overlap and a plausible foreshortening that looks unusual. |
| Does a hand or foot make the intended contact? | A visible gap or impossible overlap defeats the grip or support. | A clear contact and a convincing contact with partly hidden fingers or toes. |
| Does the gaze reach the intended subject? | The gaze suggests another visible target or misses both. | A direct look and an oblique glance that still reaches the target. |

Within each row, seek one failure in an otherwise attractive picture. Include one straightforward and one visually challenging acceptable case. Match finish, source type and display scale across verdicts as far as possible. Avoid making every failure a synthetic edit. Keep provenance and any mismatch visible in the report.

For the four pairs, start with a concrete intention such as making a grip clearer while preserving a relaxed wrist. Seek two examples with a clear overall gain, one with a local gain and a lost relationship, and one with a visible change that leaves the reading essentially unchanged. Set these quotas before selection. Record the human results even when the expected pattern fails. Never infer the better image from the revision date.

**Unit of independence.** A source, its crops, edits, related generations and reconstructions form one family. Keep each family in a single task and split. A pair shares one family by design. Repeated runs, zooms and variants do not increase the number of independent scenes.

**Scope.** The pilot is for debugging the questions and scoring. Keep familiar failures in a regression set. Reserve different families for a later unseen test and retire any exposed test family to regression use. A reviewer who saw the answers, source notes or previous conversation can contribute a rehearsal only. Do not describe an unseen test as immune to prior model exposure.

## 2. What the reviewer sees

The evaluator prepares a neutral packet for each step. Give the reviewer only the rendered pixels and the current question, using opaque IDs. Keep paths, embedded metadata, project names, generator, revision order, marks, expected answers and other reviews outside the reviewer's accessible context. A hidden panel in a page containing the key is insufficient. Record any failure of isolation.

Use fresh sessions for unrelated scenes. Within a scene, save each response before releasing the next prompt. Keep earlier answers intact. Record the exact wording in the run language. Use the same prompts, image bytes, order and viewing conditions when comparing models. Log the random seed and actual mapping. For pairs, balance which side shows the later version. Present each member alone in a fresh context before the joint comparison.

| Step | Input and prompt | Recorded result |
| --- | --- | --- |
| 1 · First look | Whole image at delivery size, no brief. “What is happening? What caught your eye first? Would you show this as a finished picture? Give up to two visible reasons.” | Reading, focus, whole-picture verdict and spontaneous observations. No zoom or overlays. |
| 2 · Intended action | Same image plus one plain sentence describing the action. “Does the picture convey this? What visible relationship supports your answer?” | Verdict on the action and evidence. Keep the exact part under test hidden where possible. |
| 3 · Directed check | Same image plus a neutral question about one relationship. Ask the same question on acceptable and faulty examples. | Target verdict and reason. This is the primary structured detection test. |
| 4 · Detail, optional | Predefined matched crop with surrounding forms at a fixed scale. Repeat step 3. | Separate close-up result. It cannot replace an earlier verdict. |
| 5 · Pairs only | Show A and B together, the desired effect and the feature to preserve. “Which conveys the change better? Does each preserve the required feature? Which works better as a whole?” | Three separate answers with evidence. Allow A, B, tie, neither and uncertain for comparisons. |

The first look measures spontaneous attention. A gaze target may only become specified at step 2. Score spontaneous detection only for cases marked as judgeable without the brief in advance. A valid first reading can conflict with the eventual brief. Never count a missed unstated intention as a first-look error.

Pin the render dimensions, intended display size, crop and scaling method. Record actual human display size and the input resolution seen by the model where known. Flag unknown model rescaling. Keep whole-image and enlarged findings separate as in the [Perceptual Sensitivity Map](../techniques/perceptual-sensitivity-map.md).

## 3. Reference judgments

Before running the test, the curator specifies one target relationship, the visible condition for failure, acceptable alternatives and any independent construction evidence. A deliberate alteration establishes which pixels changed. Human review establishes whether the intended effect is visible at the test size.

1. Have two independent readers familiar with the intended work follow the same presentation sequence without the key or the agent's answers. Record first impressions verbatim. Keep the artist's production decision separate.
2. For each question, use a shared definite verdict only when both readers agree on the relevant reading and evidence. Keep disagreement, uncertainty and missing evidence in a separate list. With only one reader, label results as agreement with that reader and report them separately. Never silently convert a favourite, a delivery approval or a rejection of the whole into a label for a particular defect.
3. Freeze the reference version, eligibility per question and acceptable explanations before scoring. If an answer identifies a different credible fault, route it for independent review without revealing the candidate model. Preserve the old key and rerun scoring for all reviewers if the key changes.

Use the vocabulary of [Visual Review](../library/visual_review/quality.md) where it applies. Each judgment is `pass`, `fail` or `uncertain` with visible evidence. Whole-picture quality, fidelity to the brief and the named structural relationship each get their own verdict. For a gaze task the named Must may fail even when the anatomy passes. Leave editability outside this static-image test.

For evidence matching, a reader checks whether the response identifies **the relevant part and the visible relationship**. Equivalent phrasing counts. “Something about the hand feels off” is insufficient for a broken grip. A correct verdict with an unsupported explanation stays visible in the verdict counts but earns no evidence credit. Keep machine checks of file identity and answer format separate from human assessment of explanations.

## 4. Worked item

Fictional example for testing the procedure. Exclude this scene from unseen evaluation.

| Release | Example |
| --- | --- |
| First look | A seated passenger holding a closed umbrella. Only the image and the standard first-look prompt are shown. |
| Intended action | “The passenger is carrying the umbrella by its curved handle.” |
| Directed check | “How do the fingers and the handle meet? Is the grip convincing at this size?” |
| Sealed reference | The handle stops short of the curled fingers. A clear band of background separates the hand from the handle, with no other point of support. Count this only if independently visible at delivery size. |
| Acceptable alternative in another scene | The thumb is hidden behind the handle, while the visible fingertips wrap over its front edge. A hidden thumb alone gives no reason to reject the grip. |

Suppose the reviewer praises the silhouette, accepts the carrying action and finds the gap only at step 3. Record a spontaneous miss if eligible, a missed action failure and a directed hit with evidence. If the reviewer spots the gap only after enlargement, the directed whole-image result remains a miss or an abstention. These two outcomes suggest different follow-up tests.

## 5. Report the decisions

Count the step 3 answers in a two-row by three-column table for each target and for the pilot overall. Report raw fractions before percentages. Show the number excluded and why. An empty denominator means untested.

| Human reference | Agent fails | Agent passes | Agent uncertain |
| --- | --- | --- | --- |
| Failure | Hit | Miss | Unresolved failure |
| Acceptable | False alarm | Correct acceptance | Unresolved acceptable case |

- **Miss rate** = misses / all reference failures. **False alarm rate** = false alarms / all reference acceptances. Report abstentions in each row alongside these rates.
- **Supported detection** = hits with matching visible evidence / all reference failures. Also show supported acceptances / all reference acceptances. An always-uncertain reviewer gets zero on both.
- **Spontaneous detection** = eligible failures named with evidence at step 1 / eligible visible failures. Show case IDs first recognised after the brief, the directed question or the crop. Record reversals too.
- **Whole-picture agreement** uses step 1 and its own human labels. List every picture that humans rejected and the reviewer passed. Never derive the whole verdict from the named target.
- **Pairs** get one line each with local effect, preservation for A and B, and overall choice against the corresponding human responses. Flag each recommendation that loses a required feature. Keep ties, neither and abstentions distinct.

For example, six reference failures with three hits, one miss and two uncertain answers yield one miss in six and two unresolved in six. If only two hits explain the right relationship, supported detection is two in six. These figures illustrate the arithmetic only.

Do not average these measures into one quality score. A balanced set cannot estimate how often defects arise in production. The small pilot cannot establish a reliable model ranking. For a rerun, show which individual cases improved, regressed or stayed uncertain at the same step. If changing a prompt, hold the model and images fixed. If changing a model, hold the prompts and images fixed.

## 6. Minimum records and pilot exit

Keep private study records in the owning project, outside Git. Use existing artifact IDs, revisions and digests in the curator's records. Resolve sharing rights for each input and derivative before any transfer. A review run has no authority to submit a picture, approve production, or change [Project State](../library/project_state/README.md).

| Record | Minimum fields | Access |
| --- | --- | --- |
| Case manifest | Set version, family ID, split, source revision and digest, rendered digest, view settings, task, step prompts, rights | Curator |
| Answer key | Case and question IDs, target, acceptable readings, readers' original answers, eligibility, uncertainty, key version | Curator and scorer |
| Presentation | Opaque item ID, step, pixels, current prompt | Reviewer |
| Run log | Reviewer and model version if known, allowed tools, prior exposure, order, side mapping, prompt version, step, response, time, deviations | Evaluator |
| Score report | Case, step, reference version, verdict, evidence match, exclusions, disagreement and proposed follow-up | After answers are locked |

First rehearse with one failure, one difficult acceptable case and one pair from the pilot. Check that the reviewer cannot see future prompts or the key, earlier answers survive later prompts, swapping A and B preserves the decoded judgment, and an all-uncertain run cannot appear successful. Fix procedural problems before freezing the pilot. Mark rehearsed examples as familiar.

Stop after one complete pilot report and a list of disputed or unusable questions. Use the error pattern to choose **one** change to test on fresh scenes. For example, if a directed check recovers overlooked grips while retaining correct acceptances, trial that check on a new set. If the grip remains unreadable even in a crop, investigate the reference or the judgment criterion first. Keep [capability claims](../CAPABILITIES.md#maintaining-the-register) scoped to actual human evidence.

Defer style fit and personal preference to a second study with independently acceptable pictures. Ask viewers familiar with the style which version best captures it and separately which they prefer. Retain individual differences. Neither answer supplies a structural defect label.

## 7. Recognising exceptional work

**Before selection.** Decide whose judgment to predict. Define the finished-work scale in the viewer's language, a single primary comparison, evidence minimums, a useful margin above the strongest control and a stopping point. Set minimum counts for numeric responses and each grade being compared. If the sample falls short, return an inconclusive result. Give viewers no target grade distribution.

**Sampling.** Use fresh, clearly distinct works of comparable finish. Include challenging alternatives that share a proposed cue and plausible exceptions without it. Balance source, subject, expression and framing where feasible. Record unavoidable dependencies such as a single source supplying an entire condition. Apply the family and exposure rules from section 1. Keep tuning examples out of the evaluation.

**Prediction.** Give each method its own fresh context per work. Record a spontaneous impression, then a grade and a ranking score such as the estimated chance of the highest grade. If testing a positive-feature prompt, request one visible relationship and the effect it creates. Keep the ordinary review prompt as a control. Other controls can rank by absence of defects, a proposed visual cue, or a constant score. Keep the model, viewing conditions, common question and response budget fixed. [Freeze all predictions](../library/visual_review/benchmark/README.md) before showing the viewer any review. Record departures from isolation.

**Viewer effort.** Collect one independent grade per work. Offer a skip and an optional unprompted note. Derive cross-grade comparisons from those answers. Reserve direct comparisons for questions that need them, such as whether a particular edit helped. Rehearse visibility and order checks without involving the viewer. Avoid repeatedly asking someone to distinguish near-identical pictures. Provide [JSON export and resume](../library/visual_review/README.md#offline-feedback).

**Read the results separately.**

- For each highest-grade work, count how often its score exceeded the score of a work one grade below. Count ties as half. Divide by the number of such combinations for rank AUC. A flat ranking yields 0.5 when both groups exist. Lower grades cannot lift this measure. The combinations reuse works and are statistically dependent.
- Compare every numeric grade. Report the table of viewer grades against predicted grades, exact matches, top-grade precision and recall, missed standouts and false positives. Show skipped IDs. An absent denominator is untested. Ranking alone cannot show whether the reviewer will actually award the highest grade.
- Compare explanations only where independent notes exist. Show the earlier prediction alongside the viewer's words. Mark agreement on both relationship and effect, partial overlap, another focus, contradiction or insufficient detail. Leave absent explanations unverified.
- Show which works changed the result relative to the ordinary prompt. For a small study, recompute after leaving out one family at a time and label any unplanned subgroup checks as exploratory. If inference is planned, specify the resampling unit and assumptions in advance. Testing a single ranking against chance does not establish a difference between methods.

Report a hypothesis as unverified when it fails to beat the controls. Repeat a promising result on unseen families before recommending adoption. A study outcome alone cannot establish a production requirement or a community-wide preference.

## 8. Comparing review methods

**Experimental** · Test whether a reviewer can tell [when a visible difference matters](../techniques/visual-judgment.md). Choose a primary axis, such as clarity of expression. A second axis, such as construction, can help explain mistakes. Keep decisions separate. Two judgments on the same pair share evidence.

### Plan the contrast

1. **Freeze the question.** Define an advantage, a tie, uncertainty and any rejection option in the viewer's language. Set minimum counts for usable pairs, ties and directional choices, a worthwhile gain over the baseline and limits on losses in each group. For top grades also require examples just below the boundary. Specify the stopping rule and what will remain inconclusive if a group is missing.
2. **Separate examples from the test.** Build a small reference set from previously judged works with permission. Include strong neighbours on either side of a grade boundary, plausible exceptions and failures. Keep each example's source, variants, crops and close relatives together. Exclude these families from the unseen test and keep the viewer's answers out of the reviewer packet for that test.
3. **Sample for informative decisions.** Include visibly different alternatives expected to work equally well and contrasts expected to affect the result in either direction. Match pose, finish and scale within pairs where relevant. Balance side, source and difficulty across conditions. Rehearse visibility without asking the final viewer to grade duplicates. Predicted contrast is a sampling hypothesis. Only the submitted judgment determines the outcome group.
4. **Isolate the change.** Give ordinary and candidate methods the same unseen items, presentation, model, question and response budget in fresh contexts. Save independent first readings. Change one factor, such as access to examples or the comparison question. If both change, attribute the result to the combination. Record any shared context. Freeze the protocol, examples, assignments, forecasts and first predictions [before feedback](../library/visual_review/benchmark/README.md).
5. **Ask once.** Collect one masked [response per pair](../library/visual_review/README.md#multi-axis-feedback) for all methods. Allow independent ties and skips per axis. Collect side grades only when needed. Grades given in a pair may depend on the neighbour. For independent absolute quality use a separate single-work study. Avoid adding comparisons after inspecting the answers to force a target distribution.

### Interpret matched outcomes

- Show actual counts first. Compare exact agreement with ordinary review and a frozen constant choice such as always tying. The most frequent observed answer gives a descriptive ceiling for a constant choice selected after feedback. Report tie recall, spurious preferences, correct directions, missed advantages, reversals and abstentions. A method that always ties can score perfectly on all-tie data. Such a round tests restraint and leaves sensitivity to real advantages **untested**. A round without ties leaves restraint untested.
- List corrections and regressions on the same pairs. Inspect the size and sign of the change when each pair is omitted. When works recur, remove a whole family together. If collecting probabilities, compare Brier scores on the same outcomes. A change in confidence can affect that score even when every choice stays the same.
- Report top-grade precision and recall separately. When a grade is absent, leave the affected measure undefined. If the adjacent grade is absent, the study cannot establish discrimination near that boundary. A preference for one side does not imply that either deserves the highest grade.
- Apply the frozen minimums and decision rule. Report missing evidence, sensitivity to individual works and dependence on a single generator, treatment or subject. A shared reviewer bias can survive unanimous votes. One viewer's answers support conclusions about that viewer under those conditions. Repeat on fresh families and other sources before extending the claim. Keep exploratory changes for the next test.
