import hashlib
import json
import os
import shutil
import subprocess
import sys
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


class TinyBuildTests(unittest.TestCase):
    def test_default_docker_build_does_not_invoke_optional_commands(self):
        dockerfile = Path(__file__).with_name("Dockerfile").read_text()
        self.assertIn("ARG STUDIO_BUILD_TINY_VOCA=0\n", dockerfile)
        shell = shutil.which("sh")
        if not shell:
            self.skipTest("POSIX shell is unavailable")
        steps = dockerfile.replace("\\\n", " ").splitlines()
        [command] = [line.removeprefix("RUN ") for line in steps if line.startswith('RUN case "$STUDIO_BUILD_TINY_VOCA"')]
        self.assertIn("onnxruntime==" + sound.TINY_VOCA_ONNXRUNTIME, command)
        stub = "pip() { exit 91; }; python() { exit 92; }; uname() { echo x86_64; }; "
        default = subprocess.run([shell, "-eu", "-c", stub + command], capture_output=True,
                                 env={**os.environ, "STUDIO_BUILD_TINY_VOCA": "0"})
        self.assertEqual(default.returncode, 0, default.stderr.decode())
        opted_in = subprocess.run([shell, "-eu", "-c", stub + command], capture_output=True,
                                  env={**os.environ, "STUDIO_BUILD_TINY_VOCA": "1"})
        self.assertEqual(opted_in.returncode, 91)

    def test_explicit_tiny_fails_closed_when_not_built(self):
        with tempfile.TemporaryDirectory() as temp, \
             patch.dict(os.environ, {"STUDIO_TINY_VOCA_DIR": temp}):
            with self.assertRaisesRegex(ValueError, "STUDIO_BUILD_TINY_VOCA=1"):
                sound.load_tiny_voca()

    def test_explicit_tiny_rejects_unpinned_onnxruntime(self):
        tiny = SimpleNamespace(__version__=sound.TINY_VOCA_VERSION)
        unpinned = SimpleNamespace(__version__="other")
        with patch("sound.check_tiny_voca_files"), \
             patch.dict(sys.modules, {"onnxruntime": unpinned, "tiny_voca_ru": tiny}):
            with self.assertRaisesRegex(ValueError, "onnxruntime==" + sound.TINY_VOCA_ONNXRUNTIME):
                sound.load_tiny_voca()


@unittest.skipUnless(os.environ.get("STUDIO_TEST_REAL_TINY_VOCA") == "1",
                     "Optional test: use pinned local model; no automatic download")
class RealTinySmokeTests(unittest.TestCase):
    def test_pinned_cloud_cpu_voices_generate_real_samples(self):
        import onnxruntime as ort

        real = ort.InferenceSession
        def single_cpu(path_or_bytes, sess_options=None, *args, **kwargs):
            options = sess_options or ort.SessionOptions()
            options.enable_cpu_mem_arena = False
            options.enable_mem_pattern = False
            options.intra_op_num_threads = 1
            options.inter_op_num_threads = 1
            return real(path_or_bytes, options, *args, **kwargs)

        with patch.object(ort, "InferenceSession", side_effect=single_cpu):
            model = sound.load_tiny_voca()
        line = "Дверь закрыта, а ключ остался дома."
        a = sound.synthesize_tiny_cue(model, line, 0, 0)
        b = sound.synthesize_tiny_cue(model, line, 0, 2)
        for audio in (a, b):
            self.assertEqual(audio.dtype, np.float32)
            self.assertTrue(np.isfinite(audio).all())
            self.assertGreater(len(audio), sound.RATE)
            self.assertLess(float(np.max(abs(audio))), 1.01)
            self.assertGreater(float(np.max(abs(audio))), .1)
        self.assertFalse(np.array_equal(a,b))


if __name__ == "__main__":
    unittest.main()
