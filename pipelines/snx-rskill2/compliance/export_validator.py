from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from common import sha256, write_json


def ffprobe_data(ffprobe: str, video: Path) -> dict:
    command = [ffprobe, "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(video)]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def add(items: list[dict], name: str, status: str, detail: str) -> None:
    items.append({"name": name, "status": status, "detail": detail})


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a YouTube master with FFprobe")
    parser.add_argument("--input", required=True)
    parser.add_argument("--expected-path")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--duration-min")
    parser.add_argument("--duration-max")
    parser.add_argument("--ffprobe")
    parser.add_argument("--watermark-review", action="store_true", help="Flag the export for mandatory human watermark/UI review")
    parser.add_argument("--output")
    args = parser.parse_args()

    video = Path(args.input).expanduser().resolve()
    ffprobe = args.ffprobe or shutil.which("ffprobe")
    if not ffprobe:
        raise FileNotFoundError("FFprobe was not found on PATH")

    items: list[dict] = []
    if not video.is_file():
        add(items, "file_integrity", "FAIL", f"File does not exist: {video}")
        report = {"video_path": str(video), "items": items, "sha256": None, "file_size_bytes": 0}
        output = Path(args.output).resolve() if args.output else video.with_name("export_validation.json")
        write_json(output, report)
        print(output)
        return

    try:
        probe = ffprobe_data(ffprobe, video)
    except (subprocess.SubprocessError, json.JSONDecodeError) as error:
        add(items, "file_integrity", "FAIL", f"FFprobe could not inspect the file: {error}")
        report = {"video_path": str(video), "items": items, "sha256": sha256(video), "file_size_bytes": video.stat().st_size}
        output = Path(args.output).resolve() if args.output else video.with_name("export_validation.json")
        write_json(output, report)
        print(output)
        return

    video_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), None)
    add(items, "file_integrity", "PASS", "FFprobe successfully parsed the container")
    add(items, "file_size", "PASS", f"{video.stat().st_size} bytes")
    add(items, "sha256", "PASS", sha256(video))

    actual_width = video_stream.get("width") if video_stream else None
    actual_height = video_stream.get("height") if video_stream else None
    add(items, "resolution", "PASS" if (actual_width, actual_height) == (args.width, args.height) else "FAIL", f"Expected {args.width}x{args.height}; found {actual_width}x{actual_height}")

    codec = video_stream.get("codec_name") if video_stream else None
    add(items, "video_codec", "PASS" if codec == "h264" else "FAIL", f"Expected h264; found {codec}")
    add(items, "audio_codec", "PASS" if audio_stream and audio_stream.get("codec_name") == "aac" else "FAIL", f"Expected aac; found {audio_stream.get('codec_name') if audio_stream else 'missing'}")
    add(items, "audio_stream", "PASS" if audio_stream else "FAIL", "AAC audio stream present" if audio_stream else "No audio stream found")

    fps_text = video_stream.get("avg_frame_rate") if video_stream else None
    try:
        fps_num, fps_den = map(int, fps_text.split("/"))
        actual_fps = fps_num / fps_den if fps_den else 0
    except (AttributeError, ValueError, ZeroDivisionError):
        actual_fps = 0
    add(items, "frame_rate", "PASS" if abs(actual_fps - args.fps) < 0.01 else "FAIL", f"Expected {args.fps:g} fps; found {actual_fps:g}")

    duration = float(probe.get("format", {}).get("duration", 0) or 0)
    duration_status = "PASS"
    if args.duration_min is not None and duration < float(args.duration_min): duration_status = "FAIL"
    if args.duration_max is not None and duration > float(args.duration_max): duration_status = "FAIL"
    add(items, "duration", duration_status, f"Duration {duration:.3f} seconds")

    sar = video_stream.get("sample_aspect_ratio") if video_stream else None
    add(items, "pixel_aspect_ratio", "PASS" if sar in (None, "1:1") else "MANUAL_REVIEW", f"FFprobe sample_aspect_ratio={sar or 'not reported'}; 1:1 is expected")

    if args.expected_path:
        expected = str(Path(args.expected_path).expanduser().resolve())
        add(items, "expected_output_path", "PASS" if str(video) == expected else "FAIL", f"Expected {expected}; found {video}")

    if args.watermark_review:
        add(items, "watermark_and_platform_ui", "MANUAL_REVIEW", "No automatic detector is reliable; inspect the full video for third-party watermarks and TikTok/Instagram/Facebook UI before publishing")

    report = {
        "video_path": str(video), "ffprobe": ffprobe, "duration_seconds": duration,
        "file_size_bytes": video.stat().st_size, "sha256": sha256(video),
        "video_stream": video_stream, "audio_stream": audio_stream,
        "items": items,
    }
    output = Path(args.output).resolve() if args.output else video.with_name("export_validation.json")
    write_json(output, report)
    print(output)


if __name__ == "__main__":
    main()
