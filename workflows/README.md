# Choose a workflow

Start with what the viewer or the next artist needs to do. Use one primary workflow for that decision. Add a secondary check when the brief has more than one purpose. All routes use the [common stages](../WORKFLOW.md#what-to-check-at-each-step), [approval rules](../WORKFLOW.md#who-decides) and [visual feedback loop](../DRAWING_AS_CODE.md#visual-feedback-loop).

| What would make the result fail? | Start here | First useful evidence |
| --- | --- | --- |
| The character loses their identity, expression or gesture | [Figure illustration](figure-illustration.md) | Pose, silhouette and contacts in the intended crop |
| A reader can name the objects but misses the idea | [Conceptual illustration](conceptual-illustration.md) | Different visual explanations and a reader's account of the action |
| Someone following the picture could do the wrong thing | [Information graphics](information-graphics.md) | A correct example, a changed state and a plausible error |
| The result leaves the research question unanswered | [Study](study.md) | A comparison that isolates the uncertain skill |
| Another picture such as a landscape depends on depth, atmosphere or a particular place | [Common workflow](../WORKFLOW.md) | A test of the defining relationship, such as separated planes in a small value study |

For a new design that another artist must build, define their decision first. A silhouette sheet may settle a character design and a cutaway may explain its construction. Use the relevant checks above. A title such as “concept art” alone does not determine the assignment.

## Read the diagrams

Start with the overview to find a **phase** by purpose. Read each **step** for the agent’s action, any user choice or approval and the condition for moving on. The goal map shows each independently testable **goal**, its intended outcome, criteria and reasons to reopen it. See the [glossary](../GLOSSARY.md) for a worked example.

| Workflow | Guide with overview | Detailed stages | Goal map | Source |
| --- | --- | --- | --- | --- |
| Common production | [Guide](diagrams/common.md) · [Mermaid](diagrams/common.mmd) | [Workflow](diagrams/common.svg) | [Goals](diagrams/common.goals.svg) | [YAML](common.yaml) |
| Figure illustration | [Guide](diagrams/figure-illustration.md) · [Mermaid](diagrams/figure-illustration.mmd) | [Workflow](diagrams/figure-illustration.svg) | [Goals](diagrams/figure-illustration.goals.svg) | [YAML](figure-illustration.yaml) |
| Conceptual illustration | [Guide](diagrams/conceptual-illustration.md) · [Mermaid](diagrams/conceptual-illustration.mmd) | [Workflow](diagrams/conceptual-illustration.svg) | [Goals](diagrams/conceptual-illustration.goals.svg) | [YAML](conceptual-illustration.yaml) |
| Information graphics | [Guide](diagrams/information-graphics.md) · [Mermaid](diagrams/information-graphics.mmd) | [Workflow](diagrams/information-graphics.svg) | [Goals](diagrams/information-graphics.goals.svg) | [YAML](information-graphics.yaml) |
| Focused study | [Guide](diagrams/study.md) · [Mermaid](diagrams/study.mmd) | [Workflow](diagrams/study.svg) | [Goals](diagrams/study.goals.svg) | [YAML](study.yaml) |

**Stage numbers** refer to the common production sequence. **Goal numbers** are local to each workflow. Use the goal ID in the guide to match the same goal across workflows or in [local progress](../library/workflow/README.md#local-progress). Skip unused routes without counting their goals as completed.

On the detailed diagram, follow the dashed **SKIP** path when the condition is false. Mint marks a user choice, amber requires explicit approval and blue bands mark agent checks. An **END** lane stops without contributing to the next step. For example, the concept comparison can end at 00. Its limited approval never authorizes production.

Edit the YAML and [rebuild the views](../library/workflow/README.md#build-and-check). Keep the purpose guides in this directory for examples and rationale.

## Combine checks

A cover about teamwork might use two figures. If the reader must grasp how the partners share the work, lead with the concept. Check their reach and gaze with the figure guide. If readers must reproduce an operation, check the actual rule with the information graphics guide too. Record conflicts in the brief and settle which requirement takes priority.

Choose [style](../styles/README.md), [construction and cleanup](../DRAWING_AS_CODE.md#production-framework) and [delivery format](../techniques/media.md) separately. A woodcut and an anime illustration can communicate the same idea. Changing the rendering style alone gives little evidence about the strength of the explanation.

## Pick the entry and exit

- For a settled commission, confirm the brief at 00 and proceed to 01. A new board is unnecessary when key choices are settled and none was requested.
- For an open visual explanation, compare [concepts at 00](../techniques/concept-board.md). Stop there if the deliverable is a choice of ideas.
- For an existing work, [resume at the first affected step](../WORKFLOW.md#where-to-resume). Keep its style and accepted decisions.
- For an experiment, define its stopping point and any controlled exception in advance. A study can test another workflow.

Use the [common brief and plan](../templates/common/README.md), adding only the prompts relevant to this decision.
