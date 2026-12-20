"""Portable Vintage renderer. Run from the extracted upload folder."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
STORY_INTELLIGENCE = ROOT / "story_intelligence"
STORY_HISTORY = STORY_INTELLIGENCE / "episodes.portable.json"
STORY_CATALOG = STORY_INTELLIGENCE / "assets.portable.json"
NPM = "npm.cmd" if sys.platform == "win32" else "npm"
NPX = "npx.cmd" if sys.platform == "win32" else "npx"


def format_render_time(seconds):
    whole_seconds = max(0, round(seconds))
    hours, remainder = divmod(whole_seconds, 3600)
    minutes, seconds_part = divmod(remainder, 60)
    if hours:
        return f"{hours}h {minutes}m {seconds_part}s"
    if minutes:
        return f"{minutes}m {seconds_part}s"
    return f"{seconds:.1f}s"


def run(*args, capture=False, env=None):
    return subprocess.run([str(arg) for arg in args], cwd=ROOT, check=True,
                          capture_output=capture, text=capture, env=env)


def doctor():
    for program in ("node", NPM, "ffmpeg", "ffprobe"):
        if not shutil.which(program):
            raise RuntimeError(f"Missing {program}; this Claude environment cannot render until it is installed")
    if not (ROOT / "web" / "story.js").is_file() or not (ROOT / "render.mjs").is_file():
        raise FileNotFoundError("Incomplete bundle: web/story.js or render.mjs is missing")
    print("Runtime tools and Vintage project files are present")


def prepare():
    doctor()
    if not (ROOT / "node_modules" / "playwright" / "package.json").is_file():
        run(NPM, "ci", "--ignore-scripts")
    # Playwright checks its own browser revision and downloads only when missing.
    run(NPX, "playwright", "install", "chromium")


def total_frames():
    story = (ROOT / "web" / "story.js").read_text(encoding="utf-8")
    match = re.search(r"^export const N = (\d+);", story, re.MULTILINE)
    if not match or int(match[1]) < 1:
        raise ValueError("Set a positive integer N in web/story.js")
    return int(match[1])


def duration(path):
    if not path.is_file():
        raise FileNotFoundError(f"Missing audio file: {path}")
    result = run("ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "csv=p=0", path, capture=True)
    return float(result.stdout.strip())


def render(start, count, audio=None, output=None):
    prepare()
    total = total_frames()
    if start < 0 or count < 1 or start + count > total:
        raise ValueError(f"Requested frames must be within 0-{total - 1}")
    if audio and abs(duration(audio) - total / 30) > 1 / 30:
        raise ValueError(f"Soundtrack must match the complete story ({total / 30:.3f}s) within one frame")
    frames = ROOT / "work" / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    end = start + count - 1
    env = os.environ.copy()
    env.setdefault("SWIFTSHADER", "1")
    render_started = time.monotonic()
    run("node", "render.mjs", frames, f"{start}-{end}", env=env)
    output = output or ROOT / "out" / f"vintage-{start}-{end}.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-framerate", "30", "-start_number", str(start),
               "-i", frames / "f%04d.jpg"]
    if audio:
        command.extend(["-ss", str(start / 30), "-i", audio, "-map", "0:v:0", "-map", "1:a:0"])
    command.extend(["-frames:v", str(count), "-c:v", "libx264", "-crf", "22",
                    "-preset", "medium", "-pix_fmt", "yuv420p"])
    if audio:
        command.extend(["-c:a", "aac", "-b:a", "192k", "-t", str(count / 30)])
    command.extend(["-movflags", "+faststart", output])
    run(*command)
    elapsed_seconds = time.monotonic() - render_started
    render_time = format_render_time(elapsed_seconds)
    timing_path = output.with_suffix(".render.json")
    timing_path.write_text(
        json.dumps(
            {
                "output": str(output),
                "start_frame": start,
                "frame_count": count,
                "frame_rate": 30,
                "total_render_seconds": round(elapsed_seconds, 3),
                "total_render_time": render_time,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Video ready: {output} ({output.stat().st_size / 1024 / 1024:.1f} MiB)")
    print(f"Total render time: {render_time} (frames + encoding)")
    print(f"Render timing details: {timing_path}")
    if output.stat().st_size > 30_000_000:
        print("Claude.ai downloads are limited to 30 MB per file; render shorter frame ranges.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("doctor")
    actions.add_parser("setup")
    sample = actions.add_parser("sample", help="Render 12 silent example frames")
    sample.add_argument("--frames", type=int, default=12)
    intelligence = actions.add_parser("story-intel", help="Use structured story intelligence and episode tools")
    intelligence.add_argument("story_args", nargs=argparse.REMAINDER)
    command = actions.add_parser("render", help="Render the authored story, or a range of frames")
    command.add_argument("--start", type=int, default=0)
    command.add_argument("--frames", type=int, help="Number of consecutive frames (default: rest of story)")
    command.add_argument("--audio", type=Path, help="Final soundtrack, matching the complete story length")
    command.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.action == "story-intel":
        from story_intelligence.cli import main as story_intelligence_main

        story_intelligence_main(args.story_args, renderer_root=ROOT / "web",
                                history_path=STORY_HISTORY, catalog_path=STORY_CATALOG)
    elif args.action == "doctor":
        doctor()
    elif args.action == "setup":
        prepare()
    elif args.action == "sample":
        render(0, args.frames)
    else:
        start = args.start
        count = args.frames if args.frames is not None else total_frames() - start
        render(start, count, args.audio.resolve() if args.audio else None,
               args.output.resolve() if args.output else None)


if __name__ == "__main__":
    main()
