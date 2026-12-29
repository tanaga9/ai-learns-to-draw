"""Offline candidate sheets and chat handoff, using synthetic image bytes."""
import base64
from dataclasses import replace
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from PIL import Image, PngImagePlugin

from library.visual_review.candidates import Candidate, CandidateReview, viewer_html


def sample(colour, size=(400, 100), orientation=1):
    stream = BytesIO()
    info = PngImagePlugin.PngInfo()
    info.add_text("parameters", "private prompt")
    exif = Image.Exif()
    exif[274] = orientation
    Image.new("RGBA", size, colour).save(stream, "PNG", pnginfo=info, exif=exif)
    return stream.getvalue()


def check_browser(test, page, script):
    before, closing, after = page.read_text(encoding="utf-8").rpartition("</script>")
    handler = 'window.addEventListener("error", e=>document.body.dataset.failure=e.message);\n'
    page.write_text(before + handler + script + closing + after, encoding="utf-8")
    run = subprocess.run([os.environ["CHROME_BIN"], "--headless", "--no-first-run",
                          "--disable-background-networking", "--disable-sync", "--window-size=1100,800",
                          f"--user-data-dir={page.parent / 'profile'}", "--virtual-time-budget=3000",
                          "--dump-dom", page.as_uri()], capture_output=True, timeout=30, check=True)
    failure = run.stdout.partition(b'data-failure="')[2].split(b'"')[0]
    test.assertTrue(b'data-test="passed"' in run.stdout, failure or "Candidate viewer browser check failed")


class CandidateTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.page = Path(root.name) / "compare.html"
        self.a = Candidate("A1", sample((4, 19, 90, 80)), model="test", source="private/path")
        self.b = Candidate("B1", sample("red"), seed=0, strength=0.45)
        self.review = CandidateReview([self.a, self.b])
        self.choices = dict(revision=self.review.revision, pair=["A1", "B1"],
                            favorite=["B1"], hold=[], skip=[])

    def test_full_frames_clean_metadata_safe_labels_and_details(self):
        self.review.save(self.page, language="ja", title="A </script> B", pair=["B1", "A1"],
                         details=[("左", 0, 0, 30, 80)])
        html = self.page.read_text(encoding="utf-8")
        self.assertNotIn("private/path", html)
        data = json.loads(html.split('id="data">')[1].split("</script>")[0])
        self.assertEqual(data["title"], "A </script> B")
        self.assertEqual(data["details"], {"左": [0, 0, 30, 80]})
        self.assertEqual(data["pair"], ["B1", "A1"])
        self.assertIsNone(data["rows"][0]["seed"])
        self.assertEqual(data["rows"][1]["seed"], 0)
        for field, size in (("full", (400, 100)), ("thumb", (320, 80))):
            raw = base64.b64decode(data["rows"][0][field].split(",")[1])
            with Image.open(BytesIO(raw)) as image:
                self.assertEqual(image.size, size)
                self.assertNotIn("parameters", image.info)
                self.assertFalse(image.getexif())
                if field == "full":
                    self.assertEqual(image.getpixel((0, 0)), (4, 19, 90, 80))
        with self.assertRaises(FileExistsError):
            self.review.save(self.page)

    def test_no_silent_reassignment(self):
        self.assertEqual(self.review.validate(self.choices), self.choices)
        for change in (dict(hold=["B1"]), dict(pair=["A1", "A1"]), dict(skip=["unknown"]),
                       dict(favorite=["B1", "B1"]), dict(hold=""), dict(approved=True)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.review.validate({**self.choices, **change})
        for items in ([self.b, self.a], [self.a, replace(self.b, raw=sample("blue"))],
                      [self.a, replace(self.b, seed=11)], [replace(self.a, source="another"), self.b]):
            with self.assertRaisesRegex(ValueError, "revision"):
                CandidateReview(items).validate(self.choices)

    @unittest.skipUnless(os.environ.get("CHROME_BIN"), "Set CHROME_BIN to run the browser check")
    def test_frame_switch_and_marks_in_browser(self):
        review = CandidateReview([replace(self.a, model="Ink.ckpt"),
                                  replace(self.b, model="Ink.safetensors"),
                                  Candidate("C1", sample("blue"))])
        review.save(self.page)
        # Exercise the generated page itself in an isolated profile with synthetic stills.
        script = """
        window.addEventListener("load", () => {
          const models = [...$("model").options].map(option => option.textContent);
          if (new Set(models).size !== models.length) throw Error("Ambiguous model names");
          const mark = document.querySelectorAll(".markers")[1].firstElementChild;
          const previous = views[1].firstElementChild.currentSrc;
          $("grid").lastElementChild.querySelector(".thumb").click();
          const next = views[1].firstElementChild;
          if (!mark.disabled || next.currentSrc === previous) throw Error("Stale preview");
          next.addEventListener("load", () => {
            if (next.currentSrc !== rows[2].full) throw Error("Wrong preview");
            mark.click();
            $("mark").value = "favorite";
            $("mark").dispatchEvent(new Event("change"));
            if ($("grid").querySelectorAll(".card:not([hidden])").length !== 1) throw Error("Filter");
            $("share").click();
            const result = JSON.parse($("result").value);
            if (result.pair[1] === "C1" && result.favorite.join() === "C1")
              document.body.dataset.test = "passed";
          });
        });
        """
        check_browser(self, self.page, script)

    @unittest.skipUnless(os.environ.get("CHROME_BIN"), "Set CHROME_BIN to run the browser check")
    def test_paired_seed_filter_switches_both_frames(self):
        review = CandidateReview([replace(item, seed=seed, key=f"{key}-{seed}")
                                  for seed in [0, 3] for key, item in zip("AB", (self.a, self.b))])
        data = review.page_data(title="Pairs", language="en")
        self.page.write_text(viewer_html(dict(data, pairedSeeds=True)))
        check_browser(self, self.page, """
        for(const value of ["3","0"]){
          $("seed").value=value;
          $("seed").dispatchEvent(new Event("change"));
          if(pair.join()!=="A-"+value+",B-"+value)throw Error("Seed pair");
        }
        document.body.dataset.test="passed";
        """)

    def test_invalid_frames_and_ids(self):
        for raw in (sample("red", (200, 100)), sample("red", orientation=6)):
            with self.assertRaises(ValueError):
                CandidateReview([self.a, replace(self.b, raw=raw)]).save(self.page)
        for items in ([self.a], [self.a, self.a], [self.a, replace(self.b, key="../name")],
                      [self.a, replace(self.b, strength=float("nan"))], [self.a, replace(self.b, seed=True)]):
            with self.assertRaises(ValueError):
                CandidateReview(items)
        for options in (dict(pair=["A1", "x"]), dict(details=[("hand", 2, 10, 100, 91)]),
                        dict(details=[("face", 0, 0, 5, 1)] * 2)):
            with self.assertRaises(ValueError):
                self.review.save(self.page, **options)
        self.assertFalse(self.page.exists())
