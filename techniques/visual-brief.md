# Visual Brief & Visual Development Board

[Standard workflow](../WORKFLOW.md#from-brief-to-delivery) · 00 · Agree on the direction · 02 · Refine it after 3D layout

The **Visual Development Board** is one editable tldraw workspace for the picture. At 00 its **Mood Board** area holds existing references and combinations. Keep room for the user's own sketches. The **Visual Brief** records the agreed direction. At [02](#return-to-the-board-at-02) bring the approved camera render back to that same board to refine the design before roughs.

Choose a [workflow](../workflows/README.md) by purpose. A Mood Board compares references. A [Concept Board](concept-board.md) compares original sketches of different explanations or compositions. A [Finish Board](finish-board.md) compares production results. An open explanation may need both references and a concept comparison.

## Identify the open choices

Start with the user's words. Identify the intended impression and what needs to be seen together. Use a board to clarify a broad idea, combine features from different references or give the user room to draw a guide. Also use one when requested or when a [3D blockout is planned](3d-reference.md#when-to-use-3d). Start with existing material. Opening the board alone calls for no new drawings.

When the direction and 2D references already settle the image, proceed to the Visual Brief unless the user requested a board. For a local edit, reuse the existing board if it helps or work from the agreed source. Before roughs, carry relevant saved guides into the [shared rough brief](../templates/rough-brief.md) even when 3D is skipped.

Choose the [owning project and sharing scope](../WORKFLOW.md#working-files) before saving material. Check the editor before assembling a board. Reuse the project's existing Mood Board if it has one. Extend it in place and preserve the user's edits and the last agreed version. If 3D enters the plan later, set up the board from the agreed cues before building.

### Editor order and stop condition

1. **[Obsidian Tldraw Bridge](https://github.com/tanaga9/obsidian-tldraw-bridge)** first. Follow the installed bridge skill and current CLI help. Resolve the intended vault, then run `doctor` and check support for editing, inserting images, saving and previewing. Resolve ambiguous vaults with the user. Diagnose connection errors before concluding the bridge is unavailable.
2. **tldraw Offline** only if the bridge is unavailable for this board. Verify that the local app can open or create an editable board, place the images and persist the work. Use a project-owned file.
3. **If neither is usable, notify the user and stop at the current decision** (00, the return at 02 or 07–11 for a [Finish Board](finish-board.md)). Report what failed for each editor and what is needed to resume. Preserve existing material. Do not substitute a contact sheet, another whiteboard or a text-only brief, or proceed to production.

Check whether the destination can hold the material, including vault sync and sharing. Use only an authorized destination. If a write outcome is uncertain, recover the saved state before retrying or switching editors. Never create a second divergent board to bypass a conflict.

## Gather references

Use [Reference Board](../library/reference_board/README.md) to search by intended use and destination, one question at a time. For a new project, register permitted sources and crops in [Project State](../library/project_state/README.md#maintain-a-manifest). Start the search goal with the source artifacts available for the decision. Add permitted user material or sourced examples if the results leave a gap. Respect exclusions and recheck revisions before use.

For example, this read-only query finds the hand and shoulder in the public fixture.

```sh
uv run --locked python -m library.project_state references \
  library/project_state/example shoulder-contact contact \
  --destination local --feature shoulder --limit 3
```

The result identifies `grip` on `pair.svg` at revision 1 for contact only. To prepare this SVG crop as a PNG, use a [working copy](../library/project_state/README.md#run-a-small-example) of the fixture as `$project`. Pass the returned source ID, revision and crop to the [Visual Review Toolkit](../library/visual_review/README.md#inspect-a-registered-image).

```sh
uv run --locked python -m library.project_state inspect "$project" pair 1 \
  --bounds 103 56 44 46 --scale 2
```

Inspect the returned `detail` image before placing it on the board. Keep each reference ID, source revision, crop and intended use with the card. Show the source alongside a crop when context matters and is permitted. A contact sheet helps inspect candidates. Place the selected images individually on the editable board.

Include existing 3D views when useful. Before making a new comparison render, obtain explicit agreement on the limited exploration and settle any required real-world pose and contacts. Label the views as exploratory. Selecting a view here does not approve the production blockout at 02.

## Arrange the board

Use the user's language for labels and questions. Arrange the Mood Board area around these choices.

- **Candidates.** Group movable images by the choices that matter, such as character, expression, hair, outfit, pose, setting, light, style and camera. Give each a short stable ID and a source credit. Use callouts to point to the exact curl, grip or shadow under discussion.
- **Combinations.** Arrange two or three distinct proposals side by side when useful. Repeat thumbnails with the same IDs so the user can compare each combination at a glance. Describe the intended effect and one trade-off per proposal.
- **Chosen direction.** Leave space for the user's mix, rejected details and open questions. Include [movable badges](#selection-badges) in the margin. Keep unselected alternatives separate.

Beside the references, reserve space for a hand-drawn guide, a later camera render and notes on what to keep or revisit. A user can sketch a whole pose, mark a specific edge or reply in chat. Preserve editable marks in place. No new composition drawing is implied.

With the bridge, use `create` or `open`, then `observe`. Use `insert-image` for each permitted PNG, WebP or JPEG and `apply` for annotations and layout. Use the actual returned note path, unique request IDs and current revision. The bridge embeds image bytes, so prepare a permitted crop before insertion when only that area may be shared. Reobserve after user edits. With either editor, verify persistence and inspect the rendered board at overview and reading size. Check image IDs, visible crops, labels and connections. Give the user access to the editable board.

### Selection badges

On a new Visual Development Board, [Concept Board](concept-board.md) or [Finish Board](finish-board.md), put a small tray of movable badges outside the artwork. The user can drag badges, annotate the board or answer in chat. Keep a direct answer sufficient. Adapt the count to the number of choices.

| Badge | Starting count | Meaning within the marked area |
| --- | ---: | --- |
| Green ✓ · Use | 6 | Include this cue in the proposed mix |
| Orange ? · Hold | 3 | Keep this choice open for discussion |
| Red × · Skip | 3 | Leave this option or detail out of the proposed mix |

Use a labelled key in the user's language. Each badge should be one small, unlocked shape with the symbol inside. Keep it above the images and independent of the card. The [Reference Board helpers](../library/reference_board/README.md#selection-badges) can prepare the shapes and locate possible targets. Check the saved preview after adding or rearranging cards. Preserve existing marks and the previous revision before replacing a marked card.

Give one instruction beside the tray. “Drag a badge to a corner for the labelled choice, or onto a particular detail for just that part.” A badge still in the tray and a card left unmarked express no preference. Leave earlier agreements in force unless the user changes them.

When the user says they have marked the board, read the current page and verify the saved revision. Inspect the matching preview, zooming in where needed. Check the image, caption, crop and nearby notes beneath each mark.

- **Corner.** Read only the card's stated purpose. A check on a reference for hand placement says nothing about its camera angle, clothes or lighting. Label whole compositions explicitly when offering them as a unit.
- **Detail.** Name the visible feature and its location. A cross on a sleeve pattern can leave the sleeve cut intact. A mark on a crop refers to the corresponding part of its source.
- **Unclear.** If a badge straddles cards, obscures the detail, conflicts with another mark or has lost its target after a move, describe the ambiguity. Ask only about choices that affect the next step. Never tally badges as votes.

Report the marks separately from the proposed interpretation. Keep the revision, card IDs, scope and unresolved questions with the project. A badge alone grants no permission to share a source, start production, approve a 3D render or deliver a final image.

## Agree on the combination

For a figure, take the agreed reference cues directly into the Visual Brief. A guide on the Mood Board can indicate a pose, crop or curve without requiring a new drawing. Reserve [composition sketches](../styles/refined-anime/README.md#optional-composition-sketches-at-00) for an explicit user request. For those sketches or an open explanation, agree on a [limited comparison](concept-board.md#set-the-scope-before-drawing) before drawing. Check the reading for explanations.

Invite the user to pick, mix, move or annotate cards. Leave room for a freehand guide on or beside the references. Preserve the strokes and read back their meaning before using them. Ask about a visible difference. For instance, “A keeps the face in shade. B catches the last light on the cheek. Which feels closer?” Read back the actual selection after edits. A possible mixed choice is “Keep A's quiet pose, use B's light, leave the hair loose and omit the scarf.”

Record the [Visual Brief](../templates/visual-brief.md) with the exact board revision or saved snapshot, source IDs, selected cues and exclusions. Distinguish **required**, **reference only**, **open** and **exclude** for individual cues. Resolve conflicting requirements and wait for explicit agreement on the combination. A clear user selection is sufficient. Board edits alone, an AI recommendation or silence cannot establish acceptance.

### Confirm the direction

With or without a board, show a short readback of what will be drawn. Cover the subject and distinctive appearance, pose and support, composition and crop, lighting and mood, exclusions and the next step. Identify decisions left to the artist. Omit irrelevant details. For example, “An adult runner pauses with both hands on the rail. Full figure from the side, soft evening light, no crowd. I'll choose the distant buildings. Does that work for the 3D layout?”

One clear instruction accepting that combination is enough. A request to test one pose or a comment that a colour might work leaves the other choices open. If the user changes the figure, action, framing or lighting in a way that changes the picture, pause, preserve the settled choices and read back the revised combination. Record the new decision before resuming. Changes within delegated details need no further round.

For [Refined Anime 00a](../WORKFLOW.md#00a-early-txt2img), include the option of a text-only result when confirming the direction. Record the allowed use, model, destination and trial limit. Only the agreed description goes to the model. Keep board images and sketches local.

## Return to the board at 02

Use this step for production 3D layouts after [explicit render approval](../WORKFLOW.md#who-decides). Complete it before an optional preview or assigning roughs. A 2D-only layout skips this step.

1. **Reopen the same board.** Use the saved document and page from 00. Read the latest saved marks, keep the original references and editable strokes in place and preserve a snapshot before editing. If the board is unavailable, follow the [editor recovery and stop rules](#editor-order-and-stop-condition). Recover the original before continuing.
2. **Compare in context.** Add the exact approved render with its ID and revision beside the guides. Check sharing for this destination before insertion. Keep the original render intact. Verify the saved comparison at overview and detail size and show it to the user. Identify what the camera, pose and contacts settle and which features are stand-ins.
3. **Refine the intended picture together.** Invite marks or a chat reply about specific differences. For example, if a sleeve covers an approved grip, compare the intended cuff with the posed wrist. Settle how much of the grip should show. Read back the latest marks and distinguish what to keep, redraw or leave to the artists. Wait for answers to consequential open questions. Already agreed or delegated details need no extra approval.
4. **Record the result.** Keep a new snapshot and a [design review record](../library/project_state/README.md#record-the-board-review) linked to the approved render and the earlier snapshot. Leave the approved brief and its evidence intact. Put the agreed refinements, provisional features and permitted references in the [shared rough brief](../templates/rough-brief.md). Keep unselected alternatives and the annotated board out of assignments and model inputs.

A change to the intended direction reopens 00. A material change to camera, pose, contacts or lighting within that direction reopens 02. Pause affected work, renew the applicable approvals and compare the newly approved render on the same board. On resume, check for later guides or render revisions before using the review.

## Priorities and visible evidence

Ask **what could change the meaning of this picture even if it still looks convincing?** Start with the [selected workflow](../workflows/README.md), with or without a board. Map the intended effect to visible evidence for this subject.

| Priority | Decision | Example test |
| --- | --- | --- |
| Must | Protect the action, identity or rule and any hard exclusions. A failure blocks selection. | Can the reader follow the same object through a change? Does the grip touch the intended support? |
| Should | Preserve important relationships where possible and report trade-offs. | Do the two colours still separate foreground from background? |
| May | Let the artist vary incidental details. | Could a texture change without changing the reading? |

Use [face, anatomy, hair and clothing in that order](../workflows/figure-illustration.md#priorities) for figure illustration. For an editorial image, state the intended inference and a plausible misreading. For a diagram, test the represented rule. For a landscape, identify which spatial or lighting relationships carry the scene. For a study, specify what must stay comparable.

Apply only relevant checks. A hidden or untested required feature stays uncertain. Seek evidence or present a draft. Preserve the previous brief when priorities change and reopen the affected decisions.

Keep source permissions and reference roles separate. A reference-only detail creates no requirement. A [sensitivity prediction](perceptual-sensitivity-map.md) guides when to inspect a cue. The priority order expresses project preferences. Viewer attention remains a hypothesis.

## Carry the decision forward

- **01–02.** Transfer accepted constraints into the plan. Keep a permitted versioned snapshot when using a board. Run the [approval gate](../library/project_state/README.md#check-user-approval). Record the user's scope separately from the 3D decision. Keep private board locations and feedback out of public files. On resume, compare the current board with the recorded selection. Resolve edits affecting the agreement before production.
- **03–07.** Give the independent roughs the same agreed anchors, permitted references and freedoms. Keep rejected proposals out of their instructions except for explicit exclusions. [Open Rough Mixer](ensemble-rough-sketching.md#choose-a-mix) when all three are ready and review the selected guide before cleanup. Board access grants no permission to send images to a model.
- **11–12.** Preserve the agreed board for optional side-by-side review on the [Finish Board](finish-board.md). Judge the finished picture on its own first. Then compare it with the agreed combination at delivery size. Check required cues, exclusions, the intended impression and how the open choices worked together. Record deviations and the user's feedback separately. If the direction changes substantially, return to 00 for the affected decisions. Preserve unrelated selections and prior versions.
