import unittest
from datetime import datetime, timedelta
from dashboard import START, calendar, build, MSK


class CalendarTests(unittest.TestCase):
    def test_calendar(self):
        titles = set()
        for i in range(64):
            rows = calendar(START + timedelta(days=i))
            self.assertEqual(len(rows), 3)
            self.assertEqual(len(set(x["location"] for x in rows)), 3)
            titles.update(x["title"] for x in rows)
        self.assertEqual(len(titles), 192)
        self.assertFalse(calendar(START + timedelta(days=64)))

    def test_build(self):
        d = build(datetime(2026, 12, 12, 23, tzinfo=MSK))
        self.assertEqual(d["days"][1]["day"], "2026-12-13")
        self.assertEqual(d["days"][0]["items"][2]["time"], "19:00")
