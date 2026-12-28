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
  p_brief["00 · Define the purpose and visual references<br/>GOAL 01 · Selectable references<br/>Run when key choices are open or a board is requested"]:::standard
  p_explore["00 · Compare explanations<br/>Run when the explanation is open<br/>GOAL 02 · Concept Board — approval required"]:::optional
  p_explore --> stop_study(["Comparison only · END"])
  p_direction["00 · Agree on the production direction<br/>GOAL 03 · Production brief — approval required"]:::approval
  p_layout["01–02 · Set the composition<br/>GOAL 04 · Composition study<br/>GOAL 05 · Camera render<br/>Approval required when using a 3D blockout"]:::approval
  p_guide["03–05 · Build a reliable guide<br/>GOAL 06 · One rough per artist<br/>In parallel · Rough A / Rough B / Rough C<br/>GOAL 07 · Reviewed cleanup guide"]:::standard
  p_cleanup["06–07 · Choose a sound cleanup<br/>GOAL 08 · Cleanup comparison viewer<br/>Offer when two or more cleanups need comparison"]:::standard
  p_finish["08–10 · Match the delivery requirements<br/>Choose one · Raster / Editable"]:::standard
  p_delivery["11–12 · Check the whole picture and files<br/>GOAL 09 · Whole-picture review<br/>GOAL 10 · Delivery files"]:::standard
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

### 00 · Mood Board (`mood`)

**Run when** key choices are open or a board is requested

**Agent** Compare permitted references in tldraw.

- **MUST** Use an editable Mood Board and read back the saved marks.
- **MUST NOT** Infer preferences from unmarked options.

**GOAL 01 · Selectable references** (`references`)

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

**Agent** Combine the idea, framing and priorities.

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

**Agent** Choose tools, layers and early tests.

- **SHOULD** Test uncertain relationships with serious consequences first.
- **SHOULD** Recommend a 3D blockout for uncertain camera, pose, contact or light.

**Done when** The plan names critical relationships, early tests and who can judge them.

### 02 · Set the composition (`layout`)

**Agent** Fix the camera, crop and lighting.

**GOAL 04 · Composition study** (`composition`)

**Outcome** A small view shows the focal point and spatial relationships.

**Criteria**

- The important overlap or separation reads at thumbnail size.

**Reopen if**

- The crop hides a required cue or changes the apparent action.

**Done when** The framing and major shapes support the intended action.

### 02 · Review the 3D view (`render`)

**Run when** using a 3D blockout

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

## 03–05 · Build a reliable guide

### 03 · Draw one composition (`roughs`)

**Requires approval at** `direction`

**Project State gate** `rough`

**Agent** Give three independent artists the same anchors.

- **MUST** Check current render approval when using 3D.
- **MUST** Keep the three passes isolated and preserve each original.

**In parallel**

- **Rough A** Artist 1
- **Rough B** Artist 2
- **Rough C** Artist 3

**GOAL 06 · One rough per artist** (`rough`)

**Outcome** Each pass tests a different rendering of the same composition.

**Criteria**

- Each original matches the shared anchors, contacts and crop.

**Reopen if**

- An artist changes the composition or sees another pass.

**Done when** All three originals are available in the same frame.

### 04 · Blend the roughs (`mean`)

**Agent** Average all three equally without blur.

- **MUST** Register all three in the same frame before averaging.

**Done when** The unblurred equal-weight mean is saved alongside the originals.

### 05 · Inspect the guide (`guide`)

**Agent** Compare the mean with all three originals at the same scale. Check shared landmarks against the layout and any permitted references.

- **MUST** If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.

**Agent check** Do the independent passes offer enough alternatives?

**GOAL 07 · Reviewed cleanup guide** (`guide`)

**Outcome** The guide separates fixed relationships from shapes cleanup may refine.

**Criteria**

- Required contacts remain clear in the guide even where the three originals differ in contour.
- Landmarks shared by all three roughs match the agreed layout and any relevant permitted references.

**Reopen if**

- A required cue is obscured or the originals share a structural error.

**Done when** The guide preserves required relationships and any documented exceptions are resolved.

## 06–07 · Choose a sound cleanup

### 06 · Clean up the guide (`cleanup`)

**Requires approval at** `direction`

**Project State gate** `cleanup`

**Agent** Use the reviewed mean for the first model pass.

- **MUST** Verify current approvals, input permissions, framing and the selected backend before each submission.
- **MUST** Use the equal-weight mean for Stage 1 unless a documented guide exception applies.

**Done when** The exact guide and each unedited return are available for comparison.

### 07 · Review each return (`select`)

**Agent** Judge the whole, then check the guide. Save the chosen image intact.

- **MUST** Inspect even a single return. Compare critical details at matching bounds.
- **MAY** Keep a passing raster for final review if it meets the delivery requirements.

**Agent check** Does the cleanup preserve the relationships in a sound guide?

**GOAL 08 · Cleanup comparison viewer** (`comparison`)

**Outcome** The user can switch between candidates at the same scale.

**Offer when** two or more cleanups need comparison

**Criteria**

- The crop stays fixed and the visible image matches the selected ID.

**Reopen if**

- The view shifts or no candidate meets the brief.

**User choice for this offer** Select a candidate or request a different treatment.

**Done when** A passing image is preserved and any requested comparison is resolved.

## 08–10 · Match the delivery requirements

### 08–10 · Choose the finish (`finish`)

**Agent** Match the requested file and editing needs.

- **MUST** Reconstruct all visible marks for a fully vector delivery.
- **MUST** Recheck affected regions and the whole after assembly or adjustment.
- **MUST** Offer a region picker for a requested mix and sliders when the user wants them or the strength is open.

**Choose one**

- **Raster** Keep the reviewed image.
- **Editable** Redraw, assemble or refine as needed.

**Done when** The selected route meets the requested format and editing needs.

## 11–12 · Check the whole picture and files

### 11 · Review at delivery size (`review`)

**Agent** Judge the whole first. Then verify the brief, exclusions and style.

- **MUST** Record actual human feedback separately from agent judgments and automated checks.

**GOAL 09 · Whole-picture review** (`final-review`)

**Outcome** The finished image can be judged independently of the intermediate checks.

**Criteria**

- The intended impression holds at full size and in a thumbnail. Critical details read in context.

**Reopen if**

- The combined impression fails or a required cue disappears.

**Done when** The picture holds up on its own and meets the brief at delivery size.

### 12 · Deliver and record (`deliver`)

**Agent** Verify files. Save the preview and notes.

- **MUST** Keep the artwork, a representative preview and the study notes.

**GOAL 10 · Delivery files** (`delivery`)

**Outcome** The recipient can open the artwork and make any required edits.

**Criteria**

- The export reopens and the intended edit works without undeclared source files.

**Reopen if**

- A dependency is missing or a restricted asset remains embedded.

**Done when** The reopened files meet the agreed format, dimensions and sharing limits.

## Where to resume

- **05 · Inspect the guide** If the agent check fails, resume at **03 · Draw one composition** (`roughs`).
- **07 · Review each return** If the agent check fails, resume at **06 · Clean up the guide** (`cleanup`).
