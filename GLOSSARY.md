# Drawing workflow glossary

Use the [workflow](workflows/README.md) to agree on **what to do next** and the [goal map](styles/refined-anime/workflow.goals.svg) to agree on **what should be true afterwards**. Keep observations and decisions about a particular picture in its [project record](library/project_state/README.md).

## Reading a workflow

| Term | Question it answers | Example from [Refined Anime](styles/refined-anime/workflow.md) |
| --- | --- | --- |
| **Phase** | Why do these steps belong together? | Preserve the expression through cleanup. |
| **Stage** | Where are we in the [shared production sequence](WORKFLOW.md#what-to-check-at-each-step)? | 07, review after cleanup. |
| **Step** | What work comes next in this workflow? | Inspect each result (`compare`). |
| **Goal** | What can we judge independently at this step? | Goal 05, cleanup comparison (`comparison`). |
| **Outcome** | What should the goal make possible? | Users can compare full images and matching close-ups. |
| **Criteria** | What observable conditions would demonstrate that outcome? | Switching images keeps the same detail in view. The selected ID matches the visible image. |
| **Output** | What does the agent provide to support the goal? | A comparison viewer with labelled candidates. |

A phase groups ordered steps. Each step cites a shared stage or range, and several steps can share a stage. A step may have a goal. Goal numbers are local to the workflow. Use the **goal ID** to connect a goal to its [progress records](library/workflow/README.md#local-progress). A skipped step provides no evidence of completion. Reserve **milestone** for a major point in the [development plan](docs/agent-drawing-tools.md).

[Hierarchical Goal Decomposition (HGD)](techniques/production-planning.md#hierarchical-goal-decomposition) lets the user and agent agree on a small, testable outcome while the overall effect is still taking shape. For a particular drawing, choose the scope of each judgment. A **local** goal concerns a part, a **relational** goal concerns how parts work together and a **global** goal concerns the whole picture. Review the whole independently.

## Actions, choices and approval

| [YAML field](library/workflow/README.md#write-a-definition) | Meaning |
| --- | --- |
| `when` on a step | Run the step only when this condition holds. |
| `goal.when` | Offer the goal and its associated choice only under this condition. The step can still run without the offer. For a cleanup comparison, `min_cleanup_candidates` sets the minimum number of candidates. |
| `agent.action` | Work the agent performs. |
| `agent.must` | Required instructions, including any [shared safeguard](library/workflow/README.md#shared-safeguards) identified by its rule ID. |
| `agent.check` | Question the agent tests during the step. It can concern the artwork even when the goal concerns a tool. |
| `user.choice` | Preference or selection the user can express. A choice covers only its stated scope. |
| `user.approval` | Explicit agreement required from the user for the stated scope and version. |
| `requires_approval` | ID of an earlier step whose approval this step depends on. |
| `gate` | Named [Project State check](library/project_state/README.md#check-user-approval) of the current approval record. Stop if it fails. Only the user can grant approval. |
| `done_when` | Condition for completing this step, including the path without any optional offer. |
| `goal.reopen_if` | Reasons to reassess a goal after review. |
| `resume_at` | Earlier step ID to return to if the agent check fails. Repeat affected checks. |

At **07**, the agent checks whether the warmth in the guide survived cleanup, even for a single candidate. With several candidates to compare, the user can choose one or ask for another comparison. Mismatched crops reopen the comparison goal. Lost warmth sends the agent back to cleanup at **06**. The step is complete when a passing candidate is preserved and any requested comparison is resolved.

A step with `type: choice` takes one route. The step’s instructions specify who chooses it. The `user.choice` field identifies a selection that belongs to the user.

## Recording a review

A workflow defines reusable expectations. [Project State](library/project_state/README.md#maintain-a-manifest) records a particular work and its revisions.

| Workflow concept | Project State field | What to record |
| --- | --- | --- |
| Intended outcome | `effect` | The intended effect for this particular picture. |
| Criteria and check | `check` | A concrete question that tests the relevant criteria in context. |
| Reasons to reopen | `reopen_if` | A condition that would make the current judgment worth revisiting. |
| Evidence and observation | `evidence`, `observation` | Which artifacts were inspected and what the reviewer actually found. |
| Review decision | `reviewer`, `decision` | Who judged the result and their verdict. Keep human, agent and automated reviews separate. |

Meeting criteria can support a review. Record human acceptance only for what the person explicitly accepted. A preference for one crop leaves approval of the full direction open.

## Drawing methods

- [Drawing as Code (DaC)](DRAWING_AS_CODE.md) makes visual decisions explicit through drawing operations and review of the rendered result.
- [Ensemble Rough Sketching (ERS)](techniques/ensemble-rough-sketching.md) compares independent roughs of one composition and their equal-weight mean.
- [Model-Assisted Cleanup (MAC)](techniques/model-assisted-cleanup.md) uses a model to resolve a guide. Its Stage 1 cleanup and optional Stage 2 finish are passes within production stages 06–07.
- [Code Reconstruction (CR)](techniques/code-reconstruction.md) rebuilds selected marks or the whole image as editable drawing operations.
- [Specialist Model Delegation (SMD)](techniques/specialist-model-delegation.md) assigns a bounded drawing decision to a specialist. The lead reviews and integrates the result.
