# Forge Neo cleanup

An optional client for [Model-Assisted Cleanup](../../techniques/model-assisted-cleanup.md#cleanup-backends). It sends one approved PNG to the selected Forge Neo img2img endpoint. ImageGen remains the default. The client never discovers servers, changes routes automatically or starts a server.

## Setup

Run from the repository root with Python 3.10+ and Pillow with WebP support.

```sh
python3 -m pip install -r library/forge_neo/requirements.txt
python3 -B -m unittest discover -s library/forge_neo/tests -v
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

The guide path resolves relative to the case or can be absolute inside the private tree. Use one still PNG with dimensions divisible by eight, each from 256 through 2048 pixels. The original file, including any metadata, is sent at its native size. Check it before sharing. Set seed to -1 or an integer from 0 through 4294967295. Optional `strength` overrides the profile for this case (greater than zero and at most one). Put LoRA tags in the profile only.

```sh
casepath=private/artworks/example/cleanup/forge-01
python3 -B -m library.forge_neo probe
python3 -B -m library.forge_neo prepare "$casepath"
```

Both commands use GET only. The probe checks the model stack and img2img schema. Preparation also validates the guide and writes `prepared.json` once, including its digest and the resolved settings without the encoded image. Review the endpoint, guide, resolution, prompt, adapters and settings. To select a different approved route before submission, use a new case and pass the same zero-based `--route` index to each command.

Only after review, run once:

```sh
python3 -B -m library.forge_neo generate "$casepath"
```

Generation rebuilds the request, checks it against the reviewed snapshot and creates `POST.started` exclusively before submitting. The request asks Forge to restore previous model settings and return the image without saving it on the server. A timeout can leave the outcome unknown. Keep the marker and check server state. Never automatically retry.

If a complete response arrives but decoding, image validation or saving fails, look for `recovery-*.bin` in the case. It contains the original response body, which may include private images and prompts. Inspect it locally and keep it separate from validated outputs. No copy can be guaranteed after a transport failure or if the case storage itself is unavailable.

The case receives one original `result.png`, `result.jpg` or `result.webp` after shape and size checks. Preserve it privately. The report includes the actual seed when available and adapter hash evidence from PNG parameters or EXIF UserComment. The client accepts one unsigned 32-bit seed in the API list, falls back to a valid seed in the image metadata and otherwise reports `null`. A recorded adapter hash without an inventory hash remains unverified. Malformed hashes yield `unknown` without invalidating the image. Inspect the result independently and compare it with the submitted guide. Keep a reviewed raster if it meets the brief. Use [reconstruction](../../techniques/code-reconstruction.md#generated-outputs) for the required editable marks.
