import json
import subprocess
import sys
import unittest

from library.workflow.route import Brief, recommend


class RouteTests(unittest.TestCase):
    brief = dict(task="new", refined_anime=True, framing="open", spatial="resolved",
                 required_3d=False, independent=False, text_trial="undecided", delivery="raster",
                 required_guides=[], fixed=["eyes", "coat"], flexible=["light"],
                 precedents=["Earlier trial lost the gaze."])

    def advice(self, **updates):
        return recommend(Brief(**(self.brief | updates)))

    def test_offer_is_not_permission(self):
        for status in ("undecided", "permitted"):
            result = self.advice(text_trial=status)
            self.assertEqual(result["route"], "offer-00a")
            self.assertFalse(result["approval"])
            self.assertEqual(result["external_requests"], 0)
            self.assertEqual(result["constraints"]["precedents"], self.brief["precedents"])
            self.assertIn("08", result["fallback"])

    def test_ordinary_route(self):
        for change in (dict(independent=True), dict(refined_anime=False), dict(framing="fixed"),
                       dict(framing="guided"), dict(task="recompose"), dict(text_trial="declined"),
                       dict(required_guides=["identity", "costume"]), dict(required_guides=["pose"]),
                       dict(text_trial="unavailable")):
            with self.subTest(change=change):
                self.assertEqual(self.advice(**change)["route"], "layout-2d")

    def test_space_takes_precedence_even_for_local_changes(self):
        self.assertEqual(self.advice(task="local-edit", framing="fixed")["route"], "redraw")
        for change in (dict(required_3d=True), dict(spatial="detail"), dict(spatial="scene")):
            result = self.advice(task="local-edit", **change)
            self.assertEqual(result["route"], "layout-3d")
            self.assertIn("connected" if change.get("spatial") == "scene" else "smallest", result["next_step"])

    def test_editable_output_needs_further_work(self):
        for delivery, term in [("vector", "Rebuild"), ("editable", "controls")]:
            self.assertIn(term, " ".join(self.advice(delivery=delivery)["reasons"]))

    def test_cli_rejects_missing_or_mistyped_constraints(self):
        for data in ({}, self.brief | dict(independent="false"), self.brief | dict(approval=True), self.brief):
            run = subprocess.run([sys.executable, "-B", "-m", "library.workflow.route"],
                                 input=json.dumps(data), capture_output=True, text=True)
            if data == self.brief:
                self.assertEqual(json.loads(run.stdout), self.advice())
            else:
                self.assertNotEqual(run.returncode, 0)
                self.assertFalse(run.stdout)
