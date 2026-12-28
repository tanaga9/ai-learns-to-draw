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
  p_character["00 · Agree on identity and action<br/>GOAL 01 · Character brief — approval required"]:::approval
  p_pose["01–02 · Make the gesture readable<br/>GOAL 02 · Gesture study<br/>GOAL 03 · Camera render<br/>Approval required when using 3D"]:::approval
  p_guide["03–05 · Keep the figure consistent across roughs<br/>GOAL 04 · Aligned figure roughs"]:::standard
  p_finish["06–12 · Check the character in the finished frame<br/>GOAL 05 · Contact comparison<br/>GOAL 06 · Character review"]:::standard
  p_character --> p_pose
  p_pose --> p_guide
  p_guide --> p_finish
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Agree on identity and action

### 00 · Define the character (`identity`)

**Project State gate** `direction`

**Agent** Fix the expression, gesture, pose and essential points of contact.

- **MUST** Register the complete brief and verify the direction gate before production.
- **MUST NOT** Treat a reference choice or an exploration decision as production approval.
- **SHOULD** Use permitted pose references to resolve an open technique. Respect the requested style.

**GOAL 01 · Character brief** (`direction`)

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

**Agent** Check the silhouette, weight and overlaps in the intended crop.

- **SHOULD** Recommend a 3D blockout when viewpoint, light or contact is uncertain.

**GOAL 02 · Gesture study** (`pose`)

**Outcome** The silhouette shows where the weight falls.

**Criteria**

- The limbs lead to the support and the key overlap reads at thumbnail size.

**Reopen if**

- The pose reads as floating or an essential prop is hidden.

**Done when** The crop shows the action and how the figure is supported.

### 02 · Verify the blockout (`blockout`)

**Run when** using 3D

**Project State gate** `layout`

**Agent** Show the chosen view. Check the contact from another angle.

- **MUST** Wait for explicit approval of the shown render before previews, roughs or cleanup.
- **MUST NOT** Treat a camera adjustment as approval of the rendered crop.

**GOAL 03 · Camera render** (`layout-approval`)

**Outcome** The user can judge the exact crop, pose and lighting together.

**Criteria**

- The saved view reproduces the shown frame and required contacts.

**Reopen if**

- The camera, crop, pose or lighting changes materially.

**User approval required** Approve the camera render.

**Done when** The user has approved this version of the render and the decision is recorded.

## 03–05 · Keep the figure consistent across roughs

### 03–05 · Check the roughs (`roughs`)

**Agent** Compare the three independent passes with their mean. Inspect the face and supports.

- **MUST** Check current render approval when using 3D.
- **MUST** Keep the three passes isolated and preserve each original.
- **MUST** Average the three passes equally without blur.
- **MUST** If the mean obscures a required cue or relationship, preserve the original and test a local repair on a copy.
- **SHOULD** Flag provisional mannequin shapes and colours in the rough brief.

**GOAL 04 · Aligned figure roughs** (`rough`)

**Outcome** Each artist keeps the same gaze, contact landmarks and crop.

**Criteria**

- Each original matches the gaze, contact points and crop in the chosen layout.
- In the unblurred mean, gaze, joint structure and contacts remain clear even where contours double.

**Reopen if**

- The gaze shifts, a joint becomes ambiguous or a required contact is lost.

**Done when** The reviewed mean preserves the expression, weight and supports.

## 06–12 · Check the character in the finished frame

### 06–10 · Preserve the pose (`cleanup`)

**Agent** Compare the cleanup with the guide at matching scale. Recheck after any edits.

- **MUST** Follow the common cleanup and delivery routes. Locate the first version that lost a required cue.

**GOAL 05 · Contact comparison** (`contact`)

**Outcome** Matching views show whether the figure still touches the intended surface.

**Criteria**

- Both sides of the contact align with the supporting forms in close-up and in the full pose.

**Reopen if**

- A hand misses its object or a joint shifts against its support.

**Done when** The chosen version retains the expression, grip, support and crop after any edits.

### 11–12 · Judge the whole (`finish`)

**Agent** Check presence, likeness and gesture at delivery size. Evaluate style separately.

- **MUST** Record actual human feedback separately from agent judgments and automated checks.

**GOAL 06 · Character review** (`figure-review`)

**Outcome** The full picture conveys the intended identity and action.

**Criteria**

- The first impression holds when gaze, anatomy, hair, clothing and any essential prop are checked in context.

**Reopen if**

- The face works in isolation but the whole gesture fails.

**Done when** The delivered figure meets the agreed direction and the review records any uncertainty.
