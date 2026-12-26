"""Read-only inventory resolution and single-attempt Forge Neo transport."""
import json
import re
import urllib.request
from urllib.parse import urlsplit


def check(condition, message):
    if not condition:
        raise ValueError(message)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Forge redirects are disabled")


class Client:
    def __init__(self, route, mode="img2img"):
        check(mode in ("img2img", "txt2img"), "Unknown Forge Neo mode")
        self.mode = mode
        self.path = "/sdapi/v1/" + mode
        url = urlsplit(route)
        check(url.scheme in ("http", "https") and url.hostname and not url.username
              and url.password is None and not url.query and not url.fragment
              and url.path in ("", "/"), "Expected an HTTP(S) origin")
        self.base = route.rstrip("/")
        self.http = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def get(self, path):
        with self.http.open(self.base + path, timeout=30) as response:
            return json.load(response)

    def inventory(self, kind):
        items = self.get("/sdapi/v1/" + kind)
        check(isinstance(items, list) and all(isinstance(i, dict) for i in items),
              f"Invalid {kind} inventory")
        return items

    def verify(self, keys):
        schema = self.get("/openapi.json")
        endpoint = schema["paths"].get(self.path, {})
        check("post" in endpoint, f"Missing {self.mode} POST")
        post = endpoint["post"]
        if "requestBody" not in post and self.mode == "img2img":
            name = "StableDiffusionProcessingImg2Img"
        else:
            ref = post["requestBody"]["content"]["application/json"]["schema"]["$ref"]
            check(ref.startswith("#/components/schemas/"), "Expected local request schema")
            name = ref.split("/")[-1]
        properties = schema["components"]["schemas"][name]["properties"]
        missing = set(keys) - properties.keys()
        check(not missing, f"Unsupported {self.mode} fields: {sorted(missing)}")

    def submit(self, request):
        body = json.dumps(request, allow_nan=False).encode()
        post = urllib.request.Request(self.base + self.path, data=body,
                                      headers={"Content-Type": "application/json"})
        with self.http.open(post, timeout=1800) as response:
            return response.read()


def resolve(items, name, fields, *, stem=False):
    def names(item):
        return [item[k] for k in fields if isinstance(item.get(k), str)]

    matches = [i for i in items if name in names(i)]
    if not matches and stem:
        matches = [i for i in items if any(
            re.split(r"[\\/]", s)[-1].removesuffix(".safetensors") == name for s in names(i))]
    check(len(matches) == 1, f"Expected one inventory match for {name!r}, got {len(matches)}")
    return matches[0]


def required_text(value, label):
    check(isinstance(value, str) and value.strip(), f"Missing or invalid {label}")
    return value


def resolve_stack(client, settings):
    model = resolve(client.inventory("sd-models"), settings["checkpoint"],
                    ("title", "model_name", "filename"), stem=True)
    checkpoint = required_text(model.get("title") or model.get("model_name"), "checkpoint name")
    if settings.get("model_hash"):
        check(model.get("hash") == settings["model_hash"], "Checkpoint hash mismatch")
    modules = client.inventory("sd-modules") if settings["modules"] else []
    files = []
    for name in settings["modules"]:
        module = resolve(modules, name, ("model_name", "filename"), stem=True)
        files.append(required_text(module.get("filename"), "module filename"))
    check(len(files) == len(set(files)), "Duplicate model module")
    resolve(client.inventory("samplers"), settings["sampler"], ("name",))
    schedules = [i for i in client.inventory("schedulers")
                 if isinstance(i.get("name"), str) and i["name"].casefold() == settings["scheduler"].casefold()]
    check(len(schedules) == 1, "Scheduler missing or ambiguous")
    inventory = client.inventory("loras") if settings["loras"] else []
    adapters = []
    for spec in settings["loras"]:
        item = resolve(inventory, spec["name"], ("name", "alias"))
        path = required_text(item.get("path"), "LoRA path")
        registered = required_text(item.get("name"), "LoRA name")
        check(all(a["path"] != path for a in adapters), "Duplicate LoRA file")
        metadata = item.get("metadata")
        digest = metadata.get("sshs_model_hash") if isinstance(metadata, dict) else None
        adapter = dict(name=spec["name"], registered=registered, alias=item.get("alias"),
                       path=path, hash=digest)
        if "role" in spec:
            adapter["role"] = spec["role"]
        adapters.append(adapter)
    return dict(checkpoint=checkpoint, hash=model.get("hash"),
                modules=files, scheduler=schedules[0]["name"], loras=adapters)
