<!-- Generated from workflow YAML. Edit the definition and rebuild. -->

# From brief to delivery workflow

Follow the steps in each phase. Stage numbers follow the shared production sequence. Goals are numbered within this workflow and have their own outcomes and criteria. Skip unused routes without marking their goals complete.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 500
    rankSpacing: 32
---
flowchart TB
  p_brief["00 · Define the purpose and visual references<br/>GOAL 01 · Visual Development Board<br/>Run when visual comparison, a user sketch or a board is needed, or 3D is planned"]:::standard
  p_explore["00 · Compare explanations<br/>Run when the explanation is open<br/>GOAL 02 · Concept Board — approval required"]:::optional
  p_explore --> stop_study(["Comparison only · END"])
  p_direction["00 · Agree on the production direction<br/>GOAL 03 · Production brief — approval required"]:::approval
  p_layout["01–02 · Set the composition<br/>GOAL 04 · Composition study<br/>GOAL 05 · Camera render<br/>Approval required when the brief requires 3D or a spatial question needs it<br/>GOAL 06 · Design review on the same board<br/>Run when the brief requires 3D or a spatial question needs it"]:::approval
  p_guide["03–05 · Build a reliable guide<br/>GOAL 07 · Reviewed structure<br/>GOAL 08 · One rough per artist<br/>In parallel · Rough A / Rough B / Rough C<br/>GOAL 09 · Reviewed cleanup guide"]:::standard
  p_cleanup["06–07 · Choose a sound cleanup<br/>GOAL 10 · Cleanup gallery<br/>Offer when two or more cleanups need comparison"]:::standard
  p_finish["08–10 · Match the delivery requirements<br/>Choose one · Raster / Editable"]:::standard
  p_delivery["11–12 · Check the whole picture and files<br/>GOAL 11 · Whole-picture review<br/>GOAL 12 · Delivery files"]:::standard
  p_brief --> p_explore
  p_brief -. skip .-> p_direction
  p_explore -->|"Production"| p_direction
  p_direction --> p_layout
  p_layout --> p_guide
  p_guide --> p_cleanup
  p_cleanup --> p_finish
  p_finish --> p_delivery
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Define the purpose and visual references

### 00 · Define the purpose (`intent`)

**Agent** Define the audience and a visible test.

- **MUST** Choose the primary purpose before choosing a style.
- **SHOULD** Identify a plausible misreading or visible failure.

**Done when** The intended effect, audience and evidence to look for are clear.

### 00 · Visual Development Board (`mood`)

**Run when** visual comparison, a user sketch or a board is needed, or 3D is planned

**Agent** Compare existing references and user guides. Keep space for sketches and any approved render.

- **MUST** Use the board for an unclear direction, combining reference details, a user drawing, an explicit request or planned 3D. Reuse an existing board for local edits. Settled 2D work can go straight to the brief.
- **MUST** Keep the editable board location and a snapshot of the agreed cues. Read back saved marks within their scope.
- **MUST NOT** Start a new drawing just because a board is open.
- **MUST NOT** Treat a mark as approval or infer a preference from an unmarked option.

**GOAL 01 · Visual Development Board** (`references`)

**Outcome** The user can point to a feature without adopting the whole example.

**Criteria**

- Each mark identifies a source and the feature it applies to.

**Reopen if**

- A mark is ambiguous or a reference restriction changes.

**User choice** Mark the cues to keep or exclude.

**Done when** The readback identifies chosen features, exclusions and open choices.

## 00 · Compare explanations

### 00 · Concept Board (`concepts`)

**Run when** the explanation is open

**Project State gate** `concepts`

**Agent** Compare different actions and record first readings before revealing the explanation.

- **MUST** Record the limited scope and pass the concepts gate before drawing thumbnails.
- **MUST NOT** Carry exploration approval into production.

**Choose one**

- **Comparison only** Save the board, readings and open questions. Stop here.
- **Production** Select one sketch for the full brief.

**GOAL 02 · Concept Board** (`concept-board`)

**Outcome** The user can compare different actions before committing to a composition.

**Criteria**

- The alternatives address the same message at comparable size and finish.

**Reopen if**

- The actions read alike or all need the same explanation.

**User approval required** Agree on the limits before sketching.

**Done when** The comparison is recorded. Production continues only with a selected explanation.

## 00 · Agree on the production direction

### 00 · Confirm the brief (`direction`)

**Project State gate** `direction`

**Agent** Combine the idea, framing and priorities. Propose a route and fallback.

- **MUST** Propose the least complex route that can preserve the fixed cues. Name the unresolved spatial question, editing needs, permissions, reason and fallback. A recommendation grants no approval.
- **MUST** Bind any selected sketch to the full production brief.
- **MUST** Register the complete brief and verify the direction gate before production.
- **MUST NOT** Treat a reference choice or an exploration decision as production approval.

**GOAL 03 · Production brief** (`direction`)

**Outcome** The user can distinguish fixed requirements from choices left open.

**Criteria**

- The combined brief covers the subject, action, framing, light, mood and exclusions.

**Reopen if**

- A requirement or the chosen combination changes.

**User approval required** Approve the full direction.

**Done when** The user has approved the combined production brief and the current decision is recorded.

## 01–02 · Set the composition

### 01 · Plan the work (`plan`)

**Requires approval at** `direction`

**Agent** Plan who can draw, judge and correct the critical relationships.

- **MUST** Check production, evaluation and correction separately. Mark untested skills.
- **SHOULD** Look up comparable repairs when choosing tools, layers and tests.
- **SHOULD** Test uncertain relationships with serious consequences first.

**Done when** The plan names critical relationships, early tests, reviewers and a fallback for repairs.

### 02 · Set the composition (`layout`)

**Agent** Set crop and lighting. Identify any spatial question that still needs 3D.

- **MUST** Use the agreed 2D layout when it resolves perspective, foreshortening, overlap and support. Use 3D when required or when it can resolve a remaining spatial question. Model only the necessary parts. Arrange the board before building.

**GOAL 04 · Composition study** (`composition`)

**Outcome** A small view shows the focal point and spatial relationships.

**Criteria**

- The important overlap or separation reads at thumbnail size.

**Reopen if**

- The crop hides a required cue or changes the apparent action.

**Done when** The framing and major shapes support the intended action.

### 02 · Review the 3D view (`render`)

**Run when** the brief requires 3D or a spatial question needs it (group `camera-review`)

**Project State gate** `layout`

**Agent** Show the render before previews or roughs.

- **MUST** Wait for explicit approval of the shown render before previews, roughs or cleanup.
- **MUST NOT** Treat a camera adjustment as approval of the rendered crop.

**GOAL 05 · Camera render** (`layout-approval`)

**Outcome** The user can judge the exact crop, pose and lighting together.

**Criteria**

- The saved view reproduces the shown frame and required contacts.

**Reopen if**

- The camera, crop, pose or lighting changes materially.

**User approval required** Approve this exact camera render.

**Done when** The user has approved this version of the render and the decision is recorded.

### 02 · Return to the same board (`board-review`)

**Run when** the brief requires 3D or a spatial question needs it (group `camera-review`)

**Requires approval at** `render`

**Agent** Compare the approved render with the original references and user guides. Resolve the remaining design choices.

- **MUST** Place the exact approved render on the same Visual Development Board. Preserve earlier marks and versions.
- **MUST** Show the comparison and read back any changes. Reopen affected approvals if the brief or layout changes materially.
- **MUST** Record the reviewed board and render versions and the scope of each approved cue.

**GOAL 06 · Design review on the same board** (`design-review`)

**Outcome** The rough artists know what to keep from the render and what to redraw.

**Criteria**

- The approved structure, provisional details and agreed refinements are distinct.
- The review matches the current render and saved guides.

**Reopen if**

- The render changes or a new mark affects the design.

**User choice** Mark what to keep or change, or describe it in chat.

**Done when** The review is recorded and no blocking design decision remains.

## 03–05 · Build a reliable guide

### 03 · Finalize the rough brief (`rough-brief`)

**Requires approval at** `direction`

**Agent** Combine the agreed 2D layout or reviewed 3D cues with the design. Set priorities by feature.

- **MUST** Carry forward settled choices without asking again. Specify crop, pose, contacts, hair flow, clothing, gaze, expression, palette and light where relevant. Identify the controlling source for each feature. Separate fixed cues, adaptations, artist choices and exclusions. Resolve conflicts before assignment.
- **MUST** For 3D, bind the approved render and saved view to projected landmarks, depth order, contact details and relevant masks or lighting guides. Label hidden joints and estimates. Keep guides out of blends and model inputs.

**Done when** Every artist can use the same anchors and knows what remains open.

### 03 · Check structure before colour (`structure`)

**Requires approval at** `direction`

**Project State gate** `rough`

**Agent** Give all three artists the same brief and layout. Each draws a separate structural rough in isolation.

- **MUST** Save each structural rough separately. Compare the whole and matched crops with the layout, then inspect without overlays. Check each change against the brief. Return broken or uncertain supports to the same artist before colour.
- **SHOULD** For a disputed contact, try a fresh reading before revealing the intended pose. The lead still checks the layout.

**Agent check** Can the viewer follow the forms through overlaps and identify their supports?

**GOAL 07 · Reviewed structure** (`structure`)

**Outcome** Each pass preserves the approved spatial relationships before colour.

**Criteria**

- The full frame and a critical overlap match the layout at the same scale.
- Each artist has a separate drawing and a recorded review of support and depth order.

**Reopen if**

- A guide changes or a revision obscures a contact or breaks the pose.

**Done when** The lead has checked each current structure and resolved critical uncertainties.

### 03 · Draw the colour roughs (`roughs`)

**Requires approval at** `direction`

**Agent** Each artist colours their own checked structure and revises it independently.

- **MUST** Check current render approval when using 3D.
- **MUST** Keep the three passes isolated and preserve each original.
- **MUST** Fit design and lighting to each checked structure. Compare against the layout again at the same scale, including grayscale. Reopen the structure if contacts, weight or depth order drift.
- **MUST** Return each rough to its original artist for independent revisions. Preserve earlier versions. Rebuild the unblurred equal-weight mean from the three current passes and review all four.

**In parallel**

- **Rough A** Artist 1
- **Rough B** Artist 2
- **Rough C** Artist 3

**GOAL 08 · One rough per artist** (`rough`)

**Outcome** Each pass tests a different rendering of the same composition.

**Criteria**

- Each original matches the shared anchors, contacts and crop.

**Reopen if**

- An artist changes the composition or sees another pass.

**Done when** The three current passes share a frame and meet the latest brief.

### 04 · Open Rough Mixer (`mean`)

**Agent** Compare the three roughs with their equal mean. Try weights and lighting.

- **MUST** Register all three in the same frame before averaging.
- **MUST** As soon as all three current roughs are registered, save their unblurred equal mean and open Rough Mixer. Repeat after revisions. Let the user adjust weights and lighting or keep the mean.

**User choice** Keep the equal mean or choose a mix for cleanup.

**Done when** The equal mean is saved and the intended mix is identified for review.

### 05 · Inspect the guide (`guide`)

**Agent** Check the chosen mix against the layout, references and all three passes at the same scale.

- **MUST** If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.
- **MUST** Review the selected full-resolution PNG against the three roughs and mean. Record its revision and settings. For Stage 1 use that guide or verify and document the smaller frame or layer guides derived from it.

**Agent check** Do the independent passes offer enough alternatives?

**GOAL 09 · Reviewed cleanup guide** (`guide`)

**Outcome** The guide separates fixed relationships from shapes cleanup may refine.

**Criteria**

- Required contacts remain clear in the guide even where the three originals differ in contour.
- Landmarks shared by all three roughs match the agreed layout and any relevant permitted references.

**Reopen if**

- A rough or mix changes, a required cue is obscured or the originals share a structural error.

**Done when** The guide preserves required relationships and any documented exceptions are resolved.

## 06–07 · Choose a sound cleanup

### 06 · Clean up the guide (`cleanup`)

**Requires approval at** `direction`

**Project State gate** `cleanup`

**Agent** Use the reviewed Rough Mixer selection for the first model pass.

- **MUST** Verify current approvals, input permissions, framing and the selected backend before each submission.
- **MUST** Verify the submitted image against the saved guide or its documented derivative.

**Done when** The exact guide and each unedited return are available for comparison.

### 07 · Review each return (`select`)

**Agent** Judge the whole, then check the guide. Try a fresh reading for ambiguous cues.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.
- **MUST** Inspect even a single return. Compare critical details at matching bounds.
- **MUST** Once two returns are comparable, open the project gallery and append later batches.
- **MUST** Save the chosen image intact. Verify any critique before acting on it.
- **MUST** If the same fault is verified again after a repair, consider a structural change and record the decision.
- **SHOULD** For a recurring fault, try an independent critique with a permitted reviewer. Record the first reading before revealing the brief.
- **MAY** Keep a passing raster for final review if it meets the delivery requirements.

**Agent check** Does the cleanup preserve the relationships in a sound guide?

**GOAL 10 · Cleanup gallery** (`comparison`)

**Outcome** The user can switch between candidates at the same scale.

**Offer when** two or more cleanups need comparison

**Criteria**

- New batches keep earlier IDs, parent links and review marks.
- The crop stays fixed and the visible image matches the selected ID.

**Reopen if**

- The view shifts or no candidate meets the brief.

**User choice for this offer** Select a candidate or request a different treatment.

**Done when** A passing image is preserved and any requested comparison is resolved.

## 08–10 · Match the delivery requirements

### 08–10 · Choose the finish (`finish`)

**Agent** Match the format. Check what each repair fixed and what else changed.

- **MUST** Keep the original. Compare each edit at matching bounds and in context. Restore weaker or neutral changes, show uncertain alternatives and test the improved parts together. Review the new whole before selection.
- **MUST** Reconstruct all visible marks for a fully vector delivery.
- **MUST** Recheck affected regions and the whole after assembly or adjustment.
- **MUST** Record consequential attempts as local correction cases, including regressions and reversions.
- **MUST** Offer a region picker for a requested mix and sliders when the user wants them or the strength is open.

**Choose one**

- **Raster** Keep the reviewed image.
- **Editable** Redraw, assemble or refine as needed.

**Done when** The selected route meets the requested format and editing needs.

## 11–12 · Check the whole picture and files

### 11 · Review at delivery size (`review`)

**Agent** Judge the whole first. Check the brief, structure, style and editing needs separately.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.
- **MUST** Record actual human feedback separately from agent judgments and automated checks.

**GOAL 11 · Whole-picture review** (`final-review`)

**Outcome** The finished image can be judged independently of the intermediate checks.

**Criteria**

- The intended impression holds at full size and in a thumbnail. Critical details read in context.

**Reopen if**

- The combined impression fails or a required cue disappears.

**Done when** The picture holds up on its own and meets the brief at delivery size.

### 12 · Deliver and record (`deliver`)

**Agent** Verify files and local correction records. Save the preview and notes.

- **MUST** Keep the artwork, a representative preview and the study notes.
- **MUST** Check the versions cited by each repair. Keep raw cases and personal feedback out of shared files.

**GOAL 12 · Delivery files** (`delivery`)

**Outcome** The recipient can open the artwork and make any required edits.

**Criteria**

- The export reopens and the intended edit works without undeclared source files.
- Shared files exclude local review records and restricted evidence.

**Reopen if**

- A dependency is missing or a restricted asset remains embedded.

**Done when** The reopened files meet the agreed format, dimensions and sharing limits.

## Where to resume

- **05 · Inspect the guide** If the agent check fails, resume at **03 · Draw the colour roughs** (`roughs`).
- **07 · Review each return** If the agent check fails, resume at **06 · Clean up the guide** (`cleanup`).
