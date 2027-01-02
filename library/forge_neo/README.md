# Forge Neo cleanup and comparisons

An optional client for [Model-Assisted Cleanup](../../techniques/model-assisted-cleanup.md#cleanup-backends). ImageGen remains the default for production. The Forge Neo client defaults to img2img with one approved PNG. Choose [00a production](#early-txt2img) or a [text-only comparison](#text-only-comparisons) explicitly. The client never discovers servers, changes routes automatically or starts a server.

## Setup

Run from the repository root with Python 3.10+, Pydantic 2 and Pillow with WebP support.

For artwork cases and studies with a project manifest, `prepare` and `generate` run the [approval gate](../project_state/README.md#check-user-approval) before connecting. Artwork cases require a manifest. If the guide comes from a different artwork or registered study, the client checks that project too. The client binds the reviewed request to the current approvals and checks again before each submission, including each seed. Renewed approval requires a fresh case. A probe or local comparison of saved files does not generate images.

```sh
uv run --locked python -B -m unittest discover -s library/forge_neo/tests -v
```

Tests use synthetic images, a temporary profile and a simulated HTTP transport. They need no running backend. Actual cleanup needs a configured Forge Neo server. Only use trusted origins that can accept the intended guide. The client connects directly without proxies, redirects or authentication headers.

## Private configuration

Create `private/forge-neo/PROFILE.md` locally only when setting up an approved backend. If it is missing or incomplete, stop. It contains local instructions and exactly one fenced JSON block with these fields. Keep real values, model inventories, prompts, adapter preferences and output metadata out of shared files.

```json
{
  "routes": ["https://example.invalid"],
  "checkpoint": "example-checkpoint",
  "modules": ["example-vae", "example-encoder"],
  "sampler": "example-sampler",
  "scheduler": "example-schedule",
  "steps": 20,
  "cfg_scale": 4,
  "strength": 0.5,
  "loras": []
}
```

These are placeholders. Use exact inventory names or unique filename stems. List external modules in server order. Supply an empty array for a fully integrated checkpoint. Optional `model_hash` pins the server's checkpoint hash. Optional `distilled_cfg_scale` sets the model's shift. Set steps from 1 to 150 and scales above zero through 30.

Each optional adapter entry has `name` (unique name or alias), numeric `weight` and string `trigger`. The client inserts these in order before the case prompt. The client rejects missing or blank checkpoint identifiers, module filenames and LoRA names or paths before submission. Inspect the resolved files and actual prompt before generating. For an adapter comparison, plan the trigger text separately.

An optional `role` describes why the adapter is used. Choose a lowercase label starting with a letter, using letters, digits, underscores or hyphens. For example, a profile might contain these entries in `loras`.

```json
[
  {"name": "example-a", "trigger": "ink", "weight": 0.5, "role": "style"},
  {"name": "example-b", "trigger": "turn", "weight": 0.4, "role": "pose"}
]
```

To omit only the second role, pass `--exclude-role pose` to `probe`, `prepare` and `generate`. Repeat the option for additional roles. Filtering requires a role on every adapter in the selected stack and rejects unknown roles. It removes the corresponding generated trigger lines. Check for repeated triggers in the case text yourself. Without filtering all entries remain active. Never infer a role from a filename or change a local profile automatically.

## Alternative base models

For an agreed [second cleanup](../../techniques/model-assisted-cleanup.md#another-base-model), the optional `base_models` object in the same private profile maps local aliases to complete settings. Each value uses the fields above **except** `routes` and `base_models`. Only the approved route list is shared. Specify modules and adapters explicitly, using empty arrays where appropriate. The default checkpoint, hash, triggers and sampling settings do not carry over. Never guess missing values or edit the profile automatically.

For example, the following fragment illustrates one entry with placeholders.

```json
{
  "base_models": {
    "fabric": {
      "checkpoint": "alternative-checkpoint",
      "modules": [],
      "sampler": "example-sampler",
      "scheduler": "example-schedule",
      "steps": 20,
      "cfg_scale": 4,
      "strength": 0.5,
      "loras": []
    }
  }
}
```

Use a new case with the same reviewed guide. Pass the same `--base-model fabric` to `probe`, `prepare` and, only after review, `generate`. Omit the option for the existing default. Check the resolved checkpoint against A and review any coupled changes before submitting. A different alias may resolve to the same checkpoint. The prepared snapshot binds the chosen alternative and resolved request. Unknown names fail before connection. Keep aliases, settings and reports private.

## One guide, one case

Create a fresh directory inside `private/artworks/<title>/` or `private/studies/<question>/`. Inspect the guide and put an `input.json` in the case. This example assumes the case is two levels below its project.

```json
{
  "guide": "../../rough/mean.png",
  "prompt": "Describe the approved subject and visual treatment.",
  "negative_prompt": "",
  "seed": 42
}
```

The guide path resolves relative to the case or can be absolute inside the private tree. Use one still PNG with dimensions divisible by eight, each from 256 through 2048 pixels. Store both guide and optional mask in display orientation. Preparation and generation reject EXIF rotation or reflection before connecting to the server. The original file, including any metadata, is sent at its native size. Check it before sharing. Set seed to -1 or an integer from 0 through 4294967295. Optional `strength` overrides the profile for this case (greater than zero and at most one). Put LoRA tags in the profile only.

### Optional inpainting

For an authorized inpainting case, add `"mask": "mask.png"` to the img2img input. Put the stencil in the case folder. Use an opaque 8-bit grayscale PNG of the same size with exactly two values. White marks the region to redraw and black marks the region to keep. Review both files and their sharing scope. The server receives the entire guide, including the protected area, plus the stencil.

Preparation checks the server fields and records the mask digest. The client uses full-frame context, original pixels as the starting fill, no inversion and zero mask blur. A changed mask requires fresh preparation. Preserve the original return and check the protected pixels independently. For exact preservation, composite the edit back over the guide through the reviewed stencil and verify the exported pixels in the protected area. Lossy encoders can alter pixels anywhere in the frame.

### Matched inpaint pairs

These local commands use saved results. They verify the prepared request, returned bytes, guide and stencil digests. They neither contact a model nor change the raw output. Keep the original input files available at their reviewed paths.

```sh
root=private/artworks/example/cleanup
uv run --locked python -B -m library.forge_neo protect "$root/first/seed-1"
uv run --locked python -B -m library.forge_neo pairs \
  --left "$root/first/seed-1" "$root/first/seed-2" \
  --right "$root/second/seed-2" "$root/second/seed-1" \
  --viewer matched.html --detail Contact 20 40 96 96
```

`protect` creates `restored/protected.png` and `restored/check.json` in one new directory inside the case. The saved mask determines every exported pixel. See [how verification works](../compositing/README.md#restore-and-verify).

`pairs` reconstructs protected previews in memory. Use one project and the same guide, mask and frame. Within each side vary only the seed. Each seed must be explicit, unique on its side and confirmed by the generation report. Cases can be separate folders or children of a seed batch. The report lists the matched folders, pixel counts and changed setting names. Use `compare` for exact differences. Changes to several fields together cannot isolate the effect of one setting.

Conflicting API and image seeds stop comparisons. For older reports with a single recorded seed, the client checks it against metadata in the saved result after verifying its digest. You can still run `protect` because pixel restoration uses only the verified images and mask.

Open the new file in the project's `scratch/` directory. Selecting a seed loads both sides. A is the left recipe and B the right. Use `--language ja` for Japanese controls. To check returned marks, repeat the same comparison with `--choices "$reply"` in place of `--viewer matched.html`. Keep raw returns in the [project gallery](../visual_review/README.md#project-gallery) and distinguish the restored versions. Review marks are independent of approval.

### Prepare and run

To reproduce known source settings in an img2img comparison, a case can override `steps` (integer from 1 to 150) and `scheduler` (server name). Optional `face_restoration` selects an exact name from the server's face restorers for this request. Omit it to leave restoration off. Check the prepared values and returned metadata. A restorer can affect protected faces, so check the result against the guide and keep any pixel restoration separate from the original.

For [Stage 1 comparisons](../../techniques/model-assisted-cleanup.md#explore-stage-1-candidates) from an agent rough, omit `strength` to use the selected profile's starting value. Verify it in the prepared request. Give each seed its own case. To test for drift, reuse those explicit seeds in new cases with a lower `strength`. For a random seed, use the verified returned value when pairing cases.

```sh
casepath=private/artworks/example/cleanup/forge-01
uv run --locked python -B -m library.forge_neo probe
uv run --locked python -B -m library.forge_neo prepare "$casepath"
```

Both commands use GET only. The probe checks the model stack and img2img schema. Preparation also validates the guide and writes `prepared.json` once, including its digest and the resolved settings without the encoded image. Review the endpoint, guide, resolution, prompt, adapters and settings. To select a different approved route before submission, use a new case and pass the same zero-based `--route` index to each command.

Run once after review.

```sh
uv run --locked python -B -m library.forge_neo generate "$casepath"
```

Generation rebuilds the request, checks it against the reviewed snapshot and creates `POST.started` exclusively before submitting. The request asks Forge to restore previous model settings and return the image without saving it on the server. A timeout can leave the outcome unknown. Keep the marker and check server state. Never automatically retry.

If a complete response arrives but decoding, image validation or saving fails, look for `recovery-*.bin` in the case. It contains the original response body, which may include private images and prompts. Inspect it locally and keep it separate from validated outputs. No copy can be guaranteed after a transport failure or if the case storage itself is unavailable.

The case receives one original `result.png`, `result.jpg` or `result.webp` after shape and size checks. Preserve it privately. The report records `api_seed` from a single entry in the API list and `image_seed` from PNG parameters or EXIF UserComment. Each must be an unsigned 32-bit integer or is recorded as `null`. The resolved `seed` is the sole valid value or the value both sources agree on. It is `null` if neither is valid or the sources disagree.

If the embedded record contains [contradictory settings](../image_metadata/README.md#compare-a-folder), the client preserves the image and API seed, lists `conflicting_keys` and leaves both `image_seed` and `seed` null. Comparison stops for this report. The original remains available for protection and inspection.

The report also checks adapter hashes in the image metadata. A recorded adapter hash without an inventory hash remains unverified. Malformed hashes yield `unknown` without invalidating the image. Inspect the result independently and compare it with the submitted guide. Keep a reviewed raster if it meets the brief. Use [reconstruction](../../techniques/code-reconstruction.md#generated-outputs) for the required editable marks.

## Early txt2img

For [00a](../../WORKFLOW.md#00a-early-txt2img) use a fresh folder in a private artwork project. Follow [Project State](../project_state/README.md#00a-early-txt2img), confirm explicit Forge Neo selection and check the private profile. Use the same text-only JSON fields as below, omitting `seed` for a series. The example assumes a prepared input file and authorized trial budget.

```sh
trial=private/artworks/example/early/round-1
uv run --locked python -B -m library.forge_neo probe --mode txt2img
uv run --locked python -B -m library.forge_neo prepare "$trial" --mode txt2img --early --seeds 42 73
```

Review each prepared request, including the 00a scope, prompts, frame, model, adapters and sampling settings. After review, submit once.

```sh
uv run --locked python -B -m library.forge_neo generate "$trial" --mode txt2img --early --seeds 42 73
uv run --locked python -B -m library.forge_neo compare "$trial/seed-42" "$trial/seed-73" --sheet
```

Each `generation.json` contains an `artifact` object ready for registration by the lead. Keep the manifest and decisions separate from the client. Recheck the originals at delivery size before offering a choice. The sheet supplies no approval. The reviewed purpose is bound before submission. Omitting `--early` uses the separate comparison mode and cannot replay a prepared 00a case.

Before each POST the client records the case path in the private artwork's `.early-txt2img/pending` under the project lock. A successful save of the result and report clears that reservation. A timeout, interrupted run or failed save blocks further 00a submissions, decisions and handoffs across cases. Check the named case, its `POST.started`, any saved response and the backend records. While the outcome is uncertain, leave the reservation in place. Once resolved, register the completed output or confirmed failure in Project State and move `pending` into that case under a fresh reconciliation filename. Preserve `POST.started`. Never retry an attempted case.

Keep the local SHA-256 markers in `.early-txt2img/`. The client checks them before cleanup, including before a result is registered. It also checks guide paths, hashes and registered dependencies in the case and guide projects. Check provenance manually for unregistered edits and copies moved outside those projects.

## Text-only comparisons

To match a source that used face restoration, set `face_restoration` in the text case to the exact server name. It defaults to off. Keep the same setting across the series and verify the returned metadata.

Use `--mode txt2img` without `--early` only for an agreed [comparison](../../WORKFLOW.md#optional-text-only-comparison). The same profile, sharing limits and review rules apply. Use a fresh case. Specify dimensions in pixels within the same limits as a guide. The client rejects a guide, mask or strength in this input. It sends no image and requests a single pass without high-resolution processing. A failed cleanup never selects this mode.

```json
{
  "width": 1024,
  "height": 768,
  "prompt": "A violinist with short hair and a dark jacket, looking towards the conductor while playing.",
  "negative_prompt": "",
  "seed": 42
}
```

```sh
trial=private/studies/example/text-01
uv run --locked python -B -m library.forge_neo probe --mode txt2img
uv run --locked python -B -m library.forge_neo prepare "$trial" --mode txt2img
```

Review the resolved endpoint, frame, prompts, model stack and sampling settings. Check any differences from the planned comparator. Pass the same model, route and role options throughout.

```sh
uv run --locked python -B -m library.forge_neo generate "$trial" --mode txt2img
```

## Seed series and offline comparison

For either mode, omit `seed` from a fresh parent case's `input.json` and specify distinct unsigned 32-bit seeds on the command line. Each seed gets a separate reviewed case. For a prompt change, use another parent with the revised wording. Pair corresponding seeds and record the change as exploration.

```sh
trial=private/studies/example/text-series
uv run --locked python -B -m library.forge_neo prepare "$trial" --mode txt2img --seeds 42 73
uv run --locked python -B -m library.forge_neo compare "$trial/seed-42" "$trial/seed-73"
```

Review every prepared request before generating. The client checks all selected snapshots before the first POST and submits sequentially. A failure stops the series. Reconcile any unknown submission before continuing. Select only remaining unattempted seeds.

```sh
uv run --locked python -B -m library.forge_neo generate "$trial" --mode txt2img --seeds 42 73
uv run --locked python -B -m library.forge_neo compare "$trial/seed-42" "$trial/seed-73" --sheet
```

`compare` reads two or more prepared cases in one private project without a server or profile. It shows differences from the first request, including the endpoint, guide digest, effective prompts and resolved stack. Generation saves `generation.json` beside each original result. Compare requested and reported seeds and check adapter evidence separately. Missing evidence stays unknown. Keep the report private.

With `--sheet`, each case needs one result of the same dimensions. The first case receives a new `comparison.png` with numbered full frames at a common scale. Labels show the reported seed or `?` when unavailable. An amber `!` flags a mismatch with an explicit seed. Existing sheets are never overwritten. Inspect the originals independently at delivery size before drawing conclusions.

The generation report records digests of the reviewed settings and the original image. Comparison stops if the settings have changed. Sheet creation also checks the image bytes before labelling a panel. Older cases without a report can still be compared with unknown seed and unverified provenance.

## Interactive cleanup comparison

At 07, append completed img2img cases to the [project gallery](../visual_review/README.md#project-gallery). For an isolated comparison without prompt text, use `compare --viewer` for two or more cases from the same stage in one project. Both offline views require the same guide digest, matching image dimensions and a generation report for every case in a set. They check each prepared request and result against the report. Keep direct previews, production passes and text-only experiments separate. Use `--sheet` for older results without reports or for text-only comparisons.

For example, adapt the paths and detail rectangles to the artwork. Put the case paths before the options. Each `--detail` takes a label and native pixel bounds in `x y width height` order.

```sh
root=private/artworks/example/cleanup
uv run --locked python -B -m library.forge_neo compare "$root/first" "$root/second" "$root/third" \
  --viewer round-1.html --language ja --ids A1 A2 B1 --pair A2 B1 \
  --detail 顔 90 12 116 124 --detail 手 45 142 120 90
```

Open the new `scratch/round-1.html` in the owning project. Existing pages are protected. Keep the printed case map and revision privately. Default IDs are 01, 02 and so on. Assign explicit IDs to preserve labels across batches. The [viewer](../visual_review/README.md#use-the-viewer) displays the prepared checkpoint and strength. Seed comes from the generation report. A question mark indicates missing evidence and a warning flags disagreement with an explicit request. Filtering by model uses the prepared label and cannot establish which model actually ran.

To validate the copied JSON, put it in the shell variable `reply` and pass the same ordered cases and IDs. No server, profile or generation is involved.

```sh
uv run --locked python -B -m library.forge_neo compare "$root/first" "$root/second" "$root/third" \
  --ids A1 A2 B1 --choices "$reply"
```

The result maps the checked IDs back to case folders. If validation fails, recover the matching set or ask which candidates the user meant. Follow the [shortlist procedure](../../techniques/model-assisted-cleanup.md#shortlist-with-the-user) before using an original. The HTML contains all full frames and comparison settings. Keep it private.
