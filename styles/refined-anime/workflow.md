<!-- Generated from workflow YAML. Edit the definition and rebuild. -->

# Refined Anime workflow

Follow the steps in each phase. Stage numbers follow the shared production sequence. Goals are numbered within this workflow and have their own outcomes and criteria. Skip unused routes without marking their goals complete.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 500
    rankSpacing: 32
---
flowchart TB
  p_brief["00 · Agree on what to draw<br/>GOAL 01 · Visual Development Board<br/>Run when visual comparison, a user sketch or a board is needed, or 3D is planned<br/>GOAL 02 · Written visual brief — approval required"]:::approval
  p_early["00a · Early txt2img<br/>Run when the agreed brief permits a text-only result and the user authorizes generation<br/>GOAL 03 · Decision on the original — approval required<br/>Choose one · Deliver original / Redraw / Plan layout"]:::optional
  p_composition["01–02 · Stage the gesture and camera<br/>GOAL 04 · Adjustable 3D layout<br/>Approval required when the brief requires 3D or a spatial question needs it<br/>GOAL 05 · Design review on the same board<br/>Run when the brief requires 3D or a spatial question needs it"]:::approval
  p_guide["03–05 · Prepare the cleanup guide<br/>GOAL 06 · Reviewed structure<br/>GOAL 07 · One matching rough per artist<br/>05 · Check the guide<br/>In parallel · Eyes and face / Hair and cloth"]:::standard
  p_cleanup["06–07 · Preserve the expression through cleanup<br/>GOAL 08 · Cleanup gallery<br/>Offer when two or more cleanups need comparison"]:::standard
  p_finish["08–10 · Give the user control over the finish<br/>Choose only the steps needed<br/>08 · Redraw selected forms<br/>Run when the user selects a redraw at 00a or a correction or editable marks are needed<br/>GOAL 09 · Selected redraw<br/>09 · Unify the lighting<br/>Run when assembling layers<br/>GOAL 10 · Source picker by region<br/>Offer when the user wants to mix sources by region<br/>10 · Test one change<br/>Run when a refinement is needed<br/>GOAL 11 · Independent adjustments<br/>Offer when the user wants sliders or the strength is undecided"]:::optional
  p_delivery["11–12 · Review and deliver the whole picture"]:::standard
  p_brief --> p_early
  p_brief -. skip .-> p_composition
  p_early -->|"Plan layout"| p_composition
  p_composition --> p_guide
  p_guide --> p_cleanup
  p_early -->|"Redraw"| p_finish
  p_cleanup --> p_finish
  p_early -->|"Deliver original"| p_delivery
  p_cleanup -. skip .-> p_delivery
  p_finish --> p_delivery
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Agree on what to draw

### 00 · Visual Development Board (`board`)

**Run when** visual comparison, a user sketch or a board is needed, or 3D is planned

**Agent** Compare existing references and user guides. Keep space for sketches and any approved render.

- **MUST** Use the board for an unclear direction, combining reference details, a user drawing, an explicit request or planned 3D. Reuse an existing board for local edits. Settled 2D work can go straight to the brief.
- **MUST** Keep the editable board location and a snapshot of the agreed cues. Read back saved marks within their scope.
- **MUST NOT** Start a new drawing just because a board is open.
- **MUST NOT** Treat a mark as approval or infer a preference from an unmarked option.

**GOAL 01 · Visual Development Board** (`references`)

**Outcome** Users can mark individual features on the reference board.

**Criteria**

- Each mark identifies one feature and its source on the board.
- The readback distinguishes preferences from exclusions.

**Reopen if**

- A mark could refer to several features.

**User choice** Mark preferred features and exclusions.

**Done when** The user can identify what carries into the brief and what remains open.

### 00 · Pair poise with warmth (`direction`)

**Project State gate** `direction`

**Agent** Name the cues for presence and charm. Propose a route that protects them.

- **MUST** Propose the least complex route that can preserve the fixed cues. Name the unresolved spatial question, editing needs, permissions, reason and fallback. A recommendation grants no approval.
- **MUST** Use the agreed reference cues and any user guides. Leave open camera choices for layout at 02.
- **MUST** Include pose, contacts, framing, lighting, exclusions and choices left open.
- **MUST** Register the agreed brief and verify the direction gate before 00a or 01.
- **MAY** Draw composition sketches only on explicit user request. Agree on the scope and pass the concepts gate first. For production, bind the chosen version to the full brief.

**GOAL 02 · Written visual brief** (`direction`)

**Outcome** The brief separates requirements from open choices.

**Criteria**

- The combined brief names both the source of poise and the cue for warmth.
- Fixed details and open choices are distinct.

**Reopen if**

- A required condition changes or conflicts with another.

**User approval required** Agree on the full brief, including poise and warmth.

**Done when** The user has approved the full current brief and the decision is recorded.

## 00a · Early txt2img

### 00a · Early txt2img (`early-txt2img`)

**Run when** the agreed brief permits a text-only result and the user authorizes generation

**Requires approval at** `direction`

**Project State gate** `early-txt2img`

**Agent** Generate from the agreed text alone. Review each original and show all candidates at equal size.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.
- **MUST** Offer this route at 00. Skip for independent drawing, required 3D or exact spatial control.
- **MUST** Verify backend and sharing permission. Use text alone and multiple seeds where supported. Save every original and its settings privately.
- **MUST** Review each whole at delivery size for quality, poise, warmth, contacts and exclusions. Distinguish local repairs from a failed premise.
- **MUST** Wait for an explicit decision. For more seeds repeat 00a within scope. For a changed brief return to 00.
- **MUST NOT** Promote a comparison trial, a board mark or a shortlist. Keep these candidates out of roughs, the mean and cleanup guides.

**Choose one**

- **Deliver original** Pass early-delivery for the approved raster. Go to **11 · Judge at delivery size**.
- **Redraw** Pass early-redraw for the chosen source and scope. Go to **08 · Redraw selected forms**.
- **Plan layout** Keep the agreed brief and start at 01.

**Agent check** Does one image meet the brief and format, or can a specific redraw resolve the gap?

**GOAL 03 · Decision on the original** (`early-txt2img`)

**Outcome** The user can accept one original, request a redraw or proceed to layout.

**Criteria**

- The review names the exact image, the approved direction and the intended use.
- Approval for a redraw identifies the change and what must survive it.

**Reopen if**

- The direction, selected file or intended use changes.

**User approval required** Approve one exact original for delivery or redraw, or choose to continue planning.

**Done when** The user chooses a route and any selected original is verified for that use.

## 01–02 · Stage the gesture and camera

### 01 · Choose the focal point (`emphasis`)

**Requires approval at** `direction`

**Agent** Reserve the strongest contrast for the gaze, gesture or other defining feature.

- **SHOULD** Test the most uncertain high-impact relationship first.

**Done when** The focal cue and the competing accents to restrain are named.

### 02 · Stage the gesture (`silhouette`)

**Agent** Check silhouette and support at thumbnail size. Identify any spatial question that still needs 3D.

- **MUST** Use the agreed 2D layout when it resolves perspective, foreshortening, overlap and support. Use 3D when required or when it can resolve a remaining spatial question. Model only the necessary parts. Arrange the board before building.

**Agent check** Is the intended action clear before adding facial detail?

**Done when** The action and support read at thumbnail size.

### 02 · Check the camera (`blockout`)

**Run when** the brief requires 3D or a spatial question needs it (group `camera-review`)

**Project State gate** `layout`

**Agent** Check the head turn, overlaps and support in the chosen crop. Show the camera render for approval.

- **MUST** If the user selected a composition sketch, give the 3D artist that exact version before staging the scene.
- **MUST** Mark provisional face, hair, clothing, colours and lighting. Record the scope of each approved feature.
- **MUST** Show the chosen render alongside any selected image. Explain differences and wait for render approval before previews or roughs.
- **MUST NOT** Treat a chosen camera angle as approval of the crop.

**GOAL 04 · Adjustable 3D layout** (`layout-approval`)

**Outcome** The camera can move while pose and lighting stay fixed.

**Criteria**

- Moving the camera alone leaves pose and lighting intact.
- The saved view reproduces the crop and visible contacts shown to the user.
- The brief distinguishes approved structure from mannequin details to replace.

**Reopen if**

- The view, pose or lighting changes materially.

**User approval required** Adjust the view if needed and approve the rendered crop before roughs or previews.

**Done when** The user has approved the exact camera render and its scope is recorded.

### 02 · Return to the same board (`board-review`)

**Run when** the brief requires 3D or a spatial question needs it (group `camera-review`)

**Requires approval at** `blockout`

**Agent** Compare the approved render with the original guides. Refine expression, hair, clothing and light.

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

## 03–05 · Prepare the cleanup guide

### 03 · Finalize the rough brief (`rough-brief`)

**Requires approval at** `direction`

**Agent** Combine the agreed layout and design. Choose how to draw and test the key gesture.

- **MUST** Carry forward settled choices without asking again. Specify crop, pose, contacts, hair flow, clothing, gaze, expression, palette and light where relevant. Identify the controlling source for each feature. Separate fixed cues, adaptations, artist choices and exclusions. Resolve conflicts before assignment.
- **MUST** Set priorities by feature using the agreed 2D layout or reviewed 3D cues. Use techniques/figure-roughs.md to give each selected risk a drawing operation, a fixed relationship and a visible test. Leave contours open.
- **MUST** For 3D, bind the approved render and saved view to projected landmarks, depth order, contact details and relevant masks or lighting guides. Label hidden joints and estimates. Keep guides out of blends and model inputs.

**Done when** Every artist can use the same anchors and knows what remains open.

### 03 · Check structure before colour (`structure`)

**Requires approval at** `direction`

**Project State gate** `rough`

**Agent** Give all three artists the same brief and layout. Each draws a separate structural rough in isolation.

- **MUST** If a composition sketch was selected, verify that each artist opens the same image ID and revision used for layout.
- **MUST** Record agreed exceptions first. Apply the render only within its approved scope.
- **MUST** Use the agreed 2D layout for structure. When using 3D, verify approval and share the render only for the camera, pose or contacts it establishes.
- **MUST** Resolve conflicts before assignment. Fix the gesture, gaze and expression while leaving local contours open.
- **MUST** Apply the brief's structural tests with guides hidden. Record what carries the action and what remains unclear in each pass.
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

### 03 · Draw the colour roughs (`roughs`)

**Requires approval at** `direction`

**Agent** Each artist develops their own checked structure into a colour rough.

- **MUST** Follow the brief and agreed design references for identity, gaze target, expression, hairstyle, hair volume, garment design, silhouette, palette and mood.
- **MUST** Redraw hair flow, folds and overlaps around the posed body and supports. Rebuild shadows using the approved light or the agreed design if lighting is provisional.
- **MUST** Keep the three passes isolated and save each original.
- **MUST** Repeat the applicable tests after adding hair, clothing and light. Check composure and the softer cue together at delivery size.
- **MUST** Fit design and lighting to each checked structure. Compare against the layout again at the same scale, including grayscale. Reopen the structure if contacts, weight or depth order drift.
- **MUST** Return each rough to its original artist for independent revisions. Preserve earlier versions. Rebuild the unblurred equal-weight mean from the three current passes and review all four.
- **MUST NOT** Trace the reference or share other candidates, board annotations or peer roughs.

**Agent check** Do the chosen hair and clothing designs fit the approved pose and contacts?

**GOAL 07 · One matching rough per artist** (`rough`)

**Outcome** Each rough matches the chosen pose and framing.

**Criteria**

- When a composition image was selected, all three artists used that exact version.
- Each original matches the approved view or 2D layout in pose, contacts and crop.
- Each rough preserves the agreed hair and clothing silhouettes in the new pose.

**Reopen if**

- A selected reference is missing or differs between artists.
- A required anchor drifts in any rough.

**Done when** The three current independent passes share the intended anchors.

### 04 · Open Rough Mixer (`mean`)

**Agent** Compare the three roughs with their equal mean. Try weights and lighting.

- **MUST** Include only the three roughs in the mean. Keep the composition image and layout out of cleanup inputs.
- **MUST** As soon as all three current roughs are registered, save their unblurred equal mean and open Rough Mixer. Repeat after revisions. Let the user adjust weights and lighting or keep the mean.

**Agent check** Do the roughs agree on the key gesture and gaze?

**User choice** Keep the equal mean or choose a mix for cleanup.

**Done when** The equal mean is saved and the intended mix is identified for review.

### 05 · Check the guide (`inspect`)

**Agent** Compare each rough, the mean and the chosen mix with the design and layout.

- **MUST** Repeat the brief's visible tests. Distinguish a shared drawing error from a cue lost only in the blend.

**In parallel**

- **Eyes and face** Check lid angles, iris overlap and how the cheeks follow the mouth.
- **Hair and cloth** Check hair volume and garment cut against the design, then hair flow and folds against the pose.

**Done when** Both checks identify which cues survived and which need repair.

### 05 · Protect the expression (`guide`)

**Agent** Name the cue that carries warmth, such as a lifted lower lid. Preserve it along with weight and contact.

- **MUST** If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.
- **MUST** Review the selected full-resolution PNG against the three roughs and mean. Record its revision and settings. For Stage 1 use that guide or verify and document the smaller frame or layer guides derived from it.

**Done when** The guide preserves the required expression, weight and contacts.

## 06–07 · Preserve the expression through cleanup

### 06 · Direct the cleanup (`cleanup`)

**Requires approval at** `direction`

**Project State gate** `cleanup`

**Agent** Use the chosen mix. Preserve gesture and the balance of light and shadow.

- **MUST** Verify the submitted image against the saved guide or its documented derivative.

**Done when** The submitted guide and the unedited return are available for review.

### 07 · Inspect each result (`compare`)

**Agent** Judge the whole first. Compare gaze and contact with the guide. Check that glints leave the pupils readable.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.
- **MUST** Inspect each return even when there is only one.
- **MUST** Once two returns are comparable, open the project gallery and append later batches.
- **MAY** Send one passing image directly to final review.

**Agent check** Did cleanup preserve the warmth visible in the guide?

**GOAL 08 · Cleanup gallery** (`comparison`)

**Outcome** Users can compare full images and matching close-ups.

**Offer when** two or more cleanups need comparison

**Criteria**

- New batches keep earlier IDs, parent links and review marks.
- At fixed zoom, switching images keeps the same detail in view.
- The selected ID matches the visible candidate.

**Reopen if**

- The crops differ or no candidate works.

**User choice for this offer** Choose a cleanup or request a different degree of change.

**Done when** A passing candidate is preserved and any requested comparison is resolved.

## 08–10 · Give the user control over the finish

### 08 · Redraw selected forms (`redraw`)

**Run when** the user selects a redraw at 00a or a correction or editable marks are needed

**Agent** Compare each change with the original. Test only the improvements together.

- **MUST** Keep the original. Compare each edit at matching bounds and in context. Restore weaker or neutral changes, show uncertain alternatives and test the improved parts together. Review the new whole before selection.
- **MUST** Vary line weight around lids and sleeves. Keep intentional gaps and turns at joints.
- **MUST** For 00a, recheck early-redraw and preserve the original. Register the revision with that parent and compare the agreed changes and protected details.
- **MUST** Check the revised whole at 11. Approval of the source leaves the redraw open.

**Agent check** Do the same overlaps and expression survive the redraw?

**GOAL 09 · Selected redraw** (`redraw`)

**Outcome** Corrections preserve the whole and requested marks are editable.

**Criteria**

- Editing one mark changes the intended region without shifting the rest of the picture.

**Reopen if**

- A required edit fails or another part shifts.

**User choice** Specify which parts need editable marks.

**Done when** The agreed corrections and editability hold up at delivery size.

### 09 · Unify the lighting (`assemble`)

**Run when** assembling layers

**Agent** Follow the light across skin, hair and cloth. Check that hair shine wraps around the head.

- **MUST** Keep accepted regions fixed while testing a replacement.

**Agent check** Do the edges and shadows agree across layers?

**GOAL 10 · Source picker by region** (`regions`)

**Outcome** Switching one region’s source leaves the rest unchanged.

**Offer when** the user wants to mix sources by region

**Criteria**

- Switching a region leaves neighbouring sources and edges intact.

**Reopen if**

- A seam appears or the switch alters another region.

**User choice for this offer** Switch sources in the preview and choose each region.

**Done when** Lighting and edges agree across the assembled picture.

### 10 · Test one change (`refine`)

**Run when** a refinement is needed

**Agent** Keep the expressive cue. Vary one accent, such as a reflection, and compare the crop and whole.

- **MUST NOT** Count a trial value as an accepted setting.

**Agent check** Does the focal point read more clearly without losing warmth?

**GOAL 11 · Independent adjustments** (`controls`)

**Outcome** Users can preview each effect and share its settings.

**Offer when** the user wants sliders or the strength is undecided

**Criteria**

- Replaying the chosen values reproduces the effect and preserves earlier choices.

**Reopen if**

- An effect cannot be isolated or reproduced.

**User choice for this offer** Try the controls, return the values and decide when to stop.

**Done when** The chosen treatment preserves the focal cue and any accepted settings.

## 11–12 · Review and deliver the whole picture

### 11 · Judge at delivery size (`review`)

**Agent** Judge the picture first. Check the brief, structure, style and editability separately.

- **MUST** Judge the picture alone first. Record brief fidelity, structure, style, editability and each Must separately. Keep user preference separate. A failed or uncertain requirement blocks delivery.
- **MUST** Check the anime silhouette, expression and order of emphasis.
- **MUST** For an unchanged 00a original, recheck early-delivery before handoff. Verify any requested redraw separately.
- **MUST** Judge the complete illustration independently of its intermediate results.

**Agent check** Does the character feel composed and quietly charming at the same time?

**Done when** The whole picture meets the brief and conveys both composure and charm.

### 12 · Record the decision (`record`)

**Agent** Save the result and the cues that worked. Separate style fit, personal preference and user acceptance.

- **MUST NOT** Infer human acceptance from an agent review or an automated check.

**Done when** The artwork, preview and review notes are saved with any open decisions identified.

## Where to resume

- **00a · Early txt2img** If the agent check fails, resume at **00 · Pair poise with warmth** (`direction`).
- **04 · Open Rough Mixer** If the agent check fails, resume at **03 · Draw the colour roughs** (`roughs`).
- **07 · Inspect each result** If the agent check fails, resume at **06 · Direct the cleanup** (`cleanup`).
