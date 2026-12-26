# Visual Brief & Mood Board

[Standard workflow](../WORKFLOW.md#from-brief-to-delivery) · 00 · Agree on what the picture should convey before production

The **Mood Board** is an editable tldraw canvas where the user and lead can rearrange images and compare combinations. The **Visual Brief** records the direction they chose, down to the parts of each image that matter. A user might want the loose silhouette of one coat, the colour of another and neither collar.

## 00a · Identify the open choices

Start with the user's words. Name the intended impression and the decisions that could lead to very different pictures. Keep fixed choices visible. Use a board for a new illustration when important visual choices are open or the user asks for one. If no board is requested, carry the brief forward directly for an already settled direction, a local edit that preserves it or a study that rules out visual references. Resolve any remaining uncertainty with the user within the brief's limits.

Choose the [owning project and sharing scope](../WORKFLOW.md#working-files) before saving material. Check the editor before assembling a board. If an existing board belongs to this project, preserve the user's edits and the last agreed version.

### Editor order and stop condition

1. **[Obsidian Tldraw Bridge](https://github.com/tanaga9/obsidian-tldraw-bridge)** first. Follow the installed bridge skill and current CLI help. Resolve the intended vault, then run `doctor` and check support for editing, inserting images, saving and previewing. Resolve ambiguous vaults with the user. Diagnose connection errors before concluding the bridge is unavailable.
2. **tldraw Offline** only if the bridge is unavailable for this board. Verify that the local app can open or create an editable board, place the images and persist the work. Use a project-owned file.
3. **If neither is usable, notify the user and stop at the current decision** (00 here, or 07–11 for a [Finish Board](finish-board.md)). Report what failed for each editor and what is needed to resume. Preserve existing material. Do not substitute a contact sheet, another whiteboard or a text-only brief, or proceed to production.

Check whether the destination can hold the material, including vault sync and sharing. Use only an authorized destination. If a write outcome is uncertain, recover the saved state before retrying or switching editors. Never create a second divergent board to bypass a conflict.

## 00b · Gather references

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

## 00c · Arrange the board

Use the user's language for labels and questions. Give the board three areas.

- **Candidates.** Group movable images by the choices that matter, such as character, expression, hair, outfit, pose, setting, light, style and camera. Give each a short stable ID and a source credit. Use callouts to point to the exact curl, grip or shadow under discussion.
- **Combinations.** Arrange two or three distinct proposals side by side when useful. Repeat thumbnails with the same IDs so the user can compare each combination at a glance. Describe the intended effect and one trade-off per proposal.
- **Chosen direction.** Leave space for the user's mix, rejected details and open questions. Include [movable badges](#selection-badges) in the margin. Keep unselected alternatives separate.

With the bridge, use `create` or `open`, then `observe`. Use `insert-image` for each permitted PNG, WebP or JPEG and `apply` for annotations and layout. Use the actual returned note path, unique request IDs and current revision. The bridge embeds image bytes, so prepare a permitted crop before insertion when only that area may be shared. Reobserve after user edits. With either editor, verify persistence and inspect the rendered board at overview and reading size. Check image IDs, visible crops, labels and connections. Give the user access to the editable board.

### Selection badges

On a new Mood Board or [Finish Board](finish-board.md), put a small tray of movable badges outside the artwork. The user can drag badges, annotate the board or answer in chat. Keep a direct answer sufficient. Adapt the count to the number of choices.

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

## 00d · Agree on the combination

Invite the user to pick, mix, move or annotate cards. Ask about a visible difference. For instance, “A keeps the face in shade. B catches the last light on the cheek. Which feels closer?” Read back the actual selection after edits. A possible mixed choice is “Keep A's quiet pose, use B's light, leave the hair loose and omit the scarf.”

Record the [Visual Brief](../templates/visual-brief.md) with the exact board revision or saved snapshot, source IDs, selected cues and exclusions. Distinguish **required**, **reference only**, **open** and **exclude** for individual cues. Resolve conflicting requirements and wait for explicit agreement on the combination. A clear user selection is sufficient. Board edits alone, an AI recommendation or silence cannot establish acceptance.

### Confirm the direction

With or without a board, show a short readback of what will be drawn. Cover the subject and distinctive appearance, pose and support, composition and crop, lighting and mood, exclusions and the next step. Identify decisions left to the artist. Omit irrelevant details. For example, “An adult runner pauses with both hands on the rail. Full figure from the side, soft evening light, no crowd. I'll choose the distant buildings. Does that work for the 3D layout?”

One clear instruction accepting that combination is enough. A request to test one pose or a comment that a colour might work leaves the other choices open. If the user changes the figure, action, framing or lighting in a way that changes the picture, pause, preserve the settled choices and read back the revised combination. Record the new decision before resuming. Changes within delegated details need no further round.

## Priorities and visible evidence

Assume a person is the main subject unless the brief says otherwise. Use these defaults with or without a board. Record the choices that distinguish this character, expression and action. Ask **what could change the meaning of this picture even if it still looks convincing?**

- **Must — the person.** In descending priority, protect the face, sound anatomy, hair and clothing. Each applicable requirement must pass. A beautiful face cannot compensate for a broken joint. Use this order to direct refinement among viable candidates.
- **Should — colour palette.** Preserve the agreed colour relationships and mood where possible. Explain any visible trade-off.
- **May — background details.** Allow minor props, patterns and textures to vary. Preserve the composition, support and other cues the figure depends on.

| Priority | What to preserve | Visible evidence to check |
| --- | --- | --- |
| Must 1 · Face | Character identity and expression | Do the eyes, gaze and mouth agree with the head turn and intended expression? |
| Must 2 · Anatomy | Coherent skeletal structure, pose and support | Trace each limb through its joints. Does the body carry its weight on the intended contacts? |
| Must 3 · Hair | Recognisable hairstyle and volume | Does the hair sit on the skull and keep the chosen silhouette around the face? |
| Must 4 · Clothing | Outfit design and fit | Do the collar, sleeves and folds follow the body and its movement? |
| Should · Palette | Colour balance and mood | Do the figure and surroundings retain the agreed warm and cool relationships? |
| May · Background details | Freedom in incidental details | Could a shelf ornament change without affecting the figure or the scene's meaning? |

Apply the checks to the agreed view. A back view may leave the face out of scope. An obscured or untested **required** cue stays uncertain. Recheck it or present a draft. Add specific requirements and hard exclusions from the brief. For example, if a musician must be playing, a visible gap between bow and strings changes the action. A specified colour or a significant background object can also be a Must.

For an occasional landscape or another subject without a figure, replace the figure checks with the relationships that define that subject. Keep the same three priority levels. If the user revises a priority, preserve the earlier brief and reopen only the affected decisions.

Keep source permissions and reference roles separate. A reference-only detail creates no requirement. A [sensitivity prediction](perceptual-sensitivity-map.md) guides when to inspect a cue. The priority order expresses project preferences. Viewer attention remains a hypothesis.

## Carry the decision forward

- **01–02.** Transfer accepted constraints into the plan. Keep a permitted versioned snapshot when using a board. Run the [approval gate](../library/project_state/README.md#check-user-approval). Record the user's scope separately from the 3D decision. Keep private board locations and feedback out of public files. On resume, compare the current board with the recorded selection. Resolve edits affecting the agreement before production.
- **03–07.** Give the independent roughs the same agreed anchors, permitted references and freedoms. Keep rejected proposals out of their instructions except for explicit exclusions. The [ERS mean remains the cleanup input](../WORKFLOW.md#route-choices-and-exceptions). Board access grants no permission to send images to a model.
- **11–12.** Preserve the agreed board for optional side-by-side review on the [Finish Board](finish-board.md). Judge the finished picture on its own first. Then compare it with the agreed combination at delivery size. Check required cues, exclusions, the intended impression and how the open choices worked together. Record deviations and the user's feedback separately. If the direction changes substantially, return to 00 for the affected decisions. Preserve unrelated selections and prior versions.
