<!-- Generated from workflow YAML. Edit the definition and rebuild. -->

# Character, gesture and contact workflow

Follow the steps in each phase. Stage numbers follow the shared production sequence. Goals are numbered within this workflow and have their own outcomes and criteria. Skip unused routes without marking their goals complete.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 500
    rankSpacing: 32
---
flowchart TB
  p_character["00 · Agree on identity and action<br/>GOAL 01 · Visual Development Board<br/>Run when visual comparison, a user sketch or a board is needed, or 3D is planned<br/>GOAL 02 · Character brief — approval required"]:::approval
  p_pose["01–02 · Make the gesture readable<br/>GOAL 03 · Gesture study<br/>GOAL 04 · Camera render<br/>Approval required when the brief requires 3D or a spatial question needs it<br/>GOAL 05 · Design review on the same board<br/>Run when the brief requires 3D or a spatial question needs it"]:::approval
  p_guide["03–05 · Keep the figure consistent across roughs<br/>GOAL 06 · Reviewed structure<br/>GOAL 07 · Aligned figure roughs"]:::standard
  p_finish["06–12 · Check the character in the finished frame<br/>GOAL 08 · Contact comparison<br/>GOAL 09 · Character review"]:::standard
  p_character --> p_pose
  p_pose --> p_guide
  p_guide --> p_finish
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Agree on identity and action

### 00 · Visual Development Board (`board`)

**Run when** visual comparison, a user sketch or a board is needed, or 3D is planned

**Agent** Compare existing references and user guides. Keep space for sketches and any approved render.

- **MUST** Use the board for an unclear direction, combining reference details, a user drawing, an explicit request or planned 3D. Reuse an existing board for local edits. Settled 2D work can go straight to the brief.
- **MUST** Keep the editable board location and a snapshot of the agreed cues. Read back saved marks within their scope.
- **MUST NOT** Start a new drawing just because a board is open.
- **MUST NOT** Treat a mark as approval or infer a preference from an unmarked option.

**GOAL 01 · Visual Development Board** (`references`)

**Outcome** The user can identify the pose, expression and design cues to keep.

**Criteria**

- Each cue identifies the reference or guide and its intended use.

**Reopen if**

- A new mark changes the intended pose or design.

**User choice** Mark details or sketch a guide.

**Done when** The agreed cues and open choices are recorded.

### 00 · Define the character (`identity`)

**Project State gate** `direction`

**Agent** Choose a route that preserves the expression, gesture, pose and essential contacts.

- **MUST** Propose the least complex route that can preserve the fixed cues. Name the unresolved spatial question, editing needs, permissions, reason and fallback. A recommendation grants no approval.
- **MUST** Register the complete brief and verify the direction gate before production.
- **MUST NOT** Treat a reference choice or an exploration decision as production approval.
- **SHOULD** Use permitted pose references to resolve an open technique. Respect the requested style.

**GOAL 02 · Character brief** (`direction`)

**Outcome** The pose, expression and key contacts describe one character in action.

**Criteria**

- The combined brief identifies the defining features and which surfaces meet.

**Reopen if**

- The identity, gesture or required contact changes.

**User approval required** Approve the full direction.

**Done when** The user has approved the combined production brief and the current decision is recorded.

## 01–02 · Make the gesture readable

### 01–02 · Stage the gesture (`pose`)

**Requires approval at** `identity`

**Agent** Check silhouette, weight and overlap. Use 2D if the crop settles the spatial relationships.

- **MUST** Use the agreed 2D layout when it resolves perspective, foreshortening, overlap and support. Use 3D when required or when it can resolve a remaining spatial question. Model only the necessary parts. Arrange the board before building.

**GOAL 03 · Gesture study** (`pose`)

**Outcome** The silhouette shows where the weight falls.

**Criteria**

- The limbs lead to the support and the key overlap reads at thumbnail size.

**Reopen if**

- The pose reads as floating or an essential prop is hidden.

**Done when** The crop shows the action and how the figure is supported.

### 02 · Verify the blockout (`blockout`)

**Run when** the brief requires 3D or a spatial question needs it (group `camera-review`)

**Project State gate** `layout`

**Agent** Show the chosen view. Check the contact from another angle.

- **MUST** Wait for explicit approval of the shown render before previews, roughs or cleanup.
- **MUST NOT** Treat a camera adjustment as approval of the rendered crop.

**GOAL 04 · Camera render** (`layout-approval`)

**Outcome** The user can judge the exact crop, pose and lighting together.

**Criteria**

- The saved view reproduces the shown frame and required contacts.

**Reopen if**

- The camera, crop, pose or lighting changes materially.

**User approval required** Approve the camera render.

**Done when** The user has approved this version of the render and the decision is recorded.

### 02 · Return to the same board (`board-review`)

**Run when** the brief requires 3D or a spatial question needs it (group `camera-review`)

**Requires approval at** `blockout`

**Agent** Compare the approved pose and contacts with the original guides. Settle expression, hair and clothing.

- **MUST** Place the exact approved render on the same Visual Development Board. Preserve earlier marks and versions.
- **MUST** Show the comparison and read back any changes. Reopen affected approvals if the brief or layout changes materially.
- **MUST** Record the reviewed board and render versions and the scope of each approved cue.

**GOAL 05 · Design review on the same board** (`design-review`)

**Outcome** The rough artists know what to keep from the render and what to redraw.

**Criteria**

- The approved structure, provisional details and agreed refinements are distinct.
- The review matches the current render and saved guides.

**Reopen if**

- The render changes or a new mark affects the design.

**User choice** Mark what to keep or change, or describe it in chat.

**Done when** The review is recorded and no blocking design decision remains.

## 03–05 · Keep the figure consistent across roughs

### 03 · Finalize the rough brief (`rough-brief`)

**Requires approval at** `identity`

**Agent** Combine the agreed 2D layout or reviewed 3D cues with the design. Set priorities by feature.

- **MUST** Carry forward settled choices without asking again. Specify crop, pose, contacts, hair flow, clothing, gaze, expression, palette and light where relevant. Identify the controlling source for each feature. Separate fixed cues, adaptations, artist choices and exclusions. Resolve conflicts before assignment.
- **MUST** For 3D, bind the approved render and saved view to projected landmarks, depth order, contact details and relevant masks or lighting guides. Label hidden joints and estimates. Keep guides out of blends and model inputs.

**Done when** Every artist can use the same anchors and knows what remains open.

### 03 · Check structure before colour (`structure`)

**Requires approval at** `identity`

**Project State gate** `rough`

**Agent** Give all three artists the same brief and layout. Each draws a separate structural rough in isolation.

- **MUST** Save each structural rough separately. Compare the whole and matched crops with the layout, then inspect without overlays. Check each change against the brief. Return broken or uncertain supports to the same artist before colour.

**Agent check** Can the viewer follow the forms through overlaps and identify their supports?

**GOAL 06 · Reviewed structure** (`structure`)

**Outcome** Each pass preserves the approved spatial relationships before colour.

**Criteria**

- The full frame and a critical overlap match the layout at the same scale.
- Each artist has a separate drawing and a recorded review of support and depth order.

**Reopen if**

- A guide changes or a revision obscures a contact or breaks the pose.

**Done when** The lead has checked each current structure and resolved critical uncertainties.

### 03–05 · Review in Rough Mixer (`roughs`)

**Agent** Colour each checked structure independently. Open Rough Mixer for the three passes and inspect the selected mix.

- **MUST** Check current render approval when using 3D.
- **MUST** Keep the three passes isolated and preserve each original.
- **MUST** Fit design and lighting to each checked structure. Compare against the layout again at the same scale, including grayscale. Reopen the structure if contacts, weight or depth order drift.
- **MUST** Return each rough to its original artist for independent revisions. Preserve earlier versions. Rebuild the unblurred equal-weight mean from the three current passes and review all four.
- **MUST** As soon as all three current roughs are registered, save their unblurred equal mean and open Rough Mixer. Repeat after revisions. Let the user adjust weights and lighting or keep the mean.
- **MUST** If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.
- **MUST** Review the selected full-resolution PNG against the three roughs and mean. Record its revision and settings. For Stage 1 use that guide or verify and document the smaller frame or layer guides derived from it.
- **SHOULD** Flag provisional mannequin shapes and colours in the rough brief.

**GOAL 07 · Aligned figure roughs** (`rough`)

**Outcome** Each artist keeps the same gaze, contact landmarks and crop.

**Criteria**

- Each original matches the gaze, contact points and crop in the chosen layout.
- Compare gaze, joint structure and contacts in the equal mean and the chosen guide.

**Reopen if**

- The gaze shifts, a joint becomes ambiguous or a required contact is lost.

**User choice** Keep the equal mean or choose a mix for cleanup.

**Done when** The selected guide preserves the expression, weight and supports.

## 06–12 · Check the character in the finished frame

### 06–10 · Preserve the pose (`cleanup`)

**Agent** Compare the cleanup with the guide at matching scale. Test edits separately and together.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.
- **MUST** Keep the original. Compare each edit at matching bounds and in context. Restore weaker or neutral changes, show uncertain alternatives and test the improved parts together. Review the new whole before selection.
- **MUST** Follow the common cleanup and delivery routes. Locate the first version that lost a required cue.

**GOAL 08 · Contact comparison** (`contact`)

**Outcome** Matching views show whether the figure still touches the intended surface.

**Criteria**

- Both sides of the contact align with the supporting forms in close-up and in the full pose.

**Reopen if**

- A hand misses its object or a joint shifts against its support.

**Done when** The chosen version retains the expression, grip, support and crop after any edits.

### 11–12 · Judge the whole (`finish`)

**Agent** Check presence, likeness and gesture at delivery size. Evaluate style separately.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.
- **MUST** Record actual human feedback separately from agent judgments and automated checks.

**GOAL 09 · Character review** (`figure-review`)

**Outcome** The full picture conveys the intended identity and action.

**Criteria**

- The first impression holds when gaze, anatomy, hair, clothing and any essential prop are checked in context.

**Reopen if**

- The face works in isolation but the whole gesture fails.

**Done when** The delivered figure meets the agreed direction and the review records any uncertainty.
