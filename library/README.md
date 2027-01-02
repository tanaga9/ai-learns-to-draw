# Drawing tools

[Python SVG examples](python-svg/README.md) · [Canvas brushes](#canvas-brushes) · [Blender drawing guides](mannequin/README.md)

For proposed tools and their acceptance tests, see the [agent tooling development plan](../docs/agent-drawing-tools.md).

## Agent environment

Use [uv](https://docs.astral.sh/uv/) from the repository root. Python 3.12 is the reference interpreter. Install the system commands separately. On macOS, use Homebrew for any missing tools.

```sh
brew install uv exiftool librsvg
uv sync --locked --python 3.12
uv run --locked python -B library/check_environment.py
```

The [read-only check](check_environment.py) validates ExifTool JSON with Pydantic and compares the dimensions of public PNG and WebP fixtures with Pillow and OpenCV. It also checks the numerical imports and the presence of `rsvg-convert`. It does not test for private metadata or contact a generation service.

Use `uv run --locked python` in place of `python3` for project scripts. No shell activation is needed. The [project configuration](../pyproject.toml) selects Pydantic v2 plus the `linework`, `imaging` and `vision` groups by default. Use only the headless OpenCV distribution in this environment. Blender runs its own Python. Keep experimental ML stacks separate.

The individual requirements files below the library directories still support isolated installs and the existing CI jobs. When changing shared requirements, update the corresponding group and run `uv lock`. Commit [uv.lock](../uv.lock) with the configuration. Keep `.venv/` local. The lock covers the current tools under the [compatibility policy](#compatibility).

Run the offline suites from the repository root. Rough Mixer also uses Node.js to reproduce the browser export.

```sh
uv run --locked python -B -m unittest discover -s library/python-svg
uv run --locked python -B -m unittest library.image_metadata.test_metadata
uv run --locked python -B -m unittest discover -s library/forge_neo/tests
uv run --locked python -B -m unittest discover -s library/project_state/tests
uv run --locked python -B -m unittest library.workflow.test_route library.workflow.test_progress
uv run --locked python -B -m unittest discover -s library/visual_review/tests
node --test library/visual_review/tests/*.test.cjs
uv run --locked python -B -m unittest discover -s library/reference_board/tests
uv run --locked python -B -m unittest discover -s library/rough_mixer
(cd library/python-svg && uv run --locked python -B -m unittest discover -s linework/tests)
(cd library/python-svg && uv run --locked python -B -m unittest discover -s render_tests)
```

## Workflow diagrams

At 00 [compare route constraints](workflow/README.md#route-advice) to propose text-only generation, 2D or 3D layout or a local redraw.

[Build and check the workflow diagrams](workflow/README.md) with Node.js. Each YAML v2 definition in the [workflow catalogue](../workflows/README.md#read-the-diagrams) and [Refined Anime](../styles/refined-anime/workflow.md) generates a Mermaid overview, a step guide, a detailed workflow and a goal map.

## Project State

For a requested process history, [enable the local production log](project_state/production-log.md) to collect versioned assets and separate human, agent and automated decisions.

Use [Project State](project_state/README.md) to resume a drawing, check the evidence for a goal, preview the impact of a change or record a decision. The [example](project_state/README.md#run-a-small-example) runs locally without generation or a private profile.

## Visual Review Toolkit

At 00a and 07–11 [review pictures on separate axes and test partial redraws](visual_review/quality.md). Keep user preference separate and preserve the original.

For 03, [transfer the approved camera and check each rough](visual_review/structure.md). Compare projected landmarks, supports and light before and after colour.

Use [Visual Review Toolkit](visual_review/README.md) to render registered revisions at matched scales and locate pixel changes outside an intended edit.

Use [offline feedback](visual_review/README.md#offline-feedback) for single ratings or paired choices. For a study, [freeze predictions and score a review](visual_review/benchmark/README.md) separately from production decisions.

Keep one [offline cleanup gallery](visual_review/README.md#project-gallery) per project for cross-batch A/B inspection, parent links, prompt comparisons and a shortlist that the user can return in chat.

## Reference Board

Use [Reference Board](reference_board/README.md) to find registered references by permitted use and tags and prepare a crop beside its source. Its [badge helpers](reference_board/README.md#selection-badges) prepare movable markers and locate possible targets on a board.

## Layered SVG and review

Use [Drawing and the lantern example](python-svg/drawing/README.md) for layers, gradients, shared clip geometry, colour adjustments and motif placement. [Combine registered raster layers with vector shapes](python-svg/drawing/README.md#combine-cleanup-images) in one SVG. [Compare matched crops](python-svg/drawing/README.md#compare-local-changes) and check changes outside the intended edit.

Use [Finish Studio](python-svg/drawing/STUDIO.md) for offline A/B review, color, texture, masks and pins on an SVG or PNG. The [panel API](python-svg/drawing/README.md#interactive-finish-controls) adds artwork-specific part switches and sliders.

Try [particle layers](python-svg/drawing/STUDIO.md#particle-layers) on the river lantern. Adjust separate clusters of marks, reuse a mask and [widen a slider](python-svg/drawing/STUDIO.md#slider-ranges) without changing the current value.

For three registered roughs, [Rough Mixer](rough_mixer/README.md) computes the equal mean in the browser and lets the user test other weights and two movable lights before cleanup.

## SVG linework

Start with [D, selective line weight](../techniques/linework.md). The [linework package](python-svg/linework/README.md) fits Adaptive French Curves, converts them to editable cubic chains and draws uniform or Faux G-Pen strokes.

## Blender drawing guides

Use the [Blender Scene Builder](mannequin/scene-builder.md) for shared pose, camera and lighting presets and contact checks.

Use the [optional Blender example](mannequin/README.md) to project chosen joints and surface points to SVG and JSON. The demo supplies its own geometry. See [3D as a mannequin](../techniques/3d-reference.md) for what to keep when redrawing the pose.

## Compositing

For local corrections, [measure regions and cross-sections](visual_review/README.md#measure-regions-and-cross-sections) and [protect existing detail](compositing/README.md#protect-existing-detail) across registered trials.

Use the [ring example](compositing/README.md#try-the-example) to move a single element across two depth planes. Read [generation metadata](image_metadata/README.md) from the original, check the [foreground cutout](cutout/README.md) and [verify both sides of a masked edit](compositing/README.md#restore-and-verify). For [RAC](../workflows/refined-anime-compositing.md), compare [matched inpaint pairs](forge_neo/README.md#matched-inpaint-pairs) and record [composite findings](visual_review/quality.md#review-a-composite).

## Forge Neo cleanup

For existing originals, [compare a folder of recorded settings](image_metadata/README.md#compare-a-folder) offline. Check which inputs varied and which seeds can be paired before interpreting the pictures.

Use the [Forge Neo client](forge_neo/README.md) for [Early txt2img](forge_neo/README.md#early-txt2img), reviewed img2img cleanup, explicitly requested text-only comparisons and offline comparisons of prepared cases. It uses Python and Pillow. Configuration and generated files live in the private workspace.

## Canvas brushes

Load [brushes.js](brushes.js) as a classic script in a browser. See [Reeds](../studies/001-reeds/index.html) for a complete local example.

```js
const ctx = document.querySelector('canvas').getContext('2d');
const { pen, air, tuft } = createBrushes(ctx, { seed: 42 });
const arc = [20, 105, 55, 40, 140, 20, 200, 55];
air(105, 60, 100, 44, '#f5b164', 0.4);
pen(arc, '#35242c', 12, 1);
tuft(arc, 30, 12, '#86412d', 2, 0.7);
```

- **pen** takes a cubic curve (start, two controls, end), color, width and opacity. Its tapered profile is synthetic. The brush samples 48 intervals by default. For large curves, try `createBrushes(ctx, { segments: 96 })`. The minimum is two intervals.
- **air** takes a centre, two radii, a six-digit hex color, opacity and an optional angle in radians.
- **tuft** takes a cubic, spread, count, color, width and opacity. Each strand uses a seeded offset.
- **pen** and **air** accept an optional composite mode followed by a clip mask. **tuft** takes the mask directly after opacity. Use a path string or Path2D.

Supply eight finite coordinates per cubic, positive widths and radii, and a non-negative spread and integer strand count. Opacity is clamped to [0, 1]. For independently adjustable groups, create a brush instance with a separate seed for each group. Recreate the instances at the start of each redraw.

To defer drawing, pass `enqueue: fn => queue.push(fn)` in the options. Replay the closures in order on a cleared canvas with the same transform. Capture a representative frame for the study. Closures live only in the current page.

## Compatibility

The shared library prioritizes better drawing tools and simpler code. Backward compatibility is optional. Change or remove functions, parameters, defaults and rendering algorithms whenever that improves the design. Avoid keeping obsolete APIs, duplicate versions or compatibility flags solely for old callers.

Preserve finished SVGs, representative PNG or WebP frames and study notes. A production script can document a process without remaining runnable. This applies to Canvas experiments too. A seed can help isolate a variable during one experiment without promising identical results across versions.

- **Current tools.** Update runnable examples, documentation and tests with the API. Check the drawing operations they demonstrate. A saved illustration may differ from current output.
- **Published interactions.** Check affected [gallery features](../site/README.md) and adapt their live code if needed. The controls should still work even as individual marks change.
- **Historical work.** Leave past scripts and saved drawings alone. There is no obligation to vendor dependencies, migrate old callers, regenerate studies or match earlier pixels.

## Maintaining examples

Under [Drawing as Code (DaC)](../DRAWING_AS_CODE.md), extract the operation that helps another artist make a choice. For example, share the ability to vary pressure along a path and leave the shape of a particular eyelid with the portrait. Test the operation and inspect the rendered example separately.

- Start with the smallest operation that another drawing could reuse. Extend an existing example when the controls and purpose fit. Give a new family of tools its own file and link it here.
- Pair each helper with a runnable example, an editable preview and a note about its limits. Use fresh, public geometry. Link the relevant technique so readers can find the code from a drawing problem.
- Run the [Python SVG checks](python-svg/README.md#checking-changes) for changes to those examples. Add a test for the behaviour a new example demonstrates.
