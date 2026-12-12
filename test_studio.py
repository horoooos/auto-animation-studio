import sqlite3
import unittest
from unittest.mock import patch

import art
from ideas import plan
from prepare import load


class TestStudio(unittest.TestCase):
    def test_calendar(self):
        db = sqlite3.connect(":memory:")
        for i in range(1, 29):
            day = f"2026-12-{i:02}"
            slots = plan(db, day)
            self.assertEqual(len(slots), 3)
            self.assertEqual(plan(db, day), slots)
        self.assertEqual(db.execute("select count(*) from ideas").fetchone()[0], 84)

    def test_max(self):
        for ep in (1, 2, 3):
            _, _, cover, lines, scenes = load(ep)
            self.assertEqual({w for w, _ in lines}, {0, 1})
            for i, scene in enumerate(dict.fromkeys(scenes)):
                for poster in (False, True):
                    with patch.object(art, "hero", wraps=art.hero) as draw:
                        im = art.frame(
                            ep, i, scene, cover, 1, i, 0, 0.7, lines[i][1], poster, 1
                        )
                        draw.assert_called_once()
                        self.assertEqual(
                            (im.width(), im.height()),
                            (960, 540) if ep == 3 else (540, 960),
                        )
