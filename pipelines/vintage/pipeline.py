"""Isolated runner for the bundled 2D Vintage animation plugin."""

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from story_planner import create_plan, write_discovery_report


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "skills" / "dskills" / "dskills1" / "2D-Vintage-Animation.plugin"
WORKSPACE = ROOT / "pipelines" / "vintage" / "workspace"
PLUGIN = WORKSPACE / "plugin"
PROJECT = WORKSPACE / "video"


def run(*command, cwd=None):
    subprocess.run(command, cwd=cwd, check=True)


def setup():
    if not ARCHIVE.is_file():
        raise FileNotFoundError(f"Missing plugin: {ARCHIVE}")
    if not (PLUGIN / "tools" / "new_project.py").is_file():
        PLUGIN.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ARCHIVE) as package:
            for entry in package.infolist():
                target = (PLUGIN / entry.filename).resolve()
                if not target.is_relative_to(PLUGIN.resolve()):
                    raise ValueError(f"Unsafe plugin entry: {entry.filename}")
            package.extractall(PLUGIN)
    if not (PROJECT / "render.mjs").is_file():
        run(sys.executable, PLUGIN / "tools" / "new_project.py", "vintage", PROJECT)
    if not (PROJECT / ".ready").is_file():
        run("npm.cmd" if sys.platform == "win32" else "npm", "install", cwd=PROJECT)
        run("npx.cmd" if sys.platform == "win32" else "npx", "playwright", "install", "chromium", cwd=PROJECT)
        (PROJECT / ".ready").touch()
    print(f"Vintage project ready: {PROJECT}")


def render(frames, output, audio):
    if frames < 1:
        raise ValueError("--frames must be positive")
    setup()
    story = (PROJECT / "web" / "story.js").read_text(encoding="utf-8")
    match = re.search(r"^export const N = (\d+);", story, re.MULTILINE)
    if not match:
        raise ValueError("Cannot find frame count N in web/story.js")
    if frames > int(match.group(1)):
        raise ValueError(f"Requested {frames} frames but the story has only {match.group(1)}")
    if audio is not None and not audio.is_file():
        raise FileNotFoundError(f"Missing audio: {audio}")

    frame_dir = PROJECT / "frames"
    run("node", "render.mjs", frame_dir, f"0-{frames - 1}", cwd=PROJECT)
    output.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-framerate", "30", "-start_number", "0", "-i", str(frame_dir / "f%04d.jpg")]
    if audio is not None:
        command.extend(["-i", str(audio.resolve()), "-map", "0:v", "-map", "1:a", "-c:a", "aac",
                        "-b:a", "192k", "-shortest"])
    command.extend(["-frames:v", str(frames), "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                    "-pix_fmt", "yuv420p", str(output.resolve())])
    run(*command, cwd=PROJECT)
    print(f"Video ready: {output.resolve()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("setup", help="Extract the plugin and install isolated project dependencies")
    actions.add_parser("discover", help="Inventory the Vintage renderer's available story assets")
    plan = actions.add_parser("plan", help="Create a unique, asset-aware concept and prompt for an external scriptwriter")
    plan.add_argument("--topic", help="Optional audience, theme, or subject to guide the concept")
    plan.add_argument("--seed", help="Repeatable starting seed; saved plans are still kept unique")
    plan.add_argument("--seconds", type=int, default=60, help="Target story length from 15 to 180 seconds (default: 60)")
    sample = actions.add_parser("sample", help="Render a short clip of the bundled example")
    sample.add_argument("--frames", type=int, default=60)
    full = actions.add_parser("render", help="Render the entire authored story")
    full.add_argument("--audio", type=Path, help="Optional mixed soundtrack; without it the video is silent")
    args = parser.parse_args()
    if args.action == "discover":
        print(f"Asset inventory ready: {write_discovery_report()}")
    elif args.action == "plan":
        destination = create_plan(args.topic, args.seconds, args.seed)
        print(f"Unique story brief: {destination / 'story-brief.md'}")
        print(f"Asset inventory: {destination / 'asset-inventory.json'}")
        print(f"External AI prompt: {destination / 'script-generation-prompt.md'}")
    elif args.action == "setup":
        setup()
    elif args.action == "sample":
        render(args.frames, PROJECT / "out" / "vintage-sample.mp4", None)
    else:
        setup()
        story = (PROJECT / "web" / "story.js").read_text(encoding="utf-8")
        match = re.search(r"^export const N = (\d+);", story, re.MULTILINE)
        if not match:
            raise ValueError("Cannot find frame count N in web/story.js")
        render(int(match.group(1)), PROJECT / "out" / "vintage-video.mp4", args.audio)


if __name__ == "__main__":
    main()
