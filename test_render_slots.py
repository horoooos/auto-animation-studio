"""Readiness in the public calendar must reflect what cloud.run accepts."""
from copy import deepcopy
import unittest

from dashboard import render_slots


class RenderSlotsTests(unittest.TestCase):
    def setUp(self):
        self.day = "2030-01-02"
        self.row = dict(id=self.day+"-0", format="Shorts", title="Тест",
                        script=[" ".join(["слово"] * 42)], reviewed=True,
                        source={"analysis": "Разбор"}, shots=["scene"])

    def states(self, rows):
        return [s["state"] for s in render_slots(dict(day=self.day, items=rows))]

    def test_projected_schedule_preserves_pending_and_input(self):
        rows = [self.row, dict(id=self.day+"-1", title="", pending=True),
                dict(id=self.day+"-2", title="Идея", format="7–10 мин")]
        original = deepcopy(rows)
        got = render_slots(dict(day=self.day, items=rows))
        self.assertEqual([s["state"] for s in got], ["ready","empty","no_script"] + ["empty"]*4)
        self.assertEqual(min(got, key=lambda s:s["time"])["id"], self.day+"-3")
        self.assertEqual(rows, original)

    def test_actual_renderer_gates_and_slot_identity(self):
        for state, change in (
            ("format", dict(format="7–10 мин")), ("invalid", dict(id=self.day+"-1")),
            ("unreviewed", dict(reviewed=False)), ("no_source", dict(source={})),
            ("no_source", dict(source="malformed", reviewed=False)),
            ("length", dict(script=["мало слов"])), ("storyboard", dict(shots=["a","b"])),
            ("invalid", dict(script=[None])),
        ):
            with self.subTest(state=state):
                self.assertEqual(self.states([dict(self.row, **change)])[0], state)

    def test_no_production_status_for_pilots(self):
        self.assertEqual(render_slots(dict(day="2026-12-14", items=[])), [])
