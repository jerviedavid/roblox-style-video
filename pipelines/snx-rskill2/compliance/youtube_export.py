from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from common import sha256


def find_ffmpeg(config_path: Path | None) -> str:
    if config_path and config_path.is_file():
        config = json.loads(config_path.read_text(encoding="utf-8"))
        configured = config.get("ffmpeg")
        if configured:
            candidate = Path(configured)
            if candidate.is_file():
                return str(candidate)
    found = shutil.which("ffmpeg")
    if not found:
        raise FileNotFoundError("FFmpeg was not found. Set ffmpeg in snx_config.json or PATH.")
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a clean YouTube H.264/AAC export from an existing Snx master")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    parser.add_argument("--config")
    parser.add_argument("--orientation", choices=("vertical", "landscape"), default="vertical")
    parser.add_argument("--fps", type=int, choices=(30, 60), help="Default: source FPS if 30 or 60")
    parser.add_argument("--bitrate", default="20M")
    parser.add_argument("--audio-bitrate", default="192k")
    args = parser.parse_args()

    source = Path(args.input).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    destination = Path(args.output).expanduser().resolve() if args.output else source.with_name(source.stem + "_youtube.mp4")
    destination.parent.mkdir(parents=True, exist_ok=True)

    config_path = Path(args.config).resolve() if args.config else None
    ffmpeg = find_ffmpeg(config_path)
    width, height = (1920, 1080) if args.orientation == "landscape" else (1080, 1920)
    vf = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={args.fps if args.fps else 30},setsar=1"
    command = [
        ffmpeg, "-y", "-i", str(source), "-map", "0:v:0", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p", "-b:v", args.bitrate,
        "-c:a", "aac", "-b:a", args.audio_bitrate, "-ar", "48000", "-ac", "2",
        "-vf", vf, "-movflags", "+faststart", "-metadata", "comment=Produced by the Snx rskill2 pipeline", str(destination),
    ]
    print("+", subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, check=True)

    report = destination.parent / "export_settings.json"
    payload = {
        "source_path": str(source), "source_sha256": sha256(source),
        "output_path": str(destination), "output_sha256": sha256(destination),
        "ffmpeg_command": subprocess.list2cmdline(command),
        "container": "mp4", "video_codec": "h264", "audio_codec": "aac",
        "resolution": {"width": width, "height": height}, "pixel_aspect_ratio": "1:1",
        "fps": args.fps or 30, "video_bitrate": args.bitrate, "audio_bitrate": args.audio_bitrate,
    }
    with report.open("w", encoding="utf-8", newline="\n") as output:
        json.dump(payload, output, indent=2)
        output.write("\n")
    print(destination)
    print(report)


if __name__ == "__main__":
    main()
