import contextlib
from importlib import import_module
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
pipeline = import_module("pipeline")
runner = import_module("cloud.runner")


class RenderTimingTests(unittest.TestCase):
    def test_format_render_time(self):
        self.assertEqual(pipeline.format_render_time(12.4), "12.4s")
        self.assertEqual(pipeline.format_render_time(125), "2m 5s")
        self.assertEqual(runner.format_render_time(7518), "2h 5m 18s")

    def test_local_render_writes_total_timing_sidecar(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "web").mkdir()
            (root / "web" / "story.js").write_text("export const N = 20;\n", encoding="utf-8")
            output = root / "out" / "video.mp4"

            def fake_run(*command, cwd=None):
                if command[0] == "ffmpeg":
                    Path(command[-1]).write_bytes(b"video")

            stdout = io.StringIO()
            with (
                patch.object(pipeline, "PROJECT", root),
                patch.object(pipeline, "setup"),
                patch.object(pipeline, "run", side_effect=fake_run),
                patch.object(pipeline.time, "monotonic", side_effect=[10.0, 15.26]),
                contextlib.redirect_stdout(stdout),
            ):
                pipeline.render(10, output, None)

            timing = json.loads(output.with_suffix(".render.json").read_text(encoding="utf-8"))
            self.assertEqual(timing["frame_count"], 10)
            self.assertEqual(timing["frame_rate"], 30)
            self.assertEqual(timing["total_render_seconds"], 5.26)
            self.assertEqual(timing["total_render_time"], "5.3s")
            self.assertIn("Total render time: 5.3s", stdout.getvalue())

    def test_cloud_render_writes_total_timing_sidecar(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "web").mkdir()
            (root / "web" / "story.js").write_text("export const N = 20;\n", encoding="utf-8")
            (root / "out").mkdir()
            output = root / "out" / "video.mp4"

            def fake_run(*command, capture=False, env=None):
                if command[0] == "ffmpeg":
                    Path(command[-1]).write_bytes(b"video")
                return None

            stdout = io.StringIO()
            with (
                patch.object(runner, "ROOT", root),
                patch.object(runner, "prepare"),
                patch.object(runner, "run", side_effect=fake_run),
                patch.object(runner.time, "monotonic", side_effect=[10.0, 15.26]),
                contextlib.redirect_stdout(stdout),
            ):
                runner.render(3, 10, output=output)

            timing = json.loads(output.with_suffix(".render.json").read_text(encoding="utf-8"))
            self.assertEqual(timing["start_frame"], 3)
            self.assertEqual(timing["frame_count"], 10)
            self.assertEqual(timing["frame_rate"], 30)
            self.assertEqual(timing["total_render_seconds"], 5.26)
            self.assertEqual(timing["total_render_time"], "5.3s")
            self.assertIn("Total render time: 5.3s", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
