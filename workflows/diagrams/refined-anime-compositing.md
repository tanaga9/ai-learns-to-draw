<!-- Generated from workflow YAML. Edit the definition and rebuild. -->

# Refined Anime Compositing (RAC) · Experimental workflow

Follow the steps in each phase. Stage numbers follow the shared production sequence. Goals are numbered within this workflow and have their own outcomes and criteria. Skip unused routes without marking their goals complete.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 500
    rankSpacing: 32
---
flowchart TB
  p_brief["00 · Start with the solo image<br/>GOAL 01 · Solo image and brief — approval required"]:::approval
  p_layout["01–02 · Design one addition around the lead<br/>Choose one · A · Separate layer / B · Inpaint a draft / C · Explore open space<br/>GOAL 02 · Placement and drawing guides<br/>GOAL 03 · Approved view<br/>Approval required when 3D is required or needed to resolve a spatial question"]:::approval
  p_roughs["03–05 · Draw the new forms in context<br/>Run when inventing the composition or principal forms on the full route<br/>GOAL 04 · Selected guide for the addition"]:::optional
  p_layers["06–09 · Finish and insert the new layer<br/>GOAL 05 · Reversible addition"]:::standard
  p_decision["09–10 · Keep, revise or remove the addition<br/>GOAL 06 · Decision for this addition"]:::standard
  p_delivery["11–12 · Verify the selected whole<br/>GOAL 07 · Lead in the finished scene"]:::standard
  p_brief --> p_layout
  p_layout --> p_roughs
  p_layout -. skip .-> p_layers
  p_roughs --> p_layers
  p_layers --> p_decision
  p_decision --> p_delivery
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Start with the solo image

### 00 · Preserve the lead (`direction`)

**Project State gate** `direction`

**Agent** Start with the solo image. Protect the lead and plan to create each supporting element for this scene.

- **MUST** Propose the least complex route that can preserve the fixed cues. Name the unresolved spatial question, editing needs, permissions, reason and fallback. A recommendation grants no approval.
- **MUST** Use the Visual Development Board for open visual choices, a requested board or planned 3D. Preserve guides and record marks separately from approval.
- **MUST** Register the source version, protected features, allowed additions and edit limits. Pass direction before 01. Verify sharing separately.
- **MUST** Keep the original intact. The existing image is required, so a text-only start cannot replace it.
- **MUST** Inspect the original for light and focus before extraction. Keep any generation metadata private and separate identity from reusable treatment.
- **MUST** Treat optional references as design guidance. Use existing pixels for an addition only when reuse is intended, permitted and fits the scene.

**GOAL 01 · Solo image and brief** (`direction`)

**Outcome** The artist knows what must remain compelling about the lead.

**Criteria**

- Identify the source, defining expression or gesture, protected areas, framing, light, editing freedom and delivery format.

**Reopen if**

- The lead, interaction, framing or proposed addition exceeds the agreed scope.

**User approval required** Agree on the lead image, intended effect and scope for additions.

**Done when** The current decision covers the intended picture and delegated choices.

## 01–02 · Design one addition around the lead

### 01 · Define the new element (`sources`)

**Agent** Give the new person, prop, setting or effect a purpose. Separate any reference cues from the pose, scale and light the scene needs.

- **MUST** Save the current frame for comparison. Use the retained picture to establish perspective, key light and the order of emphasis.
- **MUST** Record what each permitted reference establishes. Design unspecified features within the brief, even when no supporting image exists.
- **MUST** Treat elements that depend on each other for a gesture or contact as one addition.

**Agent check** What will the viewer understand or feel that the current picture leaves open?

**Done when** The intended gain, design cues, starting frame and reason to drop the addition are clear.

### 01 · Choose how to add the element (`method`)

**Agent** Mark fixed pixels, permitted overlap and open space. Choose the input by the editing needs and the question being tested.

- **MUST** Check any cutout against contrasting grounds. Keep the source, soft alpha and binary edit mask separate.
- **MUST** Agree on any alternate guide, the exact trial scope and the destination before submission. Keep exploration separate from accepted work.

**Choose one**

- **A · Separate layer** Keep a complete drawing for independent placement.
- **B · Inpaint a draft** Redraw part of an existing assembly in context.
- **C · Explore open space** Test an addition from the lead and an edit mask.

**Done when** The method, permitted context and required edit controls are clear.

### 02 · Fit the silhouette before detail (`placement`)

**Requires approval at** `direction`

**Agent** Block in the new shape beside the fixed lead. Set depth, gaze and overlap in the final frame. Toggle the shape at thumbnail size.

- **MUST** Use the agreed 2D layout when it resolves perspective, foreshortening, overlap and support. Use 3D when required or when it can resolve a remaining spatial question. Model only the necessary parts. Arrange the board before building.
- **MUST** Pass the layout gate before building any required 3D view.
- **MUST** Check gaze, scale, negative space and overlap. Keep protected features clear. Try moving the addition first if it competes.
- **MUST** Mark contacts, crop limits and how far hidden contours must extend for planned moves. Identify the caster and receiver for each shared shadow.

**GOAL 02 · Placement and drawing guides** (`rac-placement`)

**Outcome** The lead reads first and the addition has room to tell its part of the story.

**Criteria**

- The lead’s defining cue survives at small size. The guide shows where the new form crosses the lead and what remains visible.

**Reopen if**

- A shape divides the face, competes with the gaze or reveals a missing edge.

**Done when** A viable placement preserves the lead and identifies any unresolved spatial question.

### 02 · Verify the shared view (`render`)

**Run when** 3D is required or needed to resolve a spatial question (group `camera-review`)

**Project State gate** `layout`

**Agent** Check the saved camera and contact from a second angle. Show the exact render and its scope.

- **MUST** Wait for explicit approval of this render before preview, roughs or cleanup.

**GOAL 03 · Approved view** (`layout-approval`)

**Outcome** The layout establishes the intended depth and support.

**Criteria**

- The saved frame reproduces the reviewed pose, crop and relevant contacts.

**Reopen if**

- The camera, pose, crop or lighting changes materially.

**User approval required** Approve the shown camera render.

**Done when** The approval identifies the exact render and the relationships it establishes.

### 02 · Revisit the same board (`board-review`)

**Run when** 3D is required or needed to resolve a spatial question (group `camera-review`)

**Requires approval at** `render`

**Agent** Compare the approved render with saved guides. Record design decisions and identify provisional features.

**User choice** Mark details or describe changes.

**Done when** The board review is recorded for this render before any preview or rough assignment.

## 03–05 · Draw the new forms in context

### 03 · Rough the addition in context (`structure`)

**Run when** inventing the composition or principal forms on the full route (group `original`)

**Requires approval at** `direction`

**Project State gate** `rough`

**Agent** Have three isolated artists rough the same composition around the fixed lead. Check each structure before colour.

- **MUST** Use only permitted context. Mark the lead and retained layers as fixed in the shared brief. Keep their originals for assembly.
- **MUST** Draw the addition for the agreed view. Adapt reference details to the new pose, foreshortening, drape, light and contacts.
- **MUST** Carry forward settled choices without asking again. Specify crop, pose, contacts, hair flow, clothing, gaze, expression, palette and light where relevant. Identify the controlling source for each feature. Separate fixed cues, adaptations, artist choices and exclusions. Resolve conflicts before assignment.
- **MUST** For 3D, bind the approved render and saved view to projected landmarks, depth order, contact details and relevant masks or lighting guides. Label hidden joints and estimates. Keep guides out of blends and model inputs.
- **MUST** Save each structural rough separately. Compare the whole and matched crops with the layout, then inspect without overlays. Check each change against the brief. Return broken or uncertain supports to the same artist before colour.
- **MUST** Fit design and lighting to each checked structure. Compare against the layout again at the same scale, including grayscale. Reopen the structure if contacts, weight or depth order drift.

**Done when** Each current pass preserves the layout, identities, contacts and shared light.

### 04–05 · Choose the full-frame guide (`mixer`)

**Run when** inventing the composition or principal forms on the full route (group `original`)

**Agent** Open Rough Mixer for the three current passes. Verify the choice before deriving any group guides.

- **MUST** As soon as all three current roughs are registered, save their unblurred equal mean and open Rough Mixer. Repeat after revisions. Let the user adjust weights and lighting or keep the mean.
- **MUST** Return each rough to its original artist for independent revisions. Preserve earlier versions. Rebuild the unblurred equal-weight mean from the three current passes and review all four.
- **MUST** Review the selected full-resolution PNG against the three roughs and mean. Record its revision and settings. For Stage 1 use that guide or verify and document the smaller frame or layer guides derived from it.
- **MUST** If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.

**GOAL 04 · Selected guide for the addition** (`rac-guide`)

**Outcome** Every new layer can be checked against the same composition.

**Criteria**

- The selected PNG preserves the required gaze, overlaps and contacts at full size.

**Reopen if**

- A rough changes or a required cue disappears in the blend.

**User choice** Keep the mean, adjust the mix or delegate the choice.

**Done when** The selection is settled and the full-size guide verified.

## 06–09 · Finish and insert the new layer

### 06–07 · Finish the addition in context (`cleanup`)

**Run when** a separate layer needs model-assisted cleanup

**Project State gate** `cleanup`

**Agent** Finish the new element from the verified layer guide. Return it to the planned position and inspect it together with the original lead.

- **MUST** Derive guides from the reviewed selection. Record any permitted exception and its source when working from an existing image.
- **MUST** Keep connected gestures together. Verify guide, crop, mask, padding, scale, context and sharing before each submission.
- **MUST** Request the addition alone with transparency where supported. Omit context from the returned layer. Record the mapping back to the full frame.
- **MUST** Preserve the submitted input and original return. Follow the shared comparison and gallery rules.
- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.

**Done when** The reviewed returns fit the frame and preserve the agreed relationships.

### 06–07 · Test a masked addition (`inpaint`)

**Run when** B or C is explicitly in scope

**Project State gate** `cleanup`

**Agent** For B use the registered draft. For C use the lead with open space. Inspect the entire guide and stencil before each trial.

- **MUST** Keep the full production route for new principal forms. Document any approved guide exception and keep exploratory trials separate.
- **MUST** Check permission for the whole frame including protected pixels. Preserve the raw result and verify a separate protected copy.
- **MUST** Compare whole frames and contact details. Check every limb and the receiving surface. Match actual seeds and masks for paired tests.
- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.

**Done when** The comparison is recorded. Stop exploratory work here until a production use is agreed.

### 08–09 · Add a removable layer (`assembly`)

**Agent** Place the new artwork at its planned depth. Mask it if needed. Keep its shadows and adjustments switchable with it.

- **MUST** Draw simple supporting marks directly in the scene where appropriate. Keep the new layer separate from the lead.
- **MUST** Check the result at its intended size. If perspective, gaze or contact fails, revise the new drawing before adjusting the lead.
- **MUST** Preserve the original lead. Use a separate mask for a background insertion if the source is flat. Save the plain assembly before finishing.
- **MUST** Reconstruct marks where required. Check edges on light, dark and intended backgrounds and contacts without shadows.
- **MUST** A removable patch restores the earlier picture. Independent movement also needs the hidden drawing and background.

**Agent check** Does hiding the addition and its effects restore the previous picture?

**GOAL 05 · Reversible addition** (`rac-assembly`)

**Outcome** The artist can remove the new element without disturbing earlier choices.

**Criteria**

- Compare the hidden state with the saved starting frame. Check for leftover edges, colour shifts and shadows.

**Reopen if**

- A previous layer changes unexpectedly or the addition leaves a trace.

**Done when** The first assembly and its restored starting state have been checked.

## 09–10 · Keep, revise or remove the addition

### 09–10 · Compare with and without (`integration`)

**Agent** Compare face shadows, rim light, contrast and focus in the whole picture. Check against the previous picture and the solo lead.

- **MUST** Keep a useful addition as the next starting version. Otherwise adjust it or restore the previous version. Resolve any unmet Must.
- **MUST** For another addition within scope, repeat from 01 with the current version and check applicable gates. Reopen direction for material changes.
- **SHOULD** Offer a Finish Board for open choices and per-part controls for adjustments. Preserve trials separately.

**Agent check** Is the intended gain visible while the lead still draws the eye first?

**GOAL 06 · Decision for this addition** (`rac-contribution`)

**Outcome** The next pass starts from the strongest retained version.

**Criteria**

- Record the visible contribution, any cost to the lead and the selected version separately from trial settings.

**Reopen if**

- The new element adds clutter or the combined accents overwhelm the lead.

**User choice** Keep, revise or remove. Repeat from 01 for another addition or finish at 11. Delegate if desired.

**Done when** The retained version is clear. Proceed to 11 when the brief is met and no further addition is needed.

## 11–12 · Verify the selected whole

### 11 · Check the picture and the edits (`review`)

**Agent** Judge the whole at delivery size. Inspect the critical overlap closely and in context. Replay the promised edits and restore the chosen version.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.

**GOAL 07 · Lead in the finished scene** (`rac-finish`)

**Outcome** The scene supports the lead and the selected state can be reproduced.

**Criteria**

- Check the lead’s expression, gesture and emphasis against the solo image. Restoring the edits reproduces the chosen picture.

**Reopen if**

- A shadow stays behind, the focus changes or an export differs from the selection.

**Done when** The picture and requested editing behaviour pass separate checks.

### 12 · Preserve the selected state (`save`)

**Agent** Save the layered master, representative export and notes on sources, masks, shared shadows and editing limits.

- **MUST** Check hidden content against sharing limits. Deliver only cleared files and identify retained raster and generated material.

**Done when** The selected image, editable work and source record are accounted for.
