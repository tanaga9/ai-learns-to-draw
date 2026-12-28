<!-- Generated from workflow YAML. Edit the definition and rebuild. -->

# Can the reader follow the rule?

Follow the steps in each phase. Stage numbers follow the shared production sequence. Goals are numbered within this workflow and have their own outcomes and criteria. Skip unused routes without marking their goals complete.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 500
    rankSpacing: 32
---
flowchart TB
  p_encoding["00 · Ground the representation in the source<br/>GOAL 01 · Source check<br/>GOAL 02 · Representation brief — approval required"]:::approval
  p_representation["01–05 · Test the representation before finishing<br/>GOAL 03 · Representation check"]:::standard
  p_interaction["01–05 · Test the limits of the rule<br/>Run when testing an interactive rule<br/>GOAL 04 · Allowed and forbidden cases<br/>In parallel · Allowed change / Forbidden action"]:::optional
  p_verification["06–12 · Check the encoding and export<br/>GOAL 05 · Verified connections<br/>GOAL 06 · Export proof"]:::standard
  p_encoding --> p_representation
  p_representation --> p_interaction
  p_representation -. skip .-> p_verification
  p_interaction --> p_verification
  classDef standard fill:#edf4fd,stroke:#174f8b,color:#192e46
  classDef approval fill:#fff0c7,stroke:#ad731b,color:#563608
  classDef optional fill:#e1f5ef,stroke:#086354,color:#064e43,stroke-dasharray:5 4
```

Use Project State to verify applicable gates. Stop on a failed gate. A check or a preference cannot grant approval.

## 00 · Ground the representation in the source

### 00 · Verify the claim (`claim`)

**Agent** Identify the source, the reader’s task and a plausible wrong conclusion.

**GOAL 01 · Source check** (`claim`)

**Outcome** Each required visual relationship has a factual basis.

**Criteria**

- Each claim matches the specification, observation or data, including relevant units and baselines.

**Reopen if**

- The source changes or a simplification alters the claim.

**Done when** The source, reader task, invariants and misleading alternative are stated.

### 00 · Choose the representation (`design`)

**Project State gate** `direction`

**Agent** Test open explanations. Fix the essential labels, units and relationships.

- **MUST** For an open explanation, follow the limited concept comparison before production.
- **MUST** Register the complete brief and verify the direction gate before production.
- **MUST NOT** Treat a reference choice or an exploration decision as production approval.

**GOAL 02 · Representation brief** (`direction`)

**Outcome** Readers can tell what varies and what stays fixed.

**Criteria**

- A worked example links the marks to the source with only the permitted simplifications.

**Reopen if**

- The analogy permits an impossible action or distorts a comparison.

**User approval required** Approve the full direction.

**Done when** The user has approved the combined production brief and the current decision is recorded.

## 01–05 · Test the representation before finishing

### 01–05 · Read the graphic against the source (`readback`)

**Requires approval at** `design`

**Agent** At the intended width and a narrow width, trace each connection and check every quantity shown.

- **MUST** For a static comparison, derive the conclusion from the marks and compare it with the source.
- **MUST** Check the labels, units, scale and baseline wherever they affect the reading.

**Agent check** Does the graphic support the intended conclusion and rule out the misleading alternative?

**GOAL 03 · Representation check** (`representation-test`)

**Outcome** The marks support the same conclusion as the source at both widths.

**Criteria**

- Each connection shown can be traced in both directions between the correct endpoints.
- Each quantity shown matches the source, including scale and units where applicable.
- Resizing preserves the order, labels and distinctions needed for the task.

**Reopen if**

- A misleading reading fits the marks or a key difference disappears.

**Done when** The source and the reading agree at both widths before surface rendering.

## 01–05 · Test the limits of the rule

### 01–05 · Test the rule (`test`)

**Run when** testing an interactive rule

**Requires approval at** `design`

**Agent** Try both cases on separate copies.

- **MUST** Use the same initial state and compare each result with its prediction.

**In parallel**

- **Allowed change** Does only the intended part move?
- **Forbidden action** Can the reader see what prevents it?

**GOAL 04 · Allowed and forbidden cases** (`rule-test`)

**Outcome** The permitted change and the constraint are visible in separate examples.

**Criteria**

- Only the intended part changes in the allowed case.
- The forbidden case shows what prevents the action.

**Reopen if**

- An unchanged part moves or a forbidden action looks possible.

**Done when** Both cases have been checked against the specification.

## 06–12 · Check the encoding and export

### 06–10 · Trace every connection (`verify`)

**Agent** Check endpoints, counts, scale and labels after assembly.

- **MUST** Keep precise geometry, labels and connectors under explicit control.
- **MAY** Use direct drawing for an explicitly requested code diagram.

**Agent check** Does the assembled graphic still rule out the misleading conclusion or impossible action?

**GOAL 05 · Verified connections** (`encoding`)

**Outcome** Labels and marks point to the intended values, parts and destinations.

**Criteria**

- Connections trace both ways to the correct endpoints. Counts match the source and lengths match the scale.

**Reopen if**

- An endpoint moves or the encoding supports a false conclusion.

**Done when** Each connection and quantity matches the source after rendering.

### 11–12 · Read the export (`export`)

**Agent** Inspect at normal and narrow widths. Record reader feedback separately from factual checks.

- **MUST** Record factual checks, the reader’s explanation and user acceptance separately.
- **MUST NOT** Infer comprehension when no independent reader has seen the result.

**GOAL 06 · Export proof** (`export`)

**Outcome** The rule or comparison survives resizing and export.

**Criteria**

- At both widths, the reopened export preserves labels, gaps and order without hiding required marks.

**Reopen if**

- A narrow view hides a label or changes the apparent relationship.

**Done when** The exported file has been checked at both widths and the limits of reader testing are recorded.

## Where to resume

- **01–05 · Read the graphic against the source** If the agent check fails, resume at **00 · Choose the representation** (`design`).
- **06–10 · Trace every connection** If the agent check fails, resume at **00 · Choose the representation** (`design`).
