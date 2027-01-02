"""Exercise the public client without a private profile or a GPU."""
import base64
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, PngImagePlugin

from library.forge_neo.client import Client, NoRedirect
from library.forge_neo.images import evidence
from library.forge_neo.comparison import case_prompt, compare
from library.forge_neo.paired import pairs, protect
from library.visual_review.gallery import gallery
from library.forge_neo.workflow import run
from library.project_state import RecordRequest, gate, record, status


def picture(color="white", size=(256, 320), *, seed=77):
    data = io.BytesIO()
    meta = PngImagePlugin.PngInfo()
    meta.add_text("parameters", f'test\nSteps: 4, Seed: {seed}, Lora hashes: "test: abcdef12"')
    Image.new("RGB", size, color).save(data, format="PNG", pnginfo=meta)
    return data.getvalue()


class ForgeFixture(unittest.TestCase):
    endpoint = "img2img"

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
            self.assertEqual(request.full_url, "https://example.invalid/sdapi/v1/" + self.endpoint)
            self.posts.append(json.loads(request.data))
            if self.response is None:
                raise TimeoutError()
            if isinstance(self.response, bytes):
                return io.BytesIO(self.response)
            result = self.response
        return io.BytesIO(json.dumps(result).encode())

    def artwork(self):
        self.case = self.root / "artworks" / "example" / "trial"
        self.case.mkdir(parents=True)
        (self.case / "guide.png").write_bytes(picture())
        self.write_input()
        return self.case.parent

    def approve(self, project, early=False):
        (project / "visual-brief.md").write_text("A tree, front view, daylight.")
        direction = dict(revision=1, scope="global", effect="A tree", parts=[],
                         check="Direction agreed?", reopen_if="View changes.")
        state = dict(version=1, revision=1, goals={"direction": direction}, artifacts={},
                     production=dict(use_3d=False, open_questions=[], early_txt2img=early))
        (project / "project-state.json").write_text(json.dumps(state))
        record(project, RecordRequest(request_id="accept", expected_revision=1, goal="direction",
                                      expected_approval_digest=status(project, "direction")["approval_digest"],
                                      reviewer="human", evidence=[], decision="keep",
                                      observation="Agreed.", reason="Start production."))

    def step(self, action="prepare"):
        return run(self.root, action, self.case)


class InteractiveComparison(ForgeFixture):
    def series(self):
        del self.data["seed"]
        self.write_input()
        for action in ("prepare", "generate"):
            run(self.root, action, self.case, seeds=[77, 82])
        return [self.case / f"seed-{n}" for n in (77, 82)]

    def test_local_viewer_and_checked_reply(self):
        cases = self.series()
        ids = ["left", "right"]
        self.http.reset_mock()
        with patch("library.forge_neo.workflow.read_profile", side_effect=AssertionError):
            out = compare(self.root, cases, viewer="compare.html", language="ja", ids=ids,
                          detail=[["edge", "0", "15", "100", "60"]])
            page = Path(out["viewer"])
            self.assertEqual(page.parent, self.case.parent.resolve() / "scratch")
            html = page.read_text(encoding="utf-8")
            for private in ("a tree", "example.invalid", str(self.root), "seed-77", "style,"):
                self.assertNotIn(private, html)
            data = json.loads(html.split('id="data">')[1].split("</script>")[0])
            row = data["rows"][1]
            self.assertEqual((row["id"], row["model"], row["strength"]), ("right", self.model["title"], .5))
            self.assertEqual((row["seed"], row["requested"]), (77, 82))
            reply = json.dumps(dict(revision=data["revision"], pair=ids, favorite=["right"], hold=[], skip=[]))
            result = compare(self.root, cases, ids=ids, choices=reply)
            self.assertEqual(result["choices"]["favorite"], ["right"])
            self.assertEqual(result["cases"]["right"], "trial/seed-82")
            with self.assertRaisesRegex(ValueError, "revision"):
                compare(self.root, cases[::-1], ids=ids, choices=reply)
            (cases[0] / "result.png").write_bytes(picture("blue"))
            with self.assertRaisesRegex(ValueError, "Result changed"):
                compare(self.root, cases, ids=ids, choices=reply)
        self.http.assert_not_called()

    def test_project_gallery_uses_checked_cases_and_omits_profile_lines(self):
        self.config["loras"][0]["trigger"] = "style,\nprofile-only-trigger"
        self.write_profile()
        self.data["prompt"] = "a tree,\n夕暮れの空"
        cases = self.series()
        (self.case / "input.json").unlink()
        project = self.case.parent
        items = [dict(id=key, case=str(case.relative_to(project))) for key, case in zip("AB", cases)]
        (project / "cleanup-gallery.json").write_text(json.dumps(dict(sets=[dict(stage=1, items=items)])))
        self.http.reset_mock()
        result = gallery(self.root, project)
        html = Path(result["viewer"]).read_text(encoding="utf-8")
        data = json.loads(html.split('id="data">')[1].split("</script>")[0])
        self.assertEqual([r["prompt"] for r in data["sets"][0]["rows"]], [self.data["prompt"]] * 2)
        self.assertNotIn("prompt_start", self.posts[0])
        for secret in ("<lora:", "style,", "profile-only-trigger", "example.invalid", str(self.root), "seed-77"):
            self.assertNotIn(secret, html)
        (cases[0] / "result.png").write_bytes(picture("blue"))
        with self.assertRaisesRegex(ValueError, "Result changed"):
            gallery(self.root, project)
        self.http.assert_not_called()

    def test_legacy_adapter_snapshot_uses_only_matching_case_text(self):
        self.config["loras"][0]["trigger"] = "style\nprivate continuation"
        self.write_profile()
        del self.data["seed"]
        self.write_input()
        run(self.root, "prepare", self.case, seeds=[77])
        folder = self.case / "seed-77"
        path = folder / "prepared.json"
        legacy = json.loads(path.read_text())
        del legacy["prompt_start"]
        path.write_text(json.dumps(legacy, ensure_ascii=False, indent=2, sort_keys=True))
        run(self.root, "generate", self.case, seeds=[77])
        self.assertEqual(case_prompt(self.case.parent, folder, legacy), "a tree")
        self.data["prompt"] = "changed"
        self.write_input()
        self.assertEqual(case_prompt(self.case.parent, folder, legacy), "")
        (self.case / "input.json").unlink()
        self.assertEqual(case_prompt(self.case.parent, folder, legacy), "")

    def test_viewer_requires_matching_guide_evidence_and_safe_destination(self):
        cases = self.series()
        with self.assertRaises(ValueError):
            compare(self.root, cases, viewer="../bad.html")
        with self.assertRaises(ValueError):
            compare(self.root, cases, viewer="a.html", ids=["A"])
        (self.case.parent / "scratch").symlink_to(self.case)
        with self.assertRaisesRegex(ValueError, "Unsafe scratch"):
            compare(self.root, cases, viewer="a.html")
        self.guide.write_bytes(picture("blue"))
        for action in ("prepare", "generate"):
            run(self.root, action, self.case, seeds=[96])
        with self.assertRaisesRegex(ValueError, "one guide"):
            compare(self.root, [cases[0], self.case / "seed-96"], viewer="a.html")
        (cases[0] / "generation.json").unlink()
        with self.assertRaisesRegex(ValueError, "generation report"):
            compare(self.root, cases, viewer="a.html")


class Cleanup(ForgeFixture):
    def test_case_sampling_and_face_restoration(self):
        self.server["face-restorers"] = [{"name": "demo-restorer"}]
        self.server["schedulers"].append({"name": "second"})
        self.data.update(steps=10, scheduler="Second", face_restoration="demo-restorer")
        self.write_input()
        req = self.step()["request"]
        self.assertEqual((req["steps"], req["scheduler"]), (10, "second"))
        self.assertTrue(req["restore_faces"])
        self.assertEqual(req["override_settings"]["face_restoration_model"], "demo-restorer")
        self.server["face-restorers"].clear()
        with self.assertRaisesRegex(ValueError, "inventory match"):
            self.step("generate")
        self.assertEqual(self.posts, [])

    def test_invalid_case_sampling(self):
        for key, value in (("steps", True), ("steps", 151), ("scheduler", ""),
                           ("scheduler", "missing"), ("face_restoration", False)):
            with self.subTest(key=key):
                self.data[key] = value
                self.write_input()
                with self.assertRaises(ValueError):
                    self.step()
                del self.data[key]

    def stencil(self, edge=120):
        self.keys.update(dict.fromkeys(("mask", "inpaint_full_res", "inpainting_fill",
                                        "inpainting_mask_invert", "mask_blur")))
        self.data["mask"] = "mask.png"
        self.write_input()
        path = self.case / "mask.png"
        mask = Image.new("L", (256, 320))
        mask.paste(255, (0, 0, edge, 320))
        mask.save(path)
        return path

    def test_inpaint_stencil_is_reviewed_and_sent_separately(self):
        mask = self.stencil()
        review = self.step()
        self.assertIn("mask_sha256", review)
        self.assertNotIn("mask", review["request"])
        self.assertFalse(self.posts)
        self.step("generate")
        req, = self.posts
        self.assertEqual(base64.b64decode(req["mask"]), mask.read_bytes())
        self.assertEqual(base64.b64decode(req["init_images"][0]), self.guide.read_bytes())
        self.assertFalse(req["inpaint_full_res"])
        self.assertEqual(req["inpainting_mask_invert"], 0)
        self.assertEqual(req["mask_blur"], 0)
        self.assertEqual(req["inpainting_fill"], 1)

    def test_changed_stencil_blocks_submission(self):
        self.stencil()
        self.step()
        self.stencil(123)
        with self.assertRaisesRegex(ValueError, "Request changed"):
            self.step("generate")
        self.assertFalse(self.posts)

    def test_exif_transform_rejected_before_preparation(self):
        mask = self.stencil()
        for path in (self.guide, mask):
            original = path.read_bytes()
            for orientation in (2, 6):
                with self.subTest(file=path.name, orientation=orientation):
                    exif = Image.Exif()
                    exif[274] = orientation
                    with Image.open(io.BytesIO(original)) as image:
                        image.save(path, exif=exif)
                    with self.assertRaisesRegex(ValueError, "orientation"):
                        self.step()
                    self.assertFalse((self.case / "prepared.json").exists())
            path.write_bytes(original)
        self.http.assert_not_called()

    def test_normal_exif_and_recheck_before_submission(self):
        mask = self.stencil()
        for path in (self.guide, mask):
            exif = Image.Exif()
            exif[274] = 1
            with Image.open(io.BytesIO(path.read_bytes())) as image:
                image.save(path, exif=exif)
        self.step()
        self.http.reset_mock()
        exif[274] = 6
        with Image.open(io.BytesIO(mask.read_bytes())) as image:
            image.save(mask, exif=exif)
        with self.assertRaisesRegex(ValueError, "orientation"):
            self.step("generate")
        self.http.assert_not_called()
        self.assertFalse((self.case / "POST.started").exists())

    def batch(self, name, seeds, edge=120, *, embedded=None):
        self.case = self.case.parent / name
        self.case.mkdir()
        (self.case / "guide.png").write_bytes(picture())
        self.data = dict(guide="guide.png", prompt=name, negative_prompt="")
        self.stencil(edge)
        run(self.root, "prepare", self.case, seeds=seeds)

        def submit(request):
            seed = request["seed"]
            raw = picture("red", seed=seed if embedded is None else embedded)
            return json.dumps({"images": [base64.b64encode(raw).decode()],
                               "info": {"all_seeds": [seed]}}).encode()

        with patch.object(Client, "submit", side_effect=submit):
            run(self.root, "generate", self.case, seeds=seeds)
        return [self.case / f"seed-{s}" for s in seeds]

    def test_seed_conflict_keeps_both_sources_and_stops_comparison(self):
        left = self.batch("left", [9], embedded=77)
        right = self.batch("right", [9])
        report = json.loads((left[0] / "generation.json").read_text())
        self.assertEqual((report["api_seed"], report["image_seed"]), (9, 77))
        self.assertIsNone(report["seed"])
        self.assertEqual((left[0] / "result.png").read_bytes(), picture("red", seed=77))
        self.http.reset_mock()
        with self.assertRaisesRegex(ValueError, "Conflicting seed"):
            compare(self.root, left + right, sheet=True)
        with self.assertRaisesRegex(ValueError, "Conflicting seed"):
            pairs(self.root, left, right, "bad.html")
        self.assertFalse((left[0] / "comparison.png").exists())
        self.assertFalse((self.case.parent / "scratch/bad.html").exists())
        restored = protect(self.root, left[0])
        self.assertEqual((restored["protected_drift"], restored["editable_drift"]), (0, 0))
        self.http.assert_not_called()

    def test_conflicting_embedded_settings_preserve_result_but_block_comparison(self):
        left = self.batch("left", [9], embedded="77, Seed: 9")
        right = self.batch("right", [9])
        report = json.loads((left[0] / "generation.json").read_text())
        self.assertEqual(report["conflicting_keys"], ["Seed"])
        self.assertEqual(report["api_seed"], 9)
        self.assertIsNone(report["image_seed"])
        self.assertIsNone(report["seed"])
        self.assertTrue((left[0] / "result.png").exists())
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            compare(self.root, left + right)
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            pairs(self.root, left, right, "bad.html")
        self.assertEqual(protect(self.root, left[0])["protected_drift"], 0)

    def test_legacy_seed_rechecked_against_saved_image(self):
        left = self.batch("left", [9], embedded=77)
        right = self.batch("right", [9])
        path = left[0] / "generation.json"
        report = json.loads(path.read_text())
        legacy = {k: report[k] for k in ("review_sha256", "image_sha256", "lora_hashes")}
        path.write_text(json.dumps(dict(legacy, seed=9)))
        with self.assertRaisesRegex(ValueError, "Conflicting seed"):
            pairs(self.root, left, right, "bad.html")
        path.write_text(json.dumps(dict(legacy, seed=None)))
        with self.assertRaisesRegex(ValueError, "Explicit and returned seeds"):
            pairs(self.root, left, right, "unknown.html")

    def test_paired_verified_seeds_restore_both_sides_offline(self):
        left = self.batch("left", [0, 9])
        right = self.batch("right", [9, 0])
        self.http.reset_mock()
        report = pairs(self.root, left, right, "paired.html")
        self.assertEqual(report["changed_fields"], ["prompt"])
        self.assertEqual([p["seed"] for p in report["pairs"]], [0, 9])
        self.assertEqual(report["pairs"][0]["right"]["case"], "right/seed-0")
        self.assertEqual(report["pairs"][1]["left"]["protected_drift"], 0)
        page = Path(report["viewer"]).read_text()
        self.assertIn('"pairedSeeds":true', page)
        self.assertNotIn("sdapi/v1", page)
        marks = dict(revision=report["revision"], pair=["A-0", "B-0"], favorite=["B-9"],
                     hold=[], skip=[])
        reply = pairs(self.root, left, right, choices=json.dumps(marks))
        self.assertEqual(reply["choices"], marks)
        with self.assertRaises(FileExistsError):
            pairs(self.root, left, right, "paired.html")
        self.assertGreater(protect(self.root, left[0])["raw_drift"], 0)
        with Image.open(left[0] / "restored/protected.png") as result:
            self.assertEqual(result.getpixel((0, 0)), (255, 0, 0, 255))
            self.assertEqual(result.getpixel((120, 0)), (255, 255, 255, 255))
        self.http.assert_not_called()

    def test_paired_review_rejects_drift_or_missing_seeds(self):
        a = self.batch("first", [2, 4])
        b = self.batch("second", [2, 5])
        c = self.batch("third", [2], edge=122)
        with self.assertRaisesRegex(ValueError, "Unpaired"):
            pairs(self.root, a, b, "bad.html")
        with self.assertRaisesRegex(ValueError, "mask"):
            pairs(self.root, a[:1], c, "bad.html")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            pairs(self.root, [a[0], b[0]], [a[1], b[1]], "bad.html")
        with self.assertRaisesRegex(ValueError, "vary only"):
            pairs(self.root, [a[0], b[1]], [a[1], b[0]], "bad.html")
        (a[0].parent / "mask.png").write_bytes(b"replaced")
        with self.assertRaisesRegex(ValueError, "changed"):
            protect(self.root, a[0])
        self.assertFalse((a[0] / "restored").exists())

    def test_protect_preserves_original_and_checks_guide(self):
        self.stencil()
        self.step()
        self.step("generate")
        self.guide.write_bytes(picture("blue"))
        with self.assertRaisesRegex(ValueError, "changed"):
            protect(self.root, self.case)
        self.assertEqual((self.case / "result.png").read_bytes(), picture("red"))

    def test_invalid_stencils_do_not_connect(self):
        mask = self.stencil()
        for mode, size, fill in [("L", (32, 32), 0), ("RGB", (256, 320), "white"),
                                 ("L", (256, 320), 0), ("L", (256, 320), 255),
                                 ("L", (256, 320), 127)]:
            Image.new(mode, size, fill).save(mask)
            with self.assertRaisesRegex(ValueError, "Mask"):
                self.step()
        self.data["mask"] = "../mask.png"
        self.write_input()
        with self.assertRaisesRegex(ValueError, "mask filename"):
            self.step()
        self.http.assert_not_called()

    def test_server_without_mask_support_fails_closed(self):
        self.stencil()
        del self.keys["mask"]
        with self.assertRaisesRegex(ValueError, "Unsupported img2img fields"):
            self.step()
        self.assertFalse(self.posts)

    def test_artwork_requires_current_agreement_before_connection(self):
        project = self.artwork()
        for mode in ("img2img", "txt2img"):
            if mode == "txt2img":
                data = dict(width=256, height=320, prompt="a tree", negative_prompt="", seed=-1)
                (self.case / "input.json").write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "unreadable_manifest"):
                run(self.root, "prepare", self.case, mode=mode)
        self.http.assert_not_called()
        self.write_input()
        self.approve(project)
        self.assertEqual(self.step()["approvals"]["case"]["direction"], 2)
        self.http.reset_mock()
        (project / "visual-brief.md").write_text("A tree under moonlight.")
        with self.assertRaisesRegex(ValueError, "approval_required"):
            self.step("generate")
        self.http.assert_not_called()
        self.assertFalse((self.case / "POST.started").exists())

    def test_study_cannot_bypass_approval_of_an_artwork_guide(self):
        study = self.case
        project = self.artwork()
        self.case = study
        self.data["guide"] = str(project / "trial" / "guide.png")
        self.write_input()
        with self.assertRaisesRegex(ValueError, "unreadable_manifest"):
            self.step()
        self.http.assert_not_called()
        self.approve(project)
        self.step()
        (project / "visual-brief.md").write_text("A different scene.")
        with self.assertRaisesRegex(ValueError, "approval_required"):
            self.step("generate")
        self.assertFalse(self.posts)

    def test_recheck_between_artwork_seeds(self):
        project = self.artwork()
        self.approve(project)
        del self.data["seed"]
        self.write_input()
        run(self.root, "prepare", self.case, seeds=[4, 5])

        def revise_after_first(request, timeout):
            response = self.handle(request, timeout)
            if self.posts:
                (project / "visual-brief.md").write_text("Different scene")
            return response

        self.http.side_effect = revise_after_first
        with self.assertRaisesRegex(ValueError, "approval_required"):
            run(self.root, "generate", self.case, seeds=[4, 5])
        self.assertEqual(len(self.posts), 1)
        self.assertFalse((self.case / "seed-5/POST.started").exists())

    def test_guided_series_preserves_the_same_guide(self):
        del self.data["seed"]
        self.write_input()
        seeds = [0, 2**32 - 1]
        run(self.root, "prepare", self.case, seeds=seeds)
        run(self.root, "generate", self.case, seeds=seeds)
        self.assertEqual([p["seed"] for p in self.posts], seeds)
        for post in self.posts:
            guide, = post["init_images"]
            self.assertEqual(base64.b64decode(guide), self.guide.read_bytes())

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
            with patch("library.forge_neo.images.parameters", return_value=""):
                result = evidence(self.guide, {"all_seeds": [seed]}, [])
                self.assertEqual(result["seed"], seed)
                self.assertIsNone(result["image_seed"])
            self.assertIsNone(evidence(self.guide, {"all_seeds": [seed]}, [])["seed"])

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


class Comparison(ForgeFixture):
    endpoint = "txt2img"

    def setUp(self):
        super().setUp()
        self.data = dict(prompt="a tree", negative_prompt="fog", width=256, height=320, seed=77)
        self.write_input()
        names = self.keys.keys() - {"init_images", "include_init_images", "resize_mode", "denoising_strength"}
        self.txt = dict.fromkeys(names | {"enable_hr", "styles", "alwayson_scripts", "disable_extra_networks"})
        api = self.server["openapi.json"]
        api["paths"]["/sdapi/v1/txt2img"] = {"post": {"requestBody": {"content": {
            "application/json": {"schema": {"$ref": "#/components/schemas/TextRequest"}}}}}}
        api["components"]["schemas"]["TextRequest"] = {"properties": self.txt}

    def text(self, action="prepare", **kwargs):
        return run(self.root, action, self.case, mode="txt2img", **kwargs)

    def new_text_case(self, name):
        self.case = self.case.parent / name
        self.case.mkdir()
        self.write_input()

    def test_first_early_timeout_blocks_other_cases_until_reconciliation(self):
        project = self.artwork()
        self.approve(project, early=True)
        self.text(early=True)
        first = self.case
        self.new_text_case("queued")
        self.text(early=True)
        queued = self.case
        self.case = first
        response, self.response = self.response, None
        with self.assertRaisesRegex(RuntimeError, "Submission attempted"):
            self.text("generate", early=True)
        self.assertTrue((first / "POST.started").exists())
        self.http.reset_mock()
        self.case = queued
        with self.assertRaisesRegex(ValueError, "blocked_attempt"):
            self.text("generate", early=True)
        self.new_text_case("fresh")
        with self.assertRaisesRegex(ValueError, "blocked_attempt"):
            self.text(early=True)
        self.http.assert_not_called()
        self.assertEqual(len(self.posts), 1)
        # The lead has verified failure and archived the reservation in the original case.
        (project / ".early-txt2img/pending").rename(first / "reconciled")
        self.response = response
        del self.data["seed"]
        self.write_input()
        self.text(early=True, seeds=[4, 5])
        self.text("generate", early=True, seeds=[4, 5])
        self.assertEqual(len(self.posts), 3)
        gate(project, "early-txt2img")

    def test_early_result_and_copies_cannot_be_cleanup_guides(self):
        study = self.case
        project = self.artwork()
        self.approve(project, early=True)
        self.text(early=True)
        asset = self.text("generate", early=True)["artifact"]
        original = project / asset["path"]
        copy = project / "copy.png"
        copy.write_bytes(original.read_bytes())
        self.http.reset_mock()

        def blocked(case, path):
            (case / "input.json").write_text(json.dumps(dict(
                guide=str(path), prompt="cleanup", negative_prompt="", seed=20)))
            with self.assertRaisesRegex(ValueError, "00a"):
                run(self.root, "prepare", case)
            self.http.assert_not_called()

        blocked(study, original)
        blocked(study, copy)
        # A registered non-Forge original and a derivative with distinct bytes.
        other = project / "other.png"
        other.write_bytes(picture("blue"))
        derivative = project / "derived.png"
        derivative.write_bytes(picture("green"))
        manifest = project / "project-state.json"
        data = json.loads(manifest.read_text())
        for path, inputs, operation in [(other, {}, "early-txt2img"), (derivative, {"other": 1}, "crop")]:
            data["artifacts"][path.stem] = dict(asset, path=path.name, inputs=inputs,
                operation=operation, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        manifest.write_text(json.dumps(data))
        copy.write_bytes(other.read_bytes())
        blocked(study, copy)
        blocked(study, derivative)
        other.write_bytes(picture("pink"))
        blocked(study, other)
        self.new_text_case("cleanup")
        blocked(self.case, copy)
        (self.case / "input.json").write_text(json.dumps(dict(
            guide="../trial/guide.png", prompt="cleanup", negative_prompt="", seed=20)))
        self.step()
        # Register the previously unclassified guide after preparation.
        raw = (project / "trial/guide.png").read_bytes()
        data["artifacts"]["late"] = dict(asset, path="trial/guide.png",
                                         sha256=hashlib.sha256(raw).hexdigest())
        manifest.write_text(json.dumps(data))
        self.http.reset_mock()
        with self.assertRaisesRegex(ValueError, "invalid_guide"):
            self.step("generate")
        self.http.assert_not_called()

    def test_early_reservation_blocks_during_post_and_on_bad_response(self):
        project = self.artwork()
        self.approve(project, early=True)
        self.text(early=True)
        self.response = b"invalid JSON"
        reserved = []

        def during_request(request, timeout):
            if not isinstance(request, str):
                reserved.append((project / ".early-txt2img/pending").read_text())
            return self.handle(request, timeout)

        self.http.side_effect = during_request
        with self.assertRaisesRegex(RuntimeError, "Result validation"):
            self.text("generate", early=True)
        self.assertEqual(reserved, ["trial"])
        self.new_text_case("next")
        with self.assertRaisesRegex(ValueError, "blocked_attempt"):
            self.text(early=True)
        self.assertEqual(len(self.posts), 1)

    def test_early_receipts_cannot_follow_directory_link(self):
        project = self.artwork()
        self.approve(project, early=True)
        (project / ".early-txt2img").symlink_to(self.case)
        with self.assertRaisesRegex(ValueError, "unsafe_path"):
            self.text(early=True)
        self.http.assert_not_called()

    def test_text_only_is_explicit_and_has_no_guide_fields(self):
        self.guide.unlink()
        with self.assertRaises(ValueError):
            self.step()
        self.http.assert_not_called()
        self.text("probe")
        review = self.text()
        self.assertNotIn("guide", review)
        self.assertFalse(self.posts)
        self.text("generate")
        req, = self.posts
        self.assertEqual(req, review["request"])
        self.assertEqual(set(req), set(self.txt))
        self.assertFalse(req["enable_hr"] or req["alwayson_scripts"] or req["styles"])
        self.assertFalse(req["disable_extra_networks"])
        self.assertEqual(req["prompt"], "<lora:test:0.4>, style,\na tree\n")
        self.assertTrue((self.case / "generation.json").is_file())

    def test_early_requires_approved_artwork_and_binds_generation_purpose(self):
        with self.assertRaisesRegex(ValueError, "artwork project"):
            self.text(early=True)
        project = self.artwork()
        self.approve(project)
        with self.assertRaisesRegex(ValueError, "wrong_route"):
            self.text(early=True)
        with self.assertRaisesRegex(ValueError, "only for txt2img"):
            run(self.root, "prepare", self.case, early=True)
        self.http.assert_not_called()
        self.approve(project, early=True)
        review = self.text(early=True)
        self.assertEqual(review["approvals"]["case"]["stage"], "early-txt2img")
        with self.assertRaisesRegex(ValueError, "Request changed"):
            self.text("generate")
        self.assertFalse(self.posts)
        generated = self.text("generate", early=True)
        self.assertEqual(self.posts, [review["request"]])
        self.assertNotIn("init_images", self.posts[0])
        asset = generated["artifact"]
        self.assertEqual(asset["operation"], "early-txt2img")
        self.assertEqual(asset["settings"]["approvals"], review["approvals"]["case"])
        self.assertEqual(asset["path"], "trial/result.png")
        self.assertEqual(asset["sha256"], generated["image_sha256"])
        self.assertEqual(json.loads((self.case / "generation.json").read_text())["artifact"], asset)
        self.new_text_case("queued")
        self.text(early=True)

        # The returned fragment is sufficient for the lead to register the original.
        manifest = project / "project-state.json"
        data = json.loads(manifest.read_text())
        data["artifacts"]["option"] = asset
        data["goals"]["early-txt2img"] = dict(revision=1, scope="global", parts=["option"],
                                               effect="Original", check="Pose?", reopen_if="New version")
        data["revision"] += 1
        manifest.write_text(json.dumps(data))
        for role in ("agent", "human"):
            info = status(project, "early-txt2img")
            record(project, RecordRequest(
                request_id=role, expected_revision=info["revision"], goal="early-txt2img",
                expected_approval_digest=info["approval_digest"], reviewer=role, evidence=["option"],
                decision="keep", early=dict(route="redraw", change="Hand", preserve="Gaze"),
                observation="Selected for repair", reason="Correct the grip"))
        result = gate(project, "early-redraw")
        self.assertEqual(result["approvals"]["sha256"], generated["image_sha256"])
        self.http.reset_mock()
        with self.assertRaisesRegex(ValueError, "generation_closed"):
            self.text("generate", early=True)
        self.http.assert_not_called()
        self.assertEqual(len(self.posts), 1)

    def test_comparison_cannot_be_replayed_as_early_production(self):
        project = self.artwork()
        self.approve(project, early=True)
        self.text()
        with self.assertRaisesRegex(ValueError, "Request changed"):
            self.text("generate", early=True)
        self.assertFalse(self.posts)

    def test_text_face_restoration_is_opt_in(self):
        self.assertFalse(self.text()["request"]["restore_faces"])
        self.server["face-restorers"] = [{"name": "demo-restorer"}]
        self.data["face_restoration"] = "demo-restorer"
        self.new_text_case("restored")
        req = self.text()["request"]
        self.assertTrue(req["restore_faces"])
        self.assertEqual(req["override_settings"]["face_restoration_model"], "demo-restorer")

    def test_bad_text_cases_do_not_connect(self):
        for changes in (dict(strength=.4), dict(guide="guide.png"), dict(width=257),
                        dict(height=0), dict(width=2056), dict(width=True),
                        dict(prompt="<LoRA:test:1>"), dict(init_images=[]),
                        dict(face_restoration=False), dict(face_restoration=" ")):
            (self.case / "input.json").write_text(json.dumps({**self.data, **changes}))
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.text()
        self.http.assert_not_called()

    def test_missing_text_endpoint_and_fields_never_fall_back(self):
        del self.txt["enable_hr"]
        with self.assertRaisesRegex(ValueError, "Unsupported txt2img"):
            self.text()
        del self.server["openapi.json"]["paths"]["/sdapi/v1/txt2img"]
        with self.assertRaisesRegex(ValueError, "Missing txt2img"):
            self.text()
        self.assertFalse(self.posts)

    def test_mode_is_bound_to_review(self):
        self.text()
        del self.data["width"], self.data["height"]
        self.data["guide"] = "guide.png"
        self.write_input()
        with self.assertRaisesRegex(ValueError, "Request changed"):
            self.step("generate")
        self.assertFalse(self.posts)

    def test_exclusions_keep_other_adapters_and_remove_trigger_lines(self):
        self.config["loras"][0]["role"] = "style"
        self.config["loras"].append(dict(name="other", weight=1, trigger="tilt", role="pose"))
        self.server["loras"].append(dict(name="other", path="other.safetensors"))
        self.write_profile()
        r = self.text(exclude_roles=["pose"])
        self.assertEqual(r["request"]["prompt"], "<lora:test:0.4>, style,\na tree\n")
        self.assertEqual([x["name"] for x in r["stack"]["loras"]], ["test"])
        self.assertEqual(r["stack"]["loras"][0]["role"], "style")
        with self.assertRaisesRegex(ValueError, "Request changed"):
            self.text("generate")
        self.assertFalse(self.posts)
        self.text("generate", exclude_roles=["pose"])
        self.assertEqual(len(self.posts), 1)

    def test_unlabelled_or_unknown_role_cannot_silently_filter(self):
        for role in (None, "", "style", 4):
            if role is not None:
                self.config["loras"][0]["role"] = role
                self.write_profile()
            with self.subTest(role=role), self.assertRaises(ValueError):
                self.text(exclude_roles=["custom"])
        self.http.assert_not_called()
        self.config["loras"][0]["role"] = "custom"
        self.write_profile()
        r = self.text(exclude_roles=["custom"])
        self.assertTrue(r["request"]["disable_extra_networks"])
        self.assertEqual(r["request"]["prompt"], "a tree\n")

    def test_multi_seed_diffs_and_unedited_sheet(self):
        del self.data["seed"]
        self.write_input()
        seeds = [77, 82]
        self.text(seeds=seeds)
        children = [self.case / f"seed-{n}" for n in seeds]
        self.assertFalse(self.posts)
        with patch("library.forge_neo.workflow.read_profile", side_effect=AssertionError):
            delta = compare(self.root, children)["cases"][1]
        self.assertEqual(delta["differences"], {"seed": seeds})
        self.assertIsNone(delta["returned_seed"])
        self.assertEqual(delta["seed_status"], "unknown")
        self.text("generate", seeds=seeds)
        self.assertEqual([p["seed"] for p in self.posts], seeds)
        result = compare(self.root, children, sheet=True)
        # This server deliberately reports 77 in the image even for the request for 82.
        self.assertEqual(result["cases"][1]["returned_seed"], 77)
        self.assertEqual([r["seed_status"] for r in result["cases"]], ["match", "mismatch"])
        with Image.open(result["sheet"]) as sheet:
            self.assertEqual(sheet.getpixel((45, 140)), (255, 0, 0))
            self.assertEqual(sheet.getpixel((310, 140)), (255, 0, 0))
            self.assertNotIn("parameters", sheet.info)
        with self.assertRaises(FileExistsError):
            compare(self.root, children, sheet=True)
        with self.assertRaisesRegex(ValueError, "already attempted"):
            self.text("generate", seeds=seeds)
        self.assertEqual(len(self.posts), 2)

    def test_sheet_rejects_replaced_image_and_comparison_rejects_edited_request(self):
        del self.data["seed"]
        self.write_input()
        seeds = [77, 82]
        self.text(seeds=seeds)
        self.text("generate", seeds=seeds)
        cases = [self.case / f"seed-{s}" for s in seeds]
        (cases[0] / "result.png").write_bytes(picture("blue"))
        with self.assertRaisesRegex(ValueError, "Result changed"):
            compare(self.root, cases, sheet=True)
        self.assertFalse((cases[0] / "comparison.png").exists())
        path = cases[1] / "prepared.json"
        edited = json.loads(path.read_text())
        edited["request"]["prompt"] = "different prompt"
        path.write_text(json.dumps(edited))
        with self.assertRaisesRegex(ValueError, "Prepared request changed"):
            compare(self.root, cases)

    def test_older_result_without_report_keeps_seed_unknown(self):
        del self.data["seed"]
        self.write_input()
        self.text(seeds=[77, 82])
        cases = [self.case / f"seed-{s}" for s in (77, 82)]
        for case in cases:
            (case / "result.png").write_bytes(picture())
        result = compare(self.root, cases, sheet=True)
        self.assertTrue(Path(result["sheet"]).is_file())
        for row in result["cases"]:
            self.assertEqual(row["seed_status"], "unknown")
            self.assertIsNone(row["returned_seed"])

    def test_comparison_allows_different_sizes_only_without_sheet(self):
        self.data["seed"] = -1
        self.write_input()
        self.text()
        self.text("generate")
        other = self.case.parent / "landscape"
        other.mkdir()
        (other / "input.json").write_text(json.dumps({**self.data, "width": 512}))
        run(self.root, "prepare", other, mode="txt2img")
        cases = [self.case, other]
        first, second = compare(self.root, cases)["cases"]
        self.assertEqual(first["seed_status"], "random")
        self.assertEqual(second["differences"], {"width": [256, 512]})
        with self.assertRaisesRegex(ValueError, "equal frame sizes"):
            compare(self.root, cases, sheet=True)
        self.assertFalse((self.case / "comparison.png").exists())

    def test_one_changed_snapshot_stops_entire_series(self):
        del self.data["seed"]
        self.write_input()
        self.text(seeds=[8, 9])
        (self.case / "seed-9/prepared.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "Request changed"):
            self.text("generate", seeds=[8, 9])
        self.assertFalse(self.posts)

    def test_series_stops_on_uncertain_submission(self):
        del self.data["seed"]
        self.write_input()
        for seeds in ([], [2, 2], [-1], [True], [2**32]):
            with self.assertRaises(ValueError):
                self.text(seeds=seeds)
        self.http.assert_not_called()
        self.text(seeds=[8, 9])
        self.response = None
        with self.assertRaises(RuntimeError):
            self.text("generate", seeds=[8, 9])
        self.assertTrue((self.case / "seed-8/POST.started").exists())
        self.assertFalse((self.case / "seed-9/POST.started").exists())
        self.assertEqual(len(self.posts), 1)

    def test_text_and_guide_comparison_records_both_prompts(self):
        self.text()
        other = self.case.parent / "guided"
        other.mkdir()
        data = dict(guide="../trial/guide.png", seed=77, prompt="a pine", negative_prompt="")
        (other / "input.json").write_text(json.dumps(data))
        run(self.root, "prepare", other)
        changes = compare(self.root, [self.case, other])["cases"][1]["differences"]
        self.assertTrue({"prompt", "negative_prompt", "endpoint", "guide_sha256",
                         "denoising_strength"} <= changes.keys())
        self.assertNotIn("seed", changes)
        self.assertNotIn("stack", changes)
        with self.assertRaisesRegex(ValueError, "one project"):
            compare(self.root, [self.case, self.root / "studies/other/case"])
        self.assertFalse(self.posts)
