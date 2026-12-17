import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

import sound


class ShortTTSTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def format(self, value):
        (self.folder/"info.json").write_text(json.dumps({"format": value}), encoding="utf-8")

    def test_piper_default_requires_no_new_backend_or_metadata(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(sound.short_tts_backend(self.folder), "piper")

    def test_scope_and_explicit_rejection(self):
        with patch.dict(os.environ, {"STUDIO_SHORT_TTS": "tiny-voca-ru"}, clear=True):
            with self.assertRaises(FileNotFoundError):
                sound.short_tts_backend(self.folder)
            self.format("Shorts")
            self.assertEqual(sound.short_tts_backend(self.folder), "tiny-voca-ru")
            self.assertEqual(sound.short_tts_backend(self.folder, archive=True), "piper")
            self.format("7–10 мин")
            self.assertEqual(sound.short_tts_backend(self.folder), "piper")
            self.format("invalid")
            with self.assertRaisesRegex(ValueError, "Unknown format"):
                sound.short_tts_backend(self.folder)
        with patch.dict(os.environ, {"STUDIO_SHORT_TTS": "invalid"}, clear=True):
            with self.assertRaisesRegex(ValueError, "STUDIO_SHORT_TTS"):
                sound.short_tts_backend(self.folder)

    def test_checks_artifact_checksum_not_only_length(self):
        expected = b"voice"
        checksums = {"model.onnx": (len(expected), hashlib.sha256(expected).hexdigest())}
        with patch.object(sound, "TINY_VOCA_FILES", checksums):
            with self.assertRaisesRegex(ValueError, "unavailable"):
                sound.check_tiny_voca_files(self.folder)
            (self.folder/"model.onnx").write_bytes(b"noise")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                sound.check_tiny_voca_files(self.folder)
            (self.folder/"model.onnx").write_bytes(expected)
            sound.check_tiny_voca_files(self.folder)

    def test_failed_tiny_load_never_falls_back_to_piper(self):
        self.format("Shorts")
        with patch.dict(os.environ, {"STUDIO_SHORT_TTS": "tiny-voca-ru"}, clear=True), \
             patch("sound.load_tiny_voca", side_effect=ValueError("test hash rejection")), \
             patch("piper_tts.PiperVoice.load") as piper:
            with self.assertRaisesRegex(ValueError, "hash rejection"):
                sound.speaker([(0,"Проверка голосовой дорожки.")], self.folder, 1.025, 0)
            piper.assert_not_called()
            self.assertEqual(list(self.folder.glob("line-*.npy")), [])

    def test_pronunciation_hints_only_touch_audio_and_roles_are_distinct(self):
        script = "Я потянулся к двери. Ли́за, я снял чемодан первым."
        self.assertEqual(sound.tiny_voice_text(script), "Я потян+улся к дв+ери. Л+иза, я снял чемод+ан п+ервым.")
        self.format("Shorts")
        lines = [(0,script),(2,"Держу дверь.")]
        tiny=SimpleNamespace()
        with patch.dict(os.environ, {"STUDIO_SHORT_TTS": "tiny-voca-ru"}, clear=True), \
             patch("sound.load_tiny_voca",return_value=tiny), \
             patch("sound.synthesize_tiny_cue",return_value=np.array([.2,-.4], np.float32)) as synth:
            sound.speaker(lines,self.folder,1.025,0)
            sound.speaker(lines,self.folder,1.025,2)
            self.assertEqual(synth.call_args_list[0].args, (tiny,script,0,0))
            self.assertEqual(synth.call_args_list[1].args,(tiny,"Держу дверь.",1,2))
            self.assertEqual(sound._TINY_ROLES[0][0],"M")
            self.assertEqual(sound._TINY_ROLES[2][0],"F")
            self.assertAlmostEqual(float(np.abs(np.load(self.folder/"line-0.npy")).max()),.76,places=6)


if __name__ == "__main__":
    unittest.main()
