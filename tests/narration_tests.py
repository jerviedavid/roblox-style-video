"""Deterministic narration pipeline tests; no model download is needed."""

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
module_spec = importlib.util.spec_from_file_location("generate_narration", ROOT / "scripts" / "generate_narration.py")
narration = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(narration)


class NarrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.reference = self.base / "reference.wav"
        self.reference.write_bytes(b"reference")
        self.calls = []
        self.settings, _ = narration.read_settings({})

    def synth(self, target, text, reference, settings, model_dir, state):
        self.calls.append(text)
        time = np.arange(24000, dtype=np.float32) / 24000
        sf.write(target, 0.3 * np.sin(2 * np.pi * 440 * time), 24000)

    def segments(self):
        return [
            {"id": "a", "text": "first", "type": "narration", "pauseAfterMs": 250},
            {"id": "b", "text": "second", "type": "narration", "pauseAfterMs": 100},
        ]

    def run_assembly(self, segments, filename, speed=1, selected=None, model="model-v1", settings=None):
        return narration.assemble(self.base / filename, segments, self.reference, settings or self.settings,
                                  speed, self.base / "cache", self.base, model, selected, self.synth)

    def test_inline_and_legacy_input(self):
        inline = [{"id": "a", "text": "inline", "emotion": "dramatic", "pauseAfterMs": 250}]
        timeline = self.base / "timeline.json"
        timeline.write_text(json.dumps({"segments": [{"id": "legacy", "text": "old", "start": 2, "words": []}]}))
        spec = {"narration": {"enabled": True, "voiceReference": "reference.wav", "timeline": "timeline.json",
                              "segments": inline}}
        segments, _ = narration.read_script(spec, self.base)
        self.assertEqual(segments[0]["text"], "inline")
        self.assertEqual(segments[0]["emotion"], "dramatic")
        self.assertEqual(segments[0]["pauseAfterMs"], 250)
        del spec["narration"]["segments"]
        segments, _ = narration.read_script(spec, self.base)
        self.assertEqual(segments[0]["id"], "legacy")
        self.assertNotIn("start", segments[0])
        self.assertNotIn("words", segments[0])
        spec["narration"]["segments"] = [{"id": "a", "text": "x"}, {"id": "a", "text": "y"}]
        with self.assertRaisesRegex(ValueError, "unique"):
            narration.read_script(spec, self.base)

    def test_pauses_and_timeline_match_audio(self):
        segments = self.segments()
        duration = self.run_assembly(segments, "combined.wav")
        samples, rate = sf.read(self.base / "combined.wav")
        self.assertEqual(len(samples), round(duration * rate))
        self.assertEqual([(s["start"], s["end"]) for s in segments], [(0, 1), (1.25, 2.25)])
        self.assertAlmostEqual(duration, 2.35)
        self.assertTrue(np.all(samples[24000:30000] == 0))
        self.assertTrue(np.all(samples[-2400:] == 0))

    def test_speed_preserves_pitch_and_changes_duration(self):
        segments = self.segments()
        self.run_assembly(segments, "normal.wav")
        fast = self.segments()
        self.run_assembly(fast, "fast.wav", speed=1.5)
        samples, rate = sf.read(self.base / "fast.wav")
        speech = samples[:round(fast[0]["end"] * rate)]
        peak = np.fft.rfftfreq(len(speech), 1 / rate)[np.argmax(np.abs(np.fft.rfft(speech)))]
        self.assertLess(fast[0]["end"], 0.75)
        self.assertGreater(fast[0]["end"], 0.58)
        self.assertLess(abs(peak - 440), 5)
        self.assertGreater(np.sqrt(np.mean(speech ** 2)), 0.1)
        self.assertAlmostEqual(fast[1]["start"] - fast[0]["end"], 0.25)
        self.assertEqual(len(self.calls), 2)

    def test_cache_and_selective_regeneration(self):
        self.run_assembly(self.segments(), "first.wav")
        metadata = self.segments()
        metadata[0].update(emotion="dramatic", emphasis=["first"], pauseAfterMs=500, sceneId="scene")
        self.run_assembly(metadata, "cached.wav")
        self.assertEqual(self.calls, ["first", "second"])
        changed = self.segments()
        changed[0]["text"] = "changed"
        self.run_assembly(changed, "selected.wav", selected="a")
        self.assertEqual(self.calls, ["first", "second", "changed"])
        with self.assertRaisesRegex(ValueError, "other segments"):
            self.run_assembly(changed, "missing.wav", selected="a", model="model-v2")
        self.run_assembly(changed, "new-model.wav", model="model-v2")
        self.assertEqual(len(self.calls), 5)
        self.reference.write_bytes(b"new reference")
        self.run_assembly(changed, "new-voice.wav")
        self.assertEqual(len(self.calls), 7)
        settings = {**self.settings, "temperature": 0.7}
        self.run_assembly(changed, "new-settings.wav", settings=settings)
        self.assertEqual(len(self.calls), 9)

    def test_setting_and_pause_validation(self):
        for config in ({"speed": 0}, {"speed": float("nan")}, {"chatterbox": {"speed": 1}},
                       {"chatterbox": {"top_p": 0}}):
            with self.assertRaises(ValueError):
                narration.read_settings(config)
        spec = {"narration": {"enabled": True, "voiceReference": "reference.wav",
                              "segments": [{"text": "x", "pauseAfterMs": -1}]}}
        with self.assertRaises(ValueError):
            narration.read_script(spec, self.base)

    def test_cli_writes_renderable_timeline_from_inline_text(self):
        spec = {"narration": {"enabled": True, "voiceReference": "reference.wav", "speed": 1.5,
                              "segments": [{"id": "a", "sceneId": "scene", "text": "first",
                                            "emotion": "dramatic", "pauseAfterMs": 250}]},
                "shots": [{"id": "scene"}]}
        source = self.base / "source.json"
        source.write_text(json.dumps(spec))
        out = self.base / "take"
        assemble = narration.assemble
        with patch.object(sys, "argv", ["generate_narration.py", "--spec", str(source), "--out-dir", str(out)]), \
             patch.object(narration, "resolve_model", return_value=(self.base, "model-v1")), \
             patch.object(narration, "assemble", side_effect=lambda *a, **kw: assemble(*a, **kw, synthesizer=self.synth)):
            narration.main()
        timeline = narration.read_json(out / "narration.timeline.json")
        generated = narration.read_json(out / "episode.json")
        info = sf.info(out / "narration.wav")
        self.assertEqual(timeline["duration"], info.frames / info.samplerate)
        self.assertAlmostEqual(timeline["duration"] - timeline["segments"][0]["end"], 0.25)
        self.assertEqual(timeline["segments"][0]["emotion"], "dramatic")
        self.assertEqual(generated["narration"]["segments"][0]["text"], "first")
        self.assertEqual(generated["narration"]["timeline"], "narration.timeline.json")


if __name__ == "__main__":
    unittest.main()
