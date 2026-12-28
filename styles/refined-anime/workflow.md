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
  p_brief["00 · Agree on what to draw<br/>GOAL 01 · Selectable references<br/>Run when visual choices are open or a board is requested<br/>GOAL 02 · Written visual brief — approval required"]:::approval
  p_composition["01–02 · Stage the gesture and camera<br/>GOAL 03 · Adjustable 3D layout<br/>Approval required when using a 3D blockout"]:::approval
  p_guide["03–05 · Prepare the cleanup guide<br/>GOAL 04 · One matching rough per artist<br/>05 · Check the guide<br/>In parallel · Eyes and face / Hair and cloth"]:::standard
  p_cleanup["06–07 · Preserve the expression through cleanup<br/>GOAL 05 · Cleanup comparison viewer<br/>Offer when two or more cleanups need comparison"]:::standard
  p_finish["08–10 · Give the user control over the finish<br/>Choose only the steps needed<br/>08 · Redraw selected forms<br/>Run when reconstructing editable marks<br/>GOAL 06 · Editable vector redraw<br/>09 · Unify the lighting<br/>Run when assembling layers<br/>GOAL 07 · Source picker by region<br/>Offer when the user wants to mix sources by region<br/>10 · Test one change<br/>Run when a refinement is needed<br/>GOAL 08 · Independent adjustments<br/>Offer when the user wants sliders or the strength is undecided"]:::optional
  p_delivery["11–12 · Review and deliver the whole picture"]:::standard
  p_brief --> p_composition
  p_composition --> p_guide
  p_guide --> p_cleanup
  p_cleanup --> p_finish
  p_cleanup -. skip .-> p_delivery
  p_finish --> p_delivery
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Agree on what to draw

### 00 · Compare references (`board`)

**Run when** visual choices are open or a board is requested

**Agent** Show different ways to combine presence and charm on the Mood Board.

- **MUST NOT** Treat an unmarked option as rejection or a selection as approval of the full brief.

**GOAL 01 · Selectable references** (`references`)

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

**Agent** Name what gives the figure presence and where a quieter charm will show.

- **MUST** Include pose, contacts, framing, lighting, exclusions and choices left open.
- **MUST** Register the agreed brief and verify the direction gate before 01.

**GOAL 02 · Written visual brief** (`direction`)

**Outcome** The brief separates requirements from open choices.

**Criteria**

- The combined brief names both the source of poise and the cue for warmth.
- Fixed details and open choices are distinct.

**Reopen if**

- A required condition changes or conflicts with another.

**User approval required** Agree on the full brief, including poise and warmth.

**Done when** The user has approved the full current brief and the decision is recorded.

## 01–02 · Stage the gesture and camera

### 01 · Choose the focal point (`emphasis`)

**Requires approval at** `direction`

**Agent** Reserve the strongest contrast for the gaze, gesture or other defining feature.

- **SHOULD** Test the most uncertain high-impact relationship first.

**Done when** The focal cue and the competing accents to restrain are named.

### 02 · Stage the gesture (`silhouette`)

**Agent** Group the silhouette and broad shadows. Test the pose at thumbnail size.

**Agent check** Is the intended action clear before adding facial detail?

**Done when** The action and support read at thumbnail size.

### 02 · Check the camera (`blockout`)

**Run when** using a 3D blockout

**Project State gate** `layout`

**Agent** Check the head turn, overlaps and support in the chosen crop.

- **MUST** Show the chosen render and wait for approval before previews or roughs.
- **MUST NOT** Treat a chosen camera angle as approval of the crop.

**GOAL 03 · Adjustable 3D layout** (`layout-approval`)

**Outcome** The camera can move while pose and lighting stay fixed.

**Criteria**

- Moving the camera alone leaves pose and lighting intact.
- The saved view reproduces the crop and visible contacts shown to the user.

**Reopen if**

- The view, pose or lighting changes materially.

**User approval required** Adjust the view if needed and approve the rendered crop before roughs or previews.

**Done when** The user has approved the exact camera render and its scope is recorded.

## 03–05 · Prepare the cleanup guide

### 03 · Direct all three roughs (`roughs`)

**Requires approval at** `direction`

**Project State gate** `rough`

**Agent** Give three independent artists the same gesture, gaze and expression. Leave local contours open.

- **MUST** Verify current approval of the camera render when using 3D.
- **MUST** Keep the three passes isolated and save each original.

**GOAL 04 · One matching rough per artist** (`rough`)

**Outcome** Each rough matches the chosen pose and framing.

**Criteria**

- Each original matches the approved view or 2D layout in pose, contacts and crop.

**Reopen if**

- A required anchor drifts in any rough.

**Done when** Three independent originals share the intended anchors.

### 04 · Compare the mean (`mean`)

**Agent** Average the roughs equally without blur. View all four at the same scale.

- **MUST** Preserve the mean before testing a repair.

**Agent check** Do the roughs agree on the key gesture and gaze?

**Done when** The unblurred mean is saved and the roughs agree on the required anchors.

### 05 · Check the guide (`inspect`)

**Agent** Trace the expression and the pose through the mean.

**In parallel**

- **Eyes and face** Check lid angles, iris overlap and how the cheeks follow the mouth.
- **Hair and cloth** Check the locks around the skull and how folds follow the pose.

**Done when** Both checks identify which cues survived and which need repair.

### 05 · Protect the expression (`guide`)

**Agent** Name the cue that carries warmth, such as a lifted lower lid. Preserve it along with weight and contact.

- **MUST** If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.

**Done when** The guide preserves the required expression, weight and contacts.

## 06–07 · Preserve the expression through cleanup

### 06 · Direct the cleanup (`cleanup`)

**Requires approval at** `direction`

**Project State gate** `cleanup`

**Agent** Use the reviewed mean. Keep the gesture clear. Group light and shadow before adding glints.

- **MUST** Use the equal-weight mean for Stage 1 unless a documented guide exception applies.

**Done when** The submitted guide and the unedited return are available for review.

### 07 · Inspect each result (`compare`)

**Agent** Judge the whole first. Compare gaze and contact with the guide. Check that glints leave the pupils readable.

- **MUST** Inspect each return even when there is only one.
- **MAY** Send one passing image directly to final review.

**Agent check** Did cleanup preserve the warmth visible in the guide?

**GOAL 05 · Cleanup comparison viewer** (`comparison`)

**Outcome** Users can compare full images and matching close-ups.

**Offer when** two or more cleanups need comparison

**Criteria**

- At fixed zoom, switching images keeps the same detail in view.
- The selected ID matches the visible candidate.

**Reopen if**

- The crops differ or no candidate works.

**User choice for this offer** Choose a cleanup or request a different degree of change.

**Done when** A passing candidate is preserved and any requested comparison is resolved.

## 08–10 · Give the user control over the finish

### 08 · Redraw selected forms (`redraw`)

**Run when** reconstructing editable marks

**Agent** Vary line weight around lids and sleeves. Keep intentional gaps and turns at joints.

**Agent check** Do the same overlaps and expression survive the redraw?

**GOAL 06 · Editable vector redraw** (`redraw`)

**Outcome** The chosen parts can be edited as vector paths.

**Criteria**

- Editing one mark changes the intended region without shifting the rest of the picture.

**Reopen if**

- A required edit fails or another part shifts.

**User choice** Specify which parts need editable marks.

**Done when** The required marks remain editable and the redraw holds up at delivery size.

### 09 · Unify the lighting (`assemble`)

**Run when** assembling layers

**Agent** Follow the light across skin, hair and cloth. Check that hair shine wraps around the head.

- **MUST** Keep accepted regions fixed while testing a replacement.

**Agent check** Do the edges and shadows agree across layers?

**GOAL 07 · Source picker by region** (`regions`)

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

**GOAL 08 · Independent adjustments** (`controls`)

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

**Agent** Check the picture and brief first. Then read the anime silhouette, expression and order of emphasis.

- **MUST** Judge the complete illustration independently of its intermediate results.

**Agent check** Does the character feel composed and quietly charming at the same time?

**Done when** The whole picture meets the brief and conveys both composure and charm.

### 12 · Record the decision (`record`)

**Agent** Save the result and the cues that worked. Separate style fit, personal preference and user acceptance.

- **MUST NOT** Infer human acceptance from an agent review or an automated check.

**Done when** The artwork, preview and review notes are saved with any open decisions identified.

## Where to resume

- **04 · Compare the mean** If the agent check fails, resume at **03 · Direct all three roughs** (`roughs`).
- **07 · Inspect each result** If the agent check fails, resume at **06 · Direct the cleanup** (`cleanup`).
