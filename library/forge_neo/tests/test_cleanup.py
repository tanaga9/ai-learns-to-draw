"""Exercise the public client without a private profile or a GPU."""
import base64
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, PngImagePlugin

from library.forge_neo.client import Client, NoRedirect
from library.forge_neo.images import evidence
from library.forge_neo.workflow import run


def picture(color="white", size=(256, 320)):
    data = io.BytesIO()
    meta = PngImagePlugin.PngInfo()
    meta.add_text("parameters", 'test\nSteps: 4, Seed: 77, Lora hashes: "test: abcdef12"')
    Image.new("RGB", size, color).save(data, format="PNG", pnginfo=meta)
    return data.getvalue()


class Cleanup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.case = self.root / "studies" / "example" / "trial"
        self.case.mkdir(parents=True)
        self.profile = self.root / "forge-neo" / "PROFILE.md"
        self.profile.parent.mkdir()
        self.config = dict(routes=["https://example.invalid"], checkpoint="demo", modules=["mod"],
                           model_hash="12345678", sampler="sample", scheduler="schedule",
                           steps=4, cfg_scale=2, distilled_cfg_scale=1, strength=.5,
                           loras=[dict(name="test", weight=.4, trigger="style")])
        self.write_profile()
        self.data = dict(guide="guide.png", prompt="a tree", negative_prompt="", seed=-1)
        self.guide = self.case / "guide.png"
        self.guide.write_bytes(picture())
        self.write_input()
        fields = ("init_images resize_mode include_init_images denoising_strength prompt "
                  "negative_prompt seed batch_size n_iter steps cfg_scale width height sampler_name "
                  "scheduler restore_faces send_images save_images override_settings "
                  "override_settings_restore_afterwards distilled_cfg_scale")
        self.keys = dict.fromkeys(fields.split())
        self.model = dict(title="demo [12345678]", filename="base/demo.safetensors", hash="12345678")
        self.lora = dict(name="registered", alias="test", path="dir/test.safetensors",
                         metadata={"sshs_model_hash": "abcdef12" * 8})
        self.server = {
            "sd-models": [self.model], "sd-modules": [dict(filename="folder/mod.safetensors")],
            "samplers": [dict(name="sample")], "schedulers": [dict(name="Schedule")],
            "loras": [self.lora],
            "openapi.json": {"paths": {"/sdapi/v1/img2img": {"post": {}}},
                             "components": {"schemas": {"StableDiffusionProcessingImg2Img":
                                                        {"properties": self.keys}}}},
        }
        self.posts = []
        self.response = {"images": [base64.b64encode(picture("red")).decode()]}
        http = patch("urllib.request.OpenerDirector.open", side_effect=self.handle)
        self.http = http.start()
        self.addCleanup(http.stop)

    def write_profile(self):
        self.profile.write_text("```json\n" + json.dumps(self.config) + "\n```\n")

    def write_input(self):
        (self.case / "input.json").write_text(json.dumps(self.data))

    def handle(self, request, timeout):
        if isinstance(request, str):
            result = self.server[request.rsplit("/", 1)[1]]
        else:
            self.assertEqual(request.full_url, "https://example.invalid/sdapi/v1/img2img")
            self.posts.append(json.loads(request.data))
            if self.response is None:
                raise TimeoutError()
            if isinstance(self.response, bytes):
                return io.BytesIO(self.response)
            result = self.response
        return io.BytesIO(json.dumps(result).encode())

    def step(self, action="prepare"):
        return run(self.root, action, self.case)

    def test_alternative_uses_own_stack_and_review(self):
        self.server["sd-models"].append(dict(title="other", hash="87654321"))
        self.config["base_models"] = {"fabric": dict(
            checkpoint="other", modules=[], loras=[], steps=8, sampler="sample",
            scheduler="schedule", cfg_scale=3, strength=.6, model_hash="87654321")}
        self.write_profile()
        first = self.step()
        case = self.case.parent / "alternative"
        case.mkdir()
        (case / "input.json").write_text(json.dumps({**self.data, "guide": "../trial/guide.png"}))
        self.assertEqual(run(self.root, "probe", base_model="fabric")["checkpoint"], "other")
        second = run(self.root, "prepare", case, base_model="fabric")
        self.assertEqual(first["guide_sha256"], second["guide_sha256"])
        self.assertEqual(first["stack"]["checkpoint"], self.model["title"])
        self.assertEqual(second["base_model"], "fabric")
        with self.assertRaisesRegex(ValueError, "Request changed"):
            run(self.root, "generate", case)
        self.assertFalse(self.posts)
        run(self.root, "generate", case, base_model="fabric")
        req, = self.posts
        self.assertEqual(req["override_settings"], {
            "sd_model_checkpoint": "other", "forge_additional_modules": []})
        self.assertEqual(req["steps"], 8)
        self.assertNotIn("distilled_cfg_scale", req)
        self.assertNotIn("<lora:", req["prompt"])
        self.assertFalse((self.case / "POST.started").exists())

    def test_unapproved_or_incomplete_alternative_never_connects(self):
        self.config["base_models"] = {
            "broken": {"checkpoint": "other"},
            "redirect": dict(self.config, routes=["https://elsewhere.invalid"]),
        }
        self.write_profile()
        for alias in ("absent", "", "broken", "redirect"):
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                run(self.root, "prepare", self.case, base_model=alias)
        self.http.assert_not_called()

    def test_review_send_and_save_once(self):
        self.step("probe")
        review = self.step()
        self.assertNotIn("init_images", review["request"])
        self.assertFalse(self.posts)
        result = self.step("generate")
        req, = self.posts
        self.assertEqual(base64.b64decode(req["init_images"][0]), self.guide.read_bytes())
        self.assertEqual(req["override_settings"]["forge_additional_modules"], ["folder/mod.safetensors"])
        self.assertTrue(req["override_settings_restore_afterwards"])
        self.assertFalse(req["save_images"])
        self.assertEqual(req["prompt"], "<lora:test:0.4>, style,\na tree\n")
        self.assertFalse(list(self.case.glob("recovery-*")))
        self.assertEqual(result["seed"], 77)
        self.assertEqual(result["lora_hashes"]["test"], "match")
        self.assertEqual(Path(result["image"]).read_bytes(), picture("red"))
        with self.assertRaises(ValueError):
            self.step("generate")
        self.assertEqual(len(self.posts), 1)

    def test_missing_profile_and_incomplete_settings_never_connect(self):
        self.profile.unlink()
        with self.assertRaises(ValueError):
            self.step("probe")
        del self.config["modules"]
        self.write_profile()
        with self.assertRaises(ValueError):
            self.step()
        self.http.assert_not_called()

    def test_reject_bad_inputs_before_connection(self):
        for key, value in [("strength", 0), ("strength", 1.01), ("strength", True),
                           ("seed", -2), ("seed", 2**32), ("seed", False), ("guide", "../missing"),
                           ("api_base", "https://example.invalid"), ("prompt", "<lora:test:1>")]:
            with self.subTest(key=key, value=value):
                (self.case / "input.json").write_text(json.dumps({**self.data, key: value}))
                with self.assertRaises(ValueError):
                    self.step()
        self.http.assert_not_called()

    def test_optional_modules_and_upper_limits(self):
        self.config.update(modules=[], loras=[])
        del self.config["distilled_cfg_scale"]
        self.write_profile()
        self.data.update(strength=1, seed=2**32-1)
        self.write_input()
        req = self.step()["request"]
        self.assertNotIn("distilled_cfg_scale", req)
        self.assertEqual(req["override_settings"]["forge_additional_modules"], [])
        self.assertEqual(req["denoising_strength"], 1)

    def test_wrong_guide_dimensions(self):
        self.guide.write_bytes(picture(size=(257, 320)))
        with self.assertRaises(ValueError):
            self.step()
        self.http.assert_not_called()

    def test_profile_route_and_output_scope(self):
        with self.assertRaises(ValueError):
            run(self.root, "probe", route=-1)
        with self.assertRaises(ValueError):
            run(self.root, "prepare", self.root.parent)
        with self.assertRaises(ValueError):
            Client("file:///tmp/test")
        with self.assertRaises(ValueError):
            NoRedirect().redirect_request()
        self.http.assert_not_called()

    def test_schema_and_inventory_fail_closed(self):
        self.server["loras"].append(self.lora)
        with self.assertRaisesRegex(ValueError, "inventory match"):
            self.step()
        self.server["loras"].pop()
        self.keys.pop("init_images")
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            self.step()
        self.assertFalse(self.posts)

    def test_changes_after_review(self):
        self.step()
        self.guide.write_bytes(picture("black"))
        with self.assertRaisesRegex(ValueError, "changed"):
            self.step("generate")
        self.guide.write_bytes(picture())
        self.lora["path"] = "different"
        with self.assertRaisesRegex(ValueError, "changed"):
            self.step("generate")
        self.lora["path"] = "dir/test.safetensors"
        self.data["prompt"] = "new prompt"
        self.write_input()
        with self.assertRaisesRegex(ValueError, "changed"):
            self.step("generate")
        self.assertFalse(self.posts)

    def test_timeout_never_reposts(self):
        self.response = None
        self.step()
        with self.assertRaises(RuntimeError):
            self.step("generate")
        with self.assertRaisesRegex(ValueError, "already attempted"):
            self.step("generate")
        self.assertEqual(len(self.posts), 1)

    def test_wrong_size_is_not_published(self):
        self.response["images"] = [base64.b64encode(picture(size=(320, 256))).decode()]
        self.step()
        with self.assertRaises(RuntimeError):
            self.step("generate")
        self.assertFalse(list(self.case.glob("result.*")))
        archive, = self.case.glob("recovery-*.bin")
        self.assertEqual(json.loads(archive.read_bytes()), self.response)
        self.assertEqual(archive.stat().st_mode & 0o077, 0)
        with self.assertRaisesRegex(ValueError, "already attempted"):
            self.step("generate")
        self.assertEqual(len(self.posts), 1)

    def test_webp_metadata_and_missing_evidence(self):
        path = self.case / "test.webp"
        exif = Image.Exif()
        text = 'demo\nSteps: 1, Lora hashes: "test: abcdef12"'
        exif[34665] = {37510: b"UNICODE\0" + text.encode("utf-16-be")}
        Image.new("RGB", (20, 20)).save(path, exif=exif)
        item = dict(name="test", registered="registered", alias="test", hash=None)
        result = evidence(path, '{"all_seeds":[0]}', [item])
        self.assertEqual(result["seed"], 0)
        self.assertEqual(result["lora_hashes"]["test"], "recorded_unverified")
        item["hash"] = "a" * 64
        self.assertEqual(evidence(path, None, [item])["lora_hashes"]["test"], "mismatch")
        item["name"] = item["alias"] = "absent"
        self.assertEqual(evidence(path, None, [item])["lora_hashes"]["absent"], "unknown")

    def test_profile_drift_and_guarded_output(self):
        self.step()
        self.config["loras"][0]["weight"] = .9
        self.write_profile()
        with self.assertRaisesRegex(ValueError, "changed"):
            self.step("generate")
        self.config["loras"][0]["weight"] = .4
        self.write_profile()
        path = self.case / "result.webp"
        path.write_bytes(b"keep")
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.step("generate")
        self.assertEqual(path.read_bytes(), b"keep")
        self.assertFalse(self.posts)

    def test_reject_missing_review_and_wrong_checkpoint(self):
        with self.assertRaisesRegex(ValueError, "Prepare"):
            self.step("generate")
        self.http.assert_not_called()
        self.model["hash"] = "changed"
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            self.step()
        self.assertFalse(self.posts)

    def test_non_png_guide_and_symlink(self):
        self.guide.unlink()
        self.guide.symlink_to(self.profile)
        with self.assertRaises(ValueError):
            self.step()
        self.guide.unlink()
        Image.new("RGB", (256, 320)).save(self.guide, format="JPEG")
        with self.assertRaises(ValueError):
            self.step()
        self.http.assert_not_called()

    def test_bad_return_preserves_marker(self):
        self.response["images"] = ["not an image"]
        self.step()
        with self.assertRaises(RuntimeError):
            self.step("generate")
        self.assertTrue((self.case / "POST.started").exists())
        self.assertFalse(list(self.case.glob("result.*")))

    def test_invalid_json_keeps_original_bytes(self):
        self.response = b'{"images":["partial\xff'
        self.step()
        with self.assertRaisesRegex(RuntimeError, "recovery-"):
            self.step("generate")
        archive, = self.case.glob("recovery-*.bin")
        self.assertEqual(archive.read_bytes(), self.response)
        self.assertFalse(list(self.case.glob("result.*")))

    def test_save_error_retains_response_without_partial_result(self):
        self.step()
        with patch.object(Path, "hardlink_to", side_effect=OSError("publish failed")):
            with self.assertRaisesRegex(RuntimeError, "do not resubmit"):
                self.step("generate")
        archive, = self.case.glob("recovery-*.bin")
        self.assertEqual(json.loads(archive.read_bytes()), self.response)
        self.assertFalse(list(self.case.glob("result.*")))

    def test_resolved_inventory_fields_must_be_nonblank_strings(self):
        module = self.server["sd-modules"][0]
        module["model_name"] = "mod"
        for record, field in [(self.model, "title"), (module, "filename"),
                              (self.lora, "path"), (self.lora, "name")]:
            saved = record[field]
            for invalid in (None, "", "  ", 42, []):
                with self.subTest(field=field, invalid=invalid):
                    record[field] = invalid
                    with self.assertRaises(ValueError):
                        self.step()
            record[field] = saved
        self.assertFalse(self.posts)
        self.assertFalse((self.case / "prepared.json").exists())

    def test_module_disappears_after_review(self):
        self.step()
        self.server["sd-modules"] = [dict(model_name="mod", filename=None)]
        with self.assertRaisesRegex(ValueError, "module filename"):
            self.step("generate")
        self.assertFalse(self.posts)
        self.assertFalse((self.case / "POST.started").exists())

    def test_invalid_api_seeds_use_valid_image_seed(self):
        for seeds in ("12345", [], [1, 2], [-1], [2**32], [True], [0.5], ["42"], None):
            with self.subTest(seeds=seeds):
                result = evidence(self.guide, {"all_seeds": seeds}, [])
                self.assertEqual(result["seed"], 77)
        for seed in (0, 2**32 - 1):
            self.assertEqual(evidence(self.guide, {"all_seeds": [seed]}, [])["seed"], seed)

    def test_invalid_metadata_seed_is_unknown(self):
        for seed in ("4294967296", "-1", "0.5", "23abc", "9" * 5000):
            with self.subTest(seed=seed[:12]):
                text = f"test\nSteps: 4, Seed: {seed}, Size: 256x320"
                with patch("library.forge_neo.images.parameters", return_value=text):
                    self.assertIsNone(evidence(self.guide, {"all_seeds": "12345"}, [])["seed"])

    def test_numeric_inventory_hash_does_not_break_generation(self):
        self.lora["metadata"]["sshs_model_hash"] = 123
        self.step()
        result = self.step("generate")
        self.assertEqual(result["lora_hashes"]["test"], "unknown")
        self.assertEqual(Path(result["image"]).read_bytes(), picture("red"))
        self.assertEqual(result["seed"], 77)
        self.assertEqual(len(self.posts), 1)
