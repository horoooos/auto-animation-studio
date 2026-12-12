import unittest

from editor import edition, tag_cost


class CalendarTests(unittest.TestCase):
    def test_calendar(self):
        day = edition(
            "2027-12-31",
            [
                {
                    "name": "Channel",
                    "channel": "id",
                    "seen": 1,
                    "hits": [("космос", "0123456789A")],
                }
            ],
            [],
        )
        self.assertEqual(len(day["items"]), 3)
        self.assertEqual(day["items"][0]["topic"], "космос")
        self.assertEqual(day["items"][0]["source"]["video"], "0123456789A")
        for row in day["items"]:
            self.assertLessEqual(tag_cost(row["tags"]), 500)
            self.assertEqual(len(row["tags"]), len(set(row["tags"])))
            self.assertGreater(tag_cost(row["tags"]), 460)
        self.assertEqual(day["items"][2]["time"], "19:00")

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
