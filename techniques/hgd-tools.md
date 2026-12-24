# Research note · Tools for partial drawing goals

[Hierarchical Goal Decomposition (HGD)](production-planning.md#hierarchical-goal-decomposition) · [Workflow](../WORKFLOW.md) · [Drawing tools](../library/README.md)

**What could we prepare once, and what will we still have to do for each illustration?** A reusable hand pose can save setup time. Whether the palm rests on this character’s shoulder, and whether the gesture feels reassuring, still depends on the scene.

This is a shortlist for investigation. The examples document individual practices. The reuse proposals and cost estimates below are hypotheses. We have no comparative timings or evidence that any particular app improves an agent’s judgment.

## What artists do

| Practice | Published example | Possible use here |
| --- | --- | --- |
| Keep a few references visible | [Dela Neve](https://80.lv/articles/mixing-2d-and-3d-in-concept-art-007gai) groups references in PureRef and selects a few main images. [森倉円](https://www.clipstudio.net/oekaki/archives/166529) keeps character sheets and colour roughs beside the canvas. | Label each reference with the decision it informs and where its authority ends. |
| Borrow only the structure needed | [志島とひろ](https://www.pixivision.net/ja/a/3023) consults a real hand for the underlying structure. [ハラケン](https://ichi-up.net/2021/25) adjusts the projected head size in a low-angle drawing and refers to Blender for light. | Keep the guide separate. Check reach against it, then hide it to judge the gesture. |
| Establish how fabric behaves | [Luobu](https://www.marvelousdesigner.com/en-my/resources/user-spotlight/character-art/22797f109e574d798e695ba4b62dff98) uses garment patterns and simulation in Marvelous Designer before refining the illustration in 2D. | Locate the main tension and compression folds. Choose which survive at drawing scale. |
| Check the drawing in context | [つのじゅ](https://tips.clip-studio.com/ja-jp/articles/1208) uses two canvas views with independent zoom and mirroring. [GIKUTAS art directors](https://gikutas.jp/magazine/recruit/132) mark up problems during rough review. | Pair a crop with the full scene. Keep proposed corrections on a removable overlay. |

## Costs that recur

For a new original under the [standard route](../WORKFLOW.md#route-choices-and-exceptions), budget for these even with a full reference library. A small revision can reuse unaffected work.

| Work | What still costs time or compute |
| --- | --- |
| Decide what applies | Interpret this brief, select relevant evidence, check permission to use and share it, and identify the interaction most at risk. Searching and loading irrelevant references also costs agent time and context. |
| Establish the scene | Set framing, pose, scale and light. Obtain three independent roughs, render their equal-weight unblurred mean and inspect all four. A stored pose can anchor the brief. The current composition still needs its own guide. |
| Resolve and optionally redraw | Each cleanup pass requires an input checked by the lead, generation and review in context. Use [Code Reconstruction](code-reconstruction.md#generated-outputs) for regions that need editable marks. More passes can add seams, redraws and retries. |
| Judge and deliver | Check the selected image, interactions, final size and export. Record unknowns. A human preference claim needs actual feedback. Neither a cached pose nor a passing comparison supplies it. |

Separate **elapsed time**, **agent or human effort**, and **compute or service usage**. Three roughs can run concurrently while still consuming three agents’ work. Local generation still uses hardware time. Track setup, licence and maintenance costs separately from the cost of a drawing.

## What to prepare ahead of time

Use a reference sheet to browse possibilities. Use an editable scene to adapt a choice. Reuse an exact render as evidence only while the inputs that matter to the question still match.

| Partial goal and candidate tools | Prepare once or on first use | Per drawing or after a change |
| --- | --- | --- |
| Character, expression and style · PureRef or a local reference board | Curate permitted crops by purpose, source, scope of approval and sharing limits. | Pick a small set. A face chosen for its eyelids gives no verdict on the new expression. |
| Camera and room · Blender, [SketchUp](https://help.sketchup.com/en/sketchup/walking-through-model), [fSpy](https://fspy.io/) | Save room blocks, dimensions, camera rigs and a few familiar views. | Match the actual frame and ground plane. Recheck perspective when the crop or camera changes. A background with inconsistent vanishing points may need repair. |
| Head and pose · [Blender + VRM](../library/mannequin/README.md), [CLIP STUDIO PAINT head models](https://www.clipstudio.net/ja/news/202303/14_01/) | Map landmarks per asset revision. Pre-render a small turn sheet at a known lens, distance and tilt. | Select a nearby view for orientation. Reproject for a different camera, expression or pose before comparing coordinates. |
| Fingers and shared contact · real hand photos, [Handy](https://apps.apple.com/us/app/handy-art-reference-tool/id478643661), [hand scanner](https://www.clipstudio.net/ja/news/202303/14_01/) | Save grip families and editable hand poses. | Fit to the actual prop or second figure. Inspect occlusion, finger order and wrist continuity together. |
| Clothing · Marvelous Designer or [Blender cloth](https://docs.blender.org/manual/en/latest/physics/cloth/settings/cache.html) | Reuse patterns, fabric settings and example folds. | Simulate only if drape matters. Recompute after changes to the garment, motion or collisions. A camera change alone can reuse unchanged simulated geometry. |
| Light and depth · [Blender render passes](https://docs.blender.org/manual/en/latest/render/layers/passes.html) | Prepare lights and exporters for depth, normals, masks and shadows. | Render the passes needed for this scene. Moving a light changes shadows. With fixed geometry and camera, depth can stay. |
| Shape and finish · ImageGen or explicitly selected [Forge Neo](model-assisted-cleanup.md#cleanup-backends) | Reuse the brief format, guide preparation steps and backend checks. Keep local settings private. | Verify the actual guide and allowed context per pass. Judge each result before adopting it. Keep touching forms together when splitting would obscure the action. |
| Review · [SVG crop and difference helpers](../library/python-svg/drawing/README.md#compare-local-changes), mirrored views, [greyscale](https://www.clipstudio.net/oekaki/archives/151470), redlines | Build a comparison layout and toggleable overlay. | Regenerate affected views from the current version. Inspect the whole first. Differences locate edits, while the viewer still has to judge their effect. |

## Example · Reusing a backstage scene

In the [three-person plan](production-planning.md#worked-plan-for-a-group-scene), keep the room, rigs and camera editable. If only the doorway figure moves, reuse the lead pair’s construction. Recheck the silhouette, cast shadow, occlusion and competition for attention in the new assembly. If the camera moves, reuse the room and poses but regenerate the projections. A library of every possible combination would be expensive to create and difficult to search.

## What to try first

1. **Reference board.** Try a small contact sheet and a text index before building an app. Record what each image can settle and what it cannot. Measure selection time and how often a selected reference actually helps.
2. **Review views.** Extend the existing crop comparison with a whole view and optional mirror or value check. Record issues first noticed in each view and false alarms. Extra views cost attention even when rendering is cheap.
3. **On-demand 3D guides.** Start with the existing landmark exporter. Add a reusable scene or pass when the same setup recurs. Keep frequently reused views and regenerate rare ones as needed.

For a pilot, compare the first setup with a later drawing that can reuse it. Log preparation, retrieval, adaptation, rendering, cleanup attempts, redraw effort, review and rework separately. Estimate break-even uses by dividing one-time effort by the effort saved per reuse after lookup, adaptation and upkeep. Use the same units. If there is no net saving, justify the tool by a documented quality gain or defer it. Check the final illustrations independently, including cases where a faster local decision made the scene worse.
