# Separate findings and redraw comparisons

Use this offline check at [00a, 07, 08 and 11](../../WORKFLOW.md#visual-quality-first). The lead supplies the visual judgments. The tool checks the saved evidence and suggests what to inspect next. It never scores pictures, submits images, changes Project State or grants approval.

## Prepare a review

Register the original and each alternative as separate [artifacts](../project_state/README.md#maintain-a-manifest). Preserve the original in the redraw's input chain at its exact revision. For 00a pass the applicable gate before work. Use the same crop and scale. Keep evidence, notes and preferences inside the private project.

From the repository root, set `ROOT` to the project and use its actual IDs. The [offline example](demo.py) prints a temporary project path with `scene` and `candidate`. Use a fresh filename for each review.

```sh
uv run --locked python -B -m library.visual_review.demo
uv run --locked python -B -m library.visual_review.quality "$ROOT" --template candidate --against scene
```

Save the template locally. Omit `--against scene` for a single picture. The template pins IDs, revisions and hashes. Complete the blank evidence before running the check. Inspect each whole at delivery size independently before opening [matched views](README.md#inspect-a-registered-image). Check the actual rendered bounds and framing visually.

Review each unedited 00a original on its own before selection. For any derivative, even a single picture, the template records the current [early-redraw approval](../project_state/README.md#check-user-approval) in `redraw`. Keep that field intact. Check the permitted change and protected features in `redraw.use` against the picture. When comparing, choose the selected original or an earlier edit of it in the candidate's input chain. A separate reference in that chain cannot serve as the original.

The check verifies the approval again before recommending a candidate or preparing a mix. If approval is withdrawn, pause work on the derivative. After a new selection or a change of scope, prepare a new template and review the pictures again.

| Field | Evidence |
| --- | --- |
| `picture` | First impression, focus, gesture and visual quality before consulting the brief |
| `brief` | How the action, intent, exclusions and crop match the agreed version |
| `structure` | Weight, continuity, depth order and contacts or the equivalent relationships for this subject |
| `style` | Style-specific evidence after the visual check, such as composure and warmth together |
| `editability` | Requested changes, checks of unaffected regions, undo and any vector-only test |
| `musts` | Replace the example key with one stable ID per required cue or exclusion. Use the exact same list for both pictures. |
| `user_preference` | Actual user response after agent review, or `null` when unknown. Log the user's decision separately. |

Each finding takes a verdict and evidence, for example `{"verdict":"uncertain","evidence":"The far fingers disappear into the handle."}`. Use `pass`, `fail` or `uncertain`. Use `null` for style or editability only when the brief makes that axis inapplicable. A required check still awaiting evidence is uncertain. Every failure and uncertainty appears in `blockers`. No favourable finding or preference can cancel one.

For an optional comparison study, [trace a visible difference to its effect](../../techniques/visual-judgment.md) after recording both independent findings. Keep the comparison in the study notes. A tie gives no evidence that an edit improved the picture.

For a consequential repair, cite the saved review from the [correction case](../../templates/study.md#correction-cases). Keep the [fresh reviewer's first reading](../../techniques/corrections.md#independent-critique) in separate notes. The lead completes the usual findings for each version. The case and critique add no fields to the review JSON.

## Review a composite

Use the registered scene ID and a fresh review. For two comparable assemblies add `--against ORIGINAL`. Keep a single-picture review when the earlier solo image lacks the new gesture.

```sh
uv run --locked python -B -m library.visual_review.quality "$ROOT" --template candidate --composite
```

This fills `musts` with questions for [RAC](../../workflows/refined-anime-compositing.md). Tailor them to the actual brief before evaluation. Use the same applicable questions on both pictures. Add the subject-specific Musts. Each verdict starts uncertain and needs evidence. Record automated pixel checks separately from the visual judgment.

| Key | What to inspect |
| --- | --- |
| lead-preservation | Compare the original expression, silhouette and pose. Verify the protected export against the exact input. |
| focus | At thumbnail and delivery size, which face or gesture draws attention first? |
| anatomy | Follow every limb, including those away from the intended contact. Count visible hands and establish ownership. |
| contact | Inspect the resting surface, wrist, fingers, local pressure and contact shadow. |
| depth | Trace which contour passes in front at each crossing. Check hidden coverage by moving a copy if promised. |
| lighting | Compare direction, face shadow, edge light and reflected colour. |
| edges | Look for halos, gaps and colour seams on the actual ground and contrasting grounds. |
| reversibility | Hide the entire addition and its effects. Compare with the saved starting frame and then restore the selection. |

## Test a partial redraw

Name each independent change in `changes` and compare the assembled picture in `whole`. For each, state what changed and whether the protected relationship survived. For example, a more readable fold might separate the hand from its support.

```json
{
  "effect": "better",
  "evidence": "The cuff now follows the wrist.",
  "protected": {"verdict": "fail", "evidence": "The new outline covers the thumb."}
}
```

Check the completed review from stdin. Keep its report with the version it describes.

```sh
uv run --locked python -B -m library.visual_review.quality "$ROOT" < "$ROOT/review-01.json"
```

- `try` requires `better` and a passing protection check. `same`, `worse` or a failed protection check gives `restore`. An unresolved comparison gives `compare`. Keep both alternatives available.
- `consider` means the recorded checks support showing the candidate. `test-mix` means only some edits warrant a new trial. A trial is never a completed review. Use `restore` to return to a sound source or `revisit` to resolve an outstanding defect. Check `original_blockers` before proposing the original.
- Check `regressions` for previously passing criteria that now fail or remain uncertain. Compare actual effects too. A weaker result can still clear the minimum requirement.
- Restoring a 00a original for editing confers no delivery permission. The lead verifies the agreed scope and all applicable gates separately.

For [FinishPanel](../python-svg/drawing/README.md#interactive-finish-controls) register the two exact UTF-8 SVGs from `panel.render(selection)` and retain their selection dictionaries. Give each changed switch or slider its exact control ID in `changes`. Keep coupled shapes on a single control. Given a validated `Review` and a `test-mix` recommendation, use the same panel to propose a third version.

```python
from library.visual_review.quality import trial_selection

trial = trial_selection(root, review, panel, source_selection, edited_selection)
svg = panel.render(trial)
```

Both selections must reproduce the reviewed files byte for byte. The trial starts from the source and carries over only the values marked `try`. Save it separately, inspect matching details, and review the complete result again with fresh evidence. For raster work or a [Finish Studio](../python-svg/drawing/STUDIO.md) session, apply the recommendations to a copy using the original controls or masks. Preserve the user's choices and any unresolved alternatives separately.
