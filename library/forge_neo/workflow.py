"""Separate review from submission. Rebuild the request on each side of the review."""
import base64
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import tempfile

from library.project_state import StateError, gate
from library.project_state.state import EARLY_DIR

from .client import Client, check, resolve, resolve_stack
from .images import evidence, inspect_image, inspect_mask, unpack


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
        fields(spec, ["name", "weight", "trigger"], ["role"])
        if "role" in spec:
            check(isinstance(spec["role"], str) and re.fullmatch(r"[a-z][a-z0-9_-]*", spec["role"]),
                  "Invalid LoRA role")
        check(isinstance(spec["name"], str) and spec["name"].strip()
              and re.fullmatch(r"[^<>:\r\n,]+", spec["name"]) and number(spec["weight"])
              and isinstance(spec["trigger"], str) and "<" not in spec["trigger"], "Invalid LoRA")


def select_loras(cfg, excluded):
    if not excluded:
        return cfg
    roles = {a.get("role") for a in cfg["loras"]}
    check(None not in roles, "Label every LoRA before filtering by role")
    check(set(excluded) <= roles, "Unknown LoRA role in this profile")
    return dict(cfg, loras=[a for a in cfg["loras"] if a["role"] not in excluded])


def payload(cfg, stack, size, prompt, negative, seed, strength, *, mode="img2img"):
    lines = [f'<lora:{a["name"]}:{a["weight"]}>, {a["trigger"]},' for a in cfg["loras"]]
    req = dict(prompt="\n".join([*lines, prompt.strip()]) + "\n", negative_prompt=negative.strip(),
               seed=seed, width=size[0], height=size[1], steps=cfg["steps"], cfg_scale=cfg["cfg_scale"],
               sampler_name=cfg["sampler"], scheduler=stack["scheduler"],
               batch_size=1, n_iter=1, restore_faces=False,
               send_images=True, save_images=False, override_settings_restore_afterwards=True,
               override_settings={"sd_model_checkpoint": stack["checkpoint"],
                                  "forge_additional_modules": stack["modules"]})
    if mode == "img2img":
        req.update(denoising_strength=strength, resize_mode=0, include_init_images=False)
    else:
        check(mode == "txt2img", "Unknown mode")
        req.update(enable_hr=False, styles=[], alwayson_scripts={},
                   disable_extra_networks=not cfg["loras"])
    if "distilled_cfg_scale" in cfg:
        req["distilled_cfg_scale"] = cfg["distilled_cfg_scale"]
    return req


def project_case(private, path):
    case = Path(path).resolve()
    check(case.is_relative_to(private) and len(case.relative_to(private).parts) >= 3
          and case.relative_to(private).parts[0] in ("artworks", "studies"), "Use a private project case")
    return case


def production_approvals(private, case, mode, source, *, early=False):
    """A study may use a guide owned by a separate artwork project."""
    approvals = {}
    projects = {"case": private.joinpath(*case.relative_to(private).parts[:2])}
    if early:
        check(projects["case"].parent.name == "artworks", "Early txt2img needs an artwork project")
    guide = None
    if source:
        path = Path(source["guide"])
        guide = path, source["guide_sha256"]
        parts = path.relative_to(private).parts
        if len(parts) >= 3 and parts[0] in ("artworks", "studies"):
            owner = private.joinpath(*parts[:2])
            if owner != projects["case"]:
                projects["guide"] = owner
    for role, project in projects.items():
        manifest = project / "project-state.json"
        if project.parent.name == "studies" and not (manifest.exists() or manifest.is_symlink()):
            continue
        try:
            stage = "comparison" if mode == "txt2img" else "cleanup"
            if early:
                stage = "early-txt2img"
            approvals[role] = gate(project, stage, guide=guide)["approvals"]
        except StateError as exc:
            raise ValueError(str(exc)) from exc
    return approvals


def review_digest(review):
    data = json.dumps(review, sort_keys=True, allow_nan=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def read_inputs(private, case, mode, seeds):
    path = case / "input.json"
    check(path.is_file() and not path.is_symlink(), "Expected a regular input.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    required = ["prompt", "negative_prompt"]
    if seeds is None:
        required.append("seed")
    if mode == "txt2img":
        fields(data, required + ["width", "height"], ["face_restoration"])
        size = data["width"], data["height"]
        check(all(type(n) is int and 256 <= n <= 2048 and n % 8 == 0 for n in size),
              "Use dimensions divisible by eight from 256 through 2048")
        return data, size, None, {}
    fields(data, required + ["guide"], ["strength", "mask", "steps", "scheduler", "face_restoration"])
    if "strength" in data:
        check(number(data["strength"]) and 0 < data["strength"] <= 1, "Invalid denoising strength")
    check(isinstance(data["guide"], str) and data["guide"], "Expected a guide path")
    guide = case / data["guide"]
    check(guide.is_file() and not guide.is_symlink() and guide.resolve().is_relative_to(private),
          "Expected a private, regular PNG guide")
    raw = guide.read_bytes()
    size, _ = inspect_image(raw)
    return data, size, raw, dict(guide=str(guide.resolve()), guide_sha256=hashlib.sha256(raw).hexdigest())


def run(private, action, case=None, route=0, *, base_model=None, mode="img2img",
        exclude_roles=(), seeds=None, early=False):
    check(not early or (mode == "txt2img" and action in ("prepare", "generate")),
          "Use --early only for txt2img preparation and generation")
    private = Path(private).resolve()
    cfg = select_loras(read_profile(private, base_model), exclude_roles)
    check(0 <= route < len(cfg["routes"]), "Unconfigured route")
    client = Client(cfg["routes"][route], mode)
    guide_keys = {"init_images"} if mode == "img2img" else set()
    if action == "probe":
        check(seeds is None, "Probe takes no seeds")
        stack = resolve_stack(client, cfg)
        keys = payload(cfg, stack, (0, 0), "", "", -1, cfg["strength"], mode=mode).keys()
        client.verify(keys | guide_keys)
        return stack

    check(action in ("prepare", "generate") and case, "Expected prepare or generate and a case folder")
    case = project_case(private, case)
    if seeds is not None:
        check(seeds and all(type(s) is int and 0 <= s < 2**32 for s in seeds)
              and len(set(seeds)) == len(seeds), "Use distinct explicit seeds")
    paths = [case] if seeds is None else [case / f"seed-{s}" for s in seeds]
    for folder in paths:
        check(not folder.is_symlink(), "Unexpected case link")
        prepared = folder / "prepared.json"
        if action == "generate":
            check(prepared.is_file() and not prepared.is_symlink(), "Prepare this case first")
        else:
            check(not prepared.exists(), "Case already prepared")
        check(not (folder / "POST.started").exists(), "Submission already attempted")
        check(not list(folder.glob("result.*")) and not (folder / "generation.json").exists(),
              "An output already exists")

    data, size, raw, source = read_inputs(private, case, mode, seeds)
    if "face_restoration" in data:
        name = data["face_restoration"]
        check(isinstance(name, str) and name.strip(), "Invalid face restorer")
    if "steps" in data or "scheduler" in data:
        cfg = {**cfg, **{k: data[k] for k in ("steps", "scheduler") if k in data}}
        validate_settings(cfg)
    mask = None
    if "mask" in data:
        name = data["mask"]
        check(isinstance(name, str) and name and Path(name).name == name,
              "Use a mask filename in the case folder")
        path = case / name
        check(path.is_file() and not path.is_symlink(), "Expected a regular mask file")
        mask = path.read_bytes()
        inspect_mask(mask, size)
        source.update(mask=name, mask_sha256=hashlib.sha256(mask).hexdigest())
        guide_keys.add("mask")
    approvals = production_approvals(private, case, mode, source, early=early)
    if seeds is None:
        check(type(data["seed"]) is int and -1 <= data["seed"] < 2**32, "Invalid seed")
    prompt, negative = data["prompt"], data["negative_prompt"]
    check(isinstance(prompt, str) and prompt.strip() and isinstance(negative, str)
          and "<lora:" not in (prompt + negative).lower(), "Set LoRAs only in the profile")
    stack = resolve_stack(client, cfg)
    req = payload(cfg, stack, size, prompt, negative, data.get("seed", -1),
                  data.get("strength", cfg["strength"]), mode=mode)
    if "face_restoration" in data:
        restorer = resolve(client.inventory("face-restorers"), data["face_restoration"], ("name",))
        req["restore_faces"] = True
        req["override_settings"]["face_restoration_model"] = restorer["name"]
    if mask is not None:
        # Preserve full-frame context and use the guide itself to initialize the edit.
        req.update(inpaint_full_res=False, inpainting_fill=1, inpainting_mask_invert=0, mask_blur=0)
    client.verify(req.keys() | guide_keys)
    common = dict(endpoint=client.base + client.path, stack=stack, **source)
    if approvals:
        common["approvals"] = approvals
    if base_model is not None:
        common["base_model"] = base_model
    if exclude_roles:
        common["excluded_roles"] = sorted(set(exclude_roles))

    # Check every selected snapshot before the first POST. Never skip an attempted case.
    reviews = []
    for folder, seed in zip(paths, seeds if seeds is not None else [req["seed"]]):
        review = dict(common, request=dict(req, seed=seed))
        prepared = folder / "prepared.json"
        existing = prepared.read_text(encoding="utf-8") if action == "generate" else None
        # Keep the prompt boundary in the reviewed snapshot, outside the model request.
        # Older snapshots must still match their original serialization exactly.
        if mode == "img2img" and cfg["loras"] and (existing is None or "prompt_start" in json.loads(existing)):
            review["prompt_start"] = req["prompt"].rindex(prompt.strip())
        snapshot = json.dumps(review, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        if action == "prepare":
            folder.mkdir(exist_ok=True)
            with prepared.open("x", encoding="utf-8") as f:
                f.write(snapshot)
        else:
            check(existing == snapshot, "Request changed. Review a fresh case.")
        reviews.append(review)
    if action == "generate":
        reports = []
        for folder, review in zip(paths, reviews):
            early_root = private.joinpath(*case.relative_to(private).parts[:2]) if early else None
            if early:
                reserve_early(early_root, folder, approvals["case"])
            else:
                check(production_approvals(private, case, mode, source) == approvals,
                      "Approval changed. Review a fresh case.")
            report = submit_case(client, folder, review, raw, size, mask=mask, early_root=early_root)
            reports.append(report)
        return reports[0] if seeds is None else reports
    return reviews[0] if seeds is None else reviews


def reserve_early(root, case, expected):
    """Serialize the last approval check and reservation with Project State decisions."""
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        try:
            current = gate(root, "early-txt2img")["approvals"]
        except StateError as exc:
            raise ValueError(str(exc)) from exc
        check(current == expected, "Approval changed. Review a fresh case.")
        receipts = root / EARLY_DIR
        receipts.mkdir(exist_ok=True)
        with (receipts / "pending").open("x", encoding="utf-8") as stream:
            stream.write(case.relative_to(root).as_posix())
    finally:
        os.close(fd)


def submit_case(client, case, review, raw, size, *, mask=None, early_root=None):
    req = review["request"].copy()
    if raw is not None:
        req["init_images"] = [base64.b64encode(raw).decode("ascii")]
    if mask is not None:
        req["mask"] = base64.b64encode(mask).decode("ascii")
    marker = case / "POST.started"
    marker.touch(exist_ok=False)
    try:
        body = client.submit(req)
    except Exception as exc:
        raise RuntimeError("Submission attempted. Check the server and case before any retry.") from exc

    # Forge may hold no other copy. Keep the original bytes even if JSON decoding fails.
    try:
        response = json.loads(body)
        result, suffix = unpack(response, size)
        digest = hashlib.sha256(result).hexdigest()
        if early_root:
            # Cover exact copies before the lead registers the result, even during a batch.
            receipt = early_root / EARLY_DIR / digest
            if not receipt.exists():
                receipt.touch(exist_ok=False)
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
    report = {"image": str(target), "image_sha256": digest,
              "review_sha256": review_digest(review),
              **evidence(target, response.get("info"), review["stack"]["loras"])}
    if early_root:
        # Return the manifest fragment even if a later seed fails. The lead registers it.
        report["artifact"] = dict(
            revision=1, path=Path(report["image"]).relative_to(early_root).as_posix(),
            sha256=report["image_sha256"], inputs={}, operation="early-txt2img",
            settings=dict(approvals=review["approvals"]["case"], seed=report["seed"],
                          review_sha256=report["review_sha256"]),
            tool_version="Forge Neo txt2img", frame=dict(width=size[0], height=size[1]),
            sharing="local")
    with (case / "generation.json").open("x", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    if early_root:
        (early_root / EARLY_DIR / "pending").unlink()
    return report
