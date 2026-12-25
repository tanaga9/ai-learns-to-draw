"""Separate review from submission. Rebuild the request on each side of the review."""
import base64
import hashlib
import json
import math
from pathlib import Path
import re
import tempfile

from .client import Client, check, resolve_stack
from .images import evidence, inspect_image, unpack


def fields(data, required, optional=()):
    check(isinstance(data, dict) and set(required) <= data.keys()
          and not data.keys() - set(required) - set(optional), f"Expected fields {required}, optional {optional}")


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def read_profile(private, base_model=None):
    path = private / "forge-neo" / "PROFILE.md"
    check(path.is_file() and not path.is_symlink(), "Forge Neo unavailable: no local profile")
    blocks = re.findall(r"^```json\s*\n(.*?)^```\s*$", path.read_text(encoding="utf-8"), re.S | re.M)
    check(len(blocks) == 1, "Expected one JSON block in PROFILE.md")
    cfg = json.loads(blocks[0])
    check(isinstance(cfg, dict), "Expected a profile object")
    alternatives = cfg.pop("base_models", {})
    check(isinstance(alternatives, dict), "Expected named base models")
    validate_settings(cfg)
    if base_model is None:
        return cfg
    check(isinstance(base_model, str) and base_model.strip() and base_model in alternatives,
          "Unknown base model in private profile")
    selected = alternatives[base_model]
    check(isinstance(selected, dict) and "routes" not in selected,
          "Base models must use the profile routes")
    # A checkpoint may need different modules, adapters and sampling settings.
    cfg = dict(selected, routes=cfg["routes"])
    validate_settings(cfg)
    return cfg


def validate_settings(cfg):
    fields(cfg, ["routes", "checkpoint", "modules", "sampler", "scheduler", "steps",
                 "cfg_scale", "strength", "loras"], ["model_hash", "distilled_cfg_scale"])
    check(isinstance(cfg["routes"], list) and cfg["routes"], "Missing approved route")
    for route in cfg["routes"]:
        check(isinstance(route, str), "Invalid route")
        Client(route)  # Validate origins without making requests.
    check(isinstance(cfg["modules"], list) and isinstance(cfg["loras"], list), "Invalid lists")
    for name in [cfg["checkpoint"], cfg["sampler"], cfg["scheduler"], *cfg["modules"]]:
        check(isinstance(name, str) and name.strip(), "Missing model or sampling setting")
    if "model_hash" in cfg:
        check(isinstance(cfg["model_hash"], str) and cfg["model_hash"].strip(), "Invalid model hash")
    check(type(cfg["steps"]) is int and 1 <= cfg["steps"] <= 150, "Invalid steps")
    for key in ("cfg_scale", "distilled_cfg_scale", "strength"):
        if key in cfg:
            check(number(cfg[key]) and 0 < cfg[key] <= (1 if key == "strength" else 30), key)
    for spec in cfg["loras"]:
        fields(spec, ["name", "weight", "trigger"])
        check(isinstance(spec["name"], str) and spec["name"].strip()
              and re.fullmatch(r"[^<>:\r\n,]+", spec["name"]) and number(spec["weight"])
              and isinstance(spec["trigger"], str) and "<" not in spec["trigger"], "Invalid LoRA")


def payload(cfg, stack, size, prompt, negative, seed, strength):
    lines = [f'<lora:{a["name"]}:{a["weight"]}>, {a["trigger"]},' for a in cfg["loras"]]
    req = dict(prompt="\n".join([*lines, prompt.strip()]) + "\n", negative_prompt=negative.strip(),
               seed=seed, width=size[0], height=size[1], steps=cfg["steps"], cfg_scale=cfg["cfg_scale"],
               sampler_name=cfg["sampler"], scheduler=stack["scheduler"], denoising_strength=strength,
               batch_size=1, n_iter=1, restore_faces=False, resize_mode=0, include_init_images=False,
               send_images=True, save_images=False, override_settings_restore_afterwards=True,
               override_settings={"sd_model_checkpoint": stack["checkpoint"],
                                  "forge_additional_modules": stack["modules"]})
    if "distilled_cfg_scale" in cfg:
        req["distilled_cfg_scale"] = cfg["distilled_cfg_scale"]
    return req


def run(private, action, case=None, route=0, *, base_model=None):
    private = Path(private).resolve()
    cfg = read_profile(private, base_model)
    check(0 <= route < len(cfg["routes"]), "Unconfigured route")
    client = Client(cfg["routes"][route])
    if action == "probe":
        stack = resolve_stack(client, cfg)
        keys = payload(cfg, stack, (0, 0), "", "", -1, cfg["strength"]).keys()
        client.verify(keys | {"init_images"})
        return stack

    check(action in ("prepare", "generate") and case, "Expected prepare or generate and a case folder")
    case = Path(case).resolve()
    check(case.is_relative_to(private) and len(case.relative_to(private).parts) >= 3
          and case.relative_to(private).parts[0] in ("artworks", "studies"), "Use a private project case")
    prepared = case / "prepared.json"
    marker = case / "POST.started"
    if action == "generate":
        check(prepared.is_file() and not prepared.is_symlink(), "Prepare this case first")
        check(not marker.exists(), "Submission already attempted")
    data = json.loads((case / "input.json").read_text(encoding="utf-8"))
    fields(data, ["guide", "prompt", "negative_prompt", "seed"], ["strength"])
    seed = data["seed"]
    check(type(seed) is int and -1 <= seed < 2**32, "Invalid seed")
    strength = data.get("strength", cfg["strength"])
    check(number(strength) and 0 < strength <= 1, "Invalid denoising strength")
    prompt, negative = data["prompt"], data["negative_prompt"]
    check(isinstance(prompt, str) and prompt.strip() and isinstance(negative, str)
          and "<lora:" not in (prompt + negative).lower(), "Set LoRAs only in the profile")
    check(isinstance(data["guide"], str) and data["guide"], "Expected a guide path")
    guide = case / data["guide"]
    check(guide.is_file() and not guide.is_symlink() and guide.resolve().is_relative_to(private),
          "Expected a private, regular PNG guide")
    raw = guide.read_bytes()
    size, _ = inspect_image(raw)
    stack = resolve_stack(client, cfg)
    req = payload(cfg, stack, size, prompt, negative, seed, strength)
    client.verify(req.keys() | {"init_images"})
    review = dict(endpoint=client.base + "/sdapi/v1/img2img", guide=str(guide.resolve()),
                  guide_sha256=hashlib.sha256(raw).hexdigest(), stack=stack, request=req)
    if base_model is not None:
        review["base_model"] = base_model
    snapshot = json.dumps(review, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
    if action == "prepare":
        with prepared.open("x", encoding="utf-8") as f:
            f.write(snapshot)
        return review

    check(prepared.read_text(encoding="utf-8") == snapshot, "Request changed. Review a fresh case.")
    check(not list(case.glob("result.*")), "An output already exists")
    req["init_images"] = [base64.b64encode(raw).decode("ascii")]
    marker.touch(exist_ok=False)
    try:
        body = client.submit(req)
    except Exception as exc:
        raise RuntimeError("Submission attempted. Check the server and case before any retry.") from exc

    # Forge may hold no other copy. Keep the original bytes even if JSON decoding fails.
    try:
        response = json.loads(body)
        result, suffix = unpack(response, size)
        target = case / ("result." + suffix)
        with tempfile.TemporaryDirectory(dir=case) as staging:
            staged = Path(staging) / target.name
            staged.write_bytes(result)
            target.hardlink_to(staged)  # Publish only a complete file, without replacing one.
    except Exception as exc:
        with tempfile.NamedTemporaryFile(dir=case, prefix="recovery-", suffix=".bin",
                                         delete=False) as archive:
            archive.write(body)
        raise RuntimeError(f"Result validation or save failed. Private response: {archive.name}. "
                           "Keep POST.started and do not resubmit.") from exc
    return {"image": str(target), **evidence(target, response.get("info"), stack["loras"])}
