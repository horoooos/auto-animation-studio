import unittest
from datetime import datetime, timedelta

from dashboard import MSK, START, build, calendar


class CalendarTests(unittest.TestCase):
    def test_calendar(self):
        titles = set()
        for i in range(64):
            rows = calendar(START + timedelta(days=i))
            self.assertEqual(len(rows), 3)
            self.assertEqual(len({x["location"] for x in rows}), 3)
            titles.update(x["title"] for x in rows)
        self.assertEqual(len(titles), 192)
        self.assertFalse(calendar(START + timedelta(days=64)))

    def test_build(self):
        d = build(datetime(2026, 12, 12, 23, tzinfo=MSK))
        self.assertEqual(d["days"][1]["day"], "2026-12-13")
        self.assertEqual(d["days"][0]["items"][2]["time"], "19:00")

    def test_channel(self):
        from dashboard import CHANNEL, parse_feed

        xml = f"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">
        <yt:channelId>{CHANNEL[2:]}</yt:channelId>
        <entry><yt:channelId>{CHANNEL}</yt:channelId><yt:videoId>0123456789A</yt:videoId>
        <title>Тест</title><published>2026-12-12T22:00:00+00:00</published></entry></feed>"""
        self.assertEqual(parse_feed(xml)[0]["date"], "2026-12-13T01:00:00+03:00")
        self.assertEqual(parse_feed(xml.replace("0123456789A", "bad")), [])
        with self.assertRaises(ValueError):
            parse_feed(xml.replace(CHANNEL[2:], "wrong"))
