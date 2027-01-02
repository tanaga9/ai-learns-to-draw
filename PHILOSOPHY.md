# Why AI Learns to Draw

**Can an AI agent learn what a small community values in an illustration, draw for that audience, and tell when a revision brings the picture closer to what they want?**

People who have spent years looking at a particular style can see a difference that others barely notice. They may agree that one picture captures the style better even when they prefer different pictures. A detail that seems safe to drop can be the reason someone wanted the illustration in the first place.

We want to make those pictures with the tools available today. Sometimes a viewer only discovers what they wanted when they see it. We want the agent to explore possibilities beyond what anyone thought to ask for.

The question also applies when a picture needs to explain something. Can the agent predict what a reader will infer before anyone supplies the explanation? Can it spot a convincing picture that suggests the wrong action? The [workflow](workflows/README.md) changes with the task. In every case we compare the agent’s judgment with what people actually see.

## What it means for an AI to draw

An early feedback loop let an agent write a prompt, inspect the generated image and try again without human intervention. The agent could understand the request and still fail to get the image model to draw it. It could also satisfy its own interpretation of the request and declare success while the picture still needed work.

**Automating another attempt is easier than deciding whether it helped.**

We give a general-purpose agent responsibility for the choices between the brief and the finished picture. It can study references, plan a composition, [delegate a difficult drawing decision](techniques/specialist-model-delegation.md), build a tool or change its approach. It can consider how people responded to earlier work when deciding what to try next.

[Drawing as Code](DRAWING_AS_CODE.md) lets the agent revise individual marks and preserve decisions that already work. In our trials, the agent drew more convincingly from a reference than from scratch. Code gives it precise control over where a line goes. Choosing where that line belongs remains a drawing problem.

## What counts as improvement?

[Drawing, judging and correcting](CAPABILITIES.md#production-evaluation-and-correction) are separate abilities. An agent can miss a serious flaw, repair it once someone points it out, or spot it immediately and lose a good gesture in the attempt to fix it. We distinguish three questions.

| Question | What to check |
| --- | --- |
| Did the edit work? | Compare the result with the requested change. Check what else moved or disappeared. |
| Does the picture hold up? | [Judge the whole illustration](WORKFLOW.md#visual-quality-first) at its intended size. A broken pose still needs fixing, whatever the style. |
| Is it closer to the intended style? | Among pictures that hold up, can the agent recognise the distinctions that matter to people familiar with the style? |

A viewer can reject a picture without being able to explain why. Respect that judgment. A preference for one version tells us which picture worked for that viewer. It may tell us very little about which detail made the difference.

## When we only know part of the goal

Can we get closer to the picture an audience wants by settling smaller questions along the way, even when nobody can describe the finished picture precisely?

A 3D pose can show where a hand meets a shoulder. A viewer might pick a drawing for the expression alone. Each gives us a target we can draw towards. We still need to see the two people together to judge whether the gesture feels reassuring or intrusive. Even a convincing gesture can get lost in a crowded scene.

We call this way of planning [Hierarchical Goal Decomposition (HGD)](techniques/production-planning.md#hierarchical-goal-decomposition). We can test a part, its relationships and the whole picture at different times. For each [goal](GLOSSARY.md#reading-a-workflow), agree on an intended outcome and how to recognise it. Whether those smaller decisions help us anticipate the audience’s response remains an open question. A tally of successful checks cannot answer it.

**When the agent cannot tell which result the user wants, its goal can be to [give the user a way to decide](techniques/production-planning.md#help-the-user-decide).** A user who cannot specify the right amount of light in advance may recognise it as soon as they see it. The agent can check that adjusting the light on a face leaves the rest of the scene intact. The user can then judge the effect in context.

What the user keeps and what they consider correct are separate questions. They may welcome a variation, live with a known mistake or simply decide that further polish is unnecessary. [Preserve that distinction](WORKFLOW.md#record-the-users-judgment) before drawing lessons for another picture.

## How we test a goal

The central research problem is to define criteria an agent can use to decide **what to keep, what to revise and when to stop**. A useful criterion should help the agent choose on a new picture, before anyone tells it the answer.

One way to test a criterion is to have the agent judge a revision first. Then ask viewers familiar with the style to compare the same versions without seeing the agent’s verdict. Ask which comes closer to the intended style and, separately, which they prefer. Leave room for a tie, uncertainty or rejection of both.

If the agent keeps recommending changes that viewers want undone, revisit the criterion. If viewers disagree, preserve the disagreement. Turning one critique into a permanent rule can narrow the very range of expression we want to explore.

## What we share

We can improve the [way we draw](WORKFLOW.md) long before any single model can handle every niche style. Share [studies](studies/), [tools](library/README.md) and comparisons that show what changed, what survived the edit and where the agent’s judgment failed. Keep personal references, settings and feedback private unless their owners choose to share them.

A method developed for one small community can give another a starting point, even when the two want very different pictures.
