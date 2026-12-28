<!-- Generated from workflow YAML. Edit the definition and rebuild. -->

# What does the study establish?

Read down the phases. Stage numbers refer to production steps. Goal numbers identify outputs that can be checked separately. Skip unused routes without marking their goals complete.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 500
    rankSpacing: 32
---
flowchart TB
  p_question["00–02 · Define a fair test<br/>GOAL 01 · Test question<br/>GOAL 02 · Comparison plan"]:::standard
  p_trial["03–10 · Change one factor<br/>GOAL 03 · Matched examples<br/>In parallel · Baseline / Variant"]:::standard
  p_evidence["11–12 · Decide what the evidence supports<br/>GOAL 04 · Observation record<br/>GOAL 05 · Study record"]:::standard
  p_question --> p_trial
  p_trial --> p_evidence
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00–02 · Define a fair test

### 00 · Ask one question (`question`)

**Agent** Define what would change the conclusion and when to stop.

- **MUST** Agree on the scope and reference limits before making examples.

**GOAL 01 · Test question** (`question`)

The comparison can distinguish between two possible conclusions.

- **Verify** Name a result that would change the conclusion.
- **Reopen if** No observable difference could answer the question.

**User decision** Set the scope, assistance limits and stopping point.

**Done when** The question, evaluation method, reviewer and stopping point are stated.

### 01–02 · Fix the controls (`controls`)

**Agent** Set the permitted assistance, shared inputs, viewing size and evaluation criteria.

- **MUST NOT** Delegate the skill that the study is testing.

**GOAL 02 · Comparison plan** (`study-controls`)

Both versions use the same inputs except for the factor under test.

- **Verify** Check the shared geometry or subject, frame, scale, viewing order and assistance limits.
- **Reopen if** A second factor changes or assistance performs the skill being studied.

**Done when** The factor to vary and the conditions to hold fixed are recorded.

## 03–10 · Change one factor

### 03–10 · Make the comparison (`experiment`)

**Agent** Vary one factor. Apply the relevant production approvals before drawing.

- **MUST** Use only the production stages needed for the study and document exceptions.
- **MUST** Follow the full production route for a finished original illustration.
- **MAY** End drawing once the comparison is available.

**In parallel**

- **Baseline** Keep the initial treatment.
- **Variant** Change the tested feature.

**GOAL 03 · Matched examples** (`trial-pair`)

The compared versions isolate the chosen change.

- **Verify** Compare the inputs and settings alongside the two results.
- **Reopen if** Unrelated changes prevent a fair comparison.

**Done when** The baseline and variant are saved with any deviations from the controls.

## 11–12 · Decide what the evidence supports

### 11 · Review independently (`review`)

**Agent** Judge each result on its own. Compare matching views and record disagreement.

- **MUST** Record the agent’s prediction before collecting feedback.
- **MUST NOT** Treat a measured change as proof of preference.

**GOAL 04 · Observation record** (`observations`)

The record separates visible differences, predictions and human responses.

- **Verify** Read each judgment on its own and check what was known before feedback.
- **Reopen if** The viewing order or a prompt could explain the difference.

**Done when** Individual judgments and matched comparisons are recorded with any disagreements.

### 12 · Record the evidence (`conclusion`)

**Agent** Save the files and notes. Separate observations from hypotheses and state the limits.

- **MUST** Keep private examples and verdicts with their project.
- **SHOULD** Update capability claims only to the level the evidence supports.

**GOAL 05 · Study record** (`study-result`)

A reader can trace each conclusion to the examples and see its limits.

- **Verify** Identify the supporting observation and any factors that also changed.
- **Reopen if** The conclusion extends beyond the tested conditions.

**Done when** The files, preview, findings and unresolved questions are saved.
