<!-- Generated from workflow YAML. Edit the definition and rebuild. -->

# Can a reader see the idea?

Follow the steps in each phase. Stage numbers follow the shared production sequence. Goals are numbered within this workflow and have their own outcomes and criteria. Skip unused routes without marking their goals complete.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 500
    rankSpacing: 32
---
flowchart TB
  p_message["00 · Define the intended reading<br/>GOAL 01 · Reading target"]:::standard
  p_explore["00 · Compare explanations before production<br/>Run when the explanation is open<br/>GOAL 02 · Thumbnail study brief — approval required<br/>GOAL 03 · Concept Board<br/>In parallel · Literal / Metaphor<br/>GOAL 04 · Reading comparison"]:::optional
  p_explore --> stop_study(["Comparison only · END"])
  p_direction["00 · Agree on one explanation<br/>GOAL 05 · Production brief — approval required"]:::approval
  p_action["01–07 · Protect the cause and effect<br/>GOAL 06 · Action comparison"]:::standard
  p_context["08–12 · Check the published reading<br/>GOAL 07 · Publication proof"]:::standard
  p_message --> p_explore
  p_message -. skip .-> p_direction
  p_explore -->|"Production"| p_direction
  p_direction --> p_action
  p_action --> p_context
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Define the intended reading

### 00 · State the message (`reading`)

**Agent** Write one sentence the reader should infer. Name a likely misreading.

- **MUST** Read the source and identify what the picture must communicate alone.

**GOAL 01 · Reading target** (`message`)

**Outcome** One sentence names what the reader should infer from the action.

**Criteria**

- The target distinguishes the intended relationship from a plausible misreading.

**Reopen if**

- A list of objects could satisfy the target without showing the idea.

**Done when** The visible action, its consequence and the role of the copy are explicit.

## 00 · Compare explanations before production

### 00 · Limit the exploration (`scope`)

**Run when** the explanation is open (group `exploration`)

**Project State gate** `concepts`

**Agent** Gather references. Fix the audience, size and available copy.

- **MUST** Record the limited scope and pass the concepts gate before drawing thumbnails.
- **MUST NOT** Carry exploration approval into production.

**GOAL 02 · Thumbnail study brief** (`exploration-brief`)

**Outcome** The user can see which question the comparison will answer.

**Criteria**

- The audience, size, copy allowance and stopping point are fixed.

**Reopen if**

- The comparison expands beyond the agreed scope.

**User approval required** Agree on the thumbnail study.

**Done when** The limited study is agreed, recorded and cleared for thumbnail work.

### 00 · Compare explanations (`sketches`)

**Run when** the explanation is open (group `exploration`)

**Requires approval at** `scope`

**Agent** Keep the thumbnails equally rough.

- **MUST** Use an editable Concept Board. Keep audience, message and copy allowance fixed.
- **MUST NOT** Blend competing explanations into a rough guide.

**In parallel**

- **Literal** Show the action directly.
- **Metaphor** Show the same effect in a new setting.

**GOAL 03 · Concept Board** (`concept-board`)

**Outcome** The same message can be tested through different visible events.

**Criteria**

- The actions differ visibly without captions at the same size and finish.

**Reopen if**

- The options vary only in surface treatment.

**Done when** The Concept Board presents distinct actions under the same viewing conditions.

### 00 · Test the reading (`test`)

**Run when** the explanation is open (group `exploration`)

**Agent** Ask what happens before showing any explanation. Then add the copy.

- **MUST** Separate predicted readings from actual reader responses.

**Choose one**

- **Comparison only** Record the readings and open questions. Stop here.
- **Production** Select one explanation to develop.

**GOAL 04 · Reading comparison** (`first-readings`)

**Outcome** The effect of adding the copy is visible in separate reading records.

**Criteria**

- The record separates first readings, responses to the copy and preferences. Missing feedback is marked untested.

**Reopen if**

- All candidates need the same extra explanation.

**User choice** Stop at the comparison or choose one explanation to develop.

**Done when** The comparison is recorded and the next step or stopping point is clear.

## 00 · Agree on one explanation

### 00 · Confirm the idea (`direction`)

**Project State gate** `direction`

**Agent** Include any chosen sketch in the brief.

- **MUST** Bind any selected sketch to the full brief.
- **MUST** Register the complete brief and verify the direction gate before production.
- **MUST NOT** Treat a reference choice or an exploration decision as production approval.

**GOAL 05 · Production brief** (`direction`)

**Outcome** The chosen action and its consequence are fixed for production.

**Criteria**

- The brief identifies the defining relationship and any adopted sketch.

**Reopen if**

- The explanation or selected sketch changes.

**User approval required** Approve the full direction.

**Done when** The user has approved the combined production brief and the current decision is recorded.

## 01–07 · Protect the cause and effect

### 01–07 · Preserve the action (`produce`)

**Requires approval at** `direction`

**Agent** Use the shared stages. Blend only roughs of the same composition.

- **MUST** Use the common approval and production checks for the selected composition.
- **SHOULD** Try different crops of the same event before fixing the rough brief.

**GOAL 06 · Action comparison** (`action`)

**Outcome** The guide and cleanup show the same cause and outcome.

**Criteria**

- Matching frames show the same instant of change and the same smallest essential cue.

**Reopen if**

- An added detail suggests a different cause.

**Done when** A reviewed candidate preserves the selected event and its consequence.

## 08–12 · Check the published reading

### 08–12 · Check in context (`check`)

**Agent** Recheck at publication size. Separate actual readings from predictions and preference.

- **MUST** Record the reader’s explanation, visual preference and approval separately.
- **MUST NOT** Report predicted comprehension as a reader response.

**GOAL 07 · Publication proof** (`reading-review`)

**Outcome** The intended relationship remains visible beside the actual headline and copy.

**Criteria**

- The whole reads at publication width. The smallest essential cue remains visible with and without the copy.

**Reopen if**

- The surrounding text reverses the reading or a key detail vanishes.

**Done when** The image has been reviewed alone and in context. The record identifies any untested interpretation.
