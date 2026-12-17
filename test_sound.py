import unittest
from types import SimpleNamespace

import numpy as np

from sound import RATE, join_speech, phrases, spoken_ru, synthesize_cue


class SpeechTests(unittest.TestCase):
    def test_phrase_boundaries_preserve_short_clauses(self):
        line = "Макс, подожди... Лёд тонет — ты это видишь?!"
        self.assertEqual(list(phrases(spoken_ru(line))), [
            ("Макс, подожди…", .23),
            ("Лёд тонет —", .15),
            ("ты это видишь?", 0),
        ])
        self.assertEqual(line, "Макс, подожди... Лёд тонет — ты это видишь?!")
        self.assertEqual(list(phrases(spoken_ru("Лёд не тонет..."))), [("Лёд не тонет…", 0)])
        self.assertEqual(list(phrases(spoken_ru("Доска — это не вода."))),
                         [("Доска —", .15), ("это не вода.", 0)])

    def test_initials_decimal_and_dialogue_punctuation(self):
        self.assertEqual(
            list(phrases("Д. И. Менделеев. Тут 1.5 литра, верно?")),
            [("Д. И. Менделеев.", .16), ("Тут 1.5 литра, верно?", 0)],
        )
        self.assertEqual(
            list(phrases("«Готов?» — спросил Макс.")),
            [("«Готов?»", .20), ("спросил Макс.", 0)],
        )

    def test_long_cue_splits_without_dropping_words(self):
        line = ("Макс берёт кубик и подносит его к прозрачной стенке резервуара, "
                "Лиза смотрит на верхнюю кромку воды и рисует на ней синюю линию, "
                "после чего они вместе проверяют, где оказался лёд.")
        parts = list(phrases(line))
        self.assertEqual(" ".join(part for part, _ in parts), line)
        self.assertEqual(len(parts), 2)
        self.assertEqual(parts[0][1], .08)
        runon = " ".join(["кубик"] * 52)
        parts = list(phrases(runon))
        self.assertEqual(" ".join(part for part, _ in parts), runon)
        self.assertLessEqual(max(len(part) for part, _ in parts), 190)

    def test_join_matches_requested_gap_preserves_voiced_samples(self):
        first = np.pad(np.array([.01, .4, .21, .002], dtype="float32"), 8000)
        second = np.pad(np.array([.002, -.2, .5], dtype="float32"), 8000)
        out = join_speech([(first, 0), (second, .23)])
        active = np.flatnonzero(np.abs(out) > .0015)
        self.assertEqual(active[4] - active[3] - 1, round(.23 * RATE))
        np.testing.assert_array_equal(out[active], np.r_[first[8000:8004], second[8000:8003]])
        with self.assertRaisesRegex(ValueError, "Silent synthesis"):
            join_speech([(np.zeros(22), 0)])

    def test_synthesis_keeps_question_on_its_own_breath(self):
        calls = []

        class PiperStub:
            def synthesize(self, text, config):
                calls.append((text, config.length_scale))
                yield SimpleNamespace(audio_float_array=np.ones(100, dtype="float32"))

        line = "Макс, это правда? Смотри, ещё один."
        out = synthesize_cue(PiperStub(), line, 1, 0)
        self.assertEqual([text for text, _ in calls], ["Макс, это правда?", "Смотри, ещё один."])
        self.assertGreater(calls[0][1], calls[1][1])
        self.assertEqual(np.count_nonzero(out == 0), round(.20 * RATE))
