"""Run the Pinoy Animated Shorts studio in an independent workspace."""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from story_planner import create_plan, write_discovery_report


ROOT = Path(__file__).resolve().parents[2]
SOURCE = (ROOT / "skills" / "dskills" / "skill1rick"
          / "drive-download-20261218T085114Z-1-001"
          / "pinoy-animated-shorts" / "pinoy-animated-shorts")
WORKSPACE = ROOT / "pipelines" / "pinoy" / "workspace"
STUDIO = WORKSPACE / "pinoy-animated-shorts"
CODE = STUDIO / "code"
VIDEOS = CODE / "src" / "videos"
EXPORTS = WORKSPACE / "exports"
NPX = "npx.cmd" if sys.platform == "win32" else "npx"
NPM = "npm.cmd" if sys.platform == "win32" else "npm"


def run(*command, story=None):
    env = os.environ.copy()
    if story is not None:
        env["VIDEO"] = story
    subprocess.run([str(part) for part in command], cwd=CODE, env=env, check=True)


def setup():
    if not (CODE / "package-lock.json").is_file():
        if not (SOURCE / "code" / "package-lock.json").is_file():
            raise FileNotFoundError(f"Extract the Pinoy Animated Shorts package first: {SOURCE}")
        shutil.copytree(SOURCE, STUDIO)
    binary = CODE / "node_modules" / ".bin" / ("remotion.cmd" if sys.platform == "win32" else "remotion")
    if not binary.is_file():
        run(NPM, "ci")
    print(f"Pinoy studio ready: {CODE}")


def story_folder(story):
    if not re.fullmatch(r"[a-z0-9_]+", story):
        raise ValueError("Story ID must use only lowercase letters, digits and underscores")
    folder = VIDEOS / story
    if not (folder / "tsconfig.json").is_file():
        raise FileNotFoundError(f"Unknown story: {folder}; create it with 'new {story}'")
    return folder


def browser_args():
    specified = os.environ.get("PINOY_BROWSER")
    if specified:
        browser = Path(specified)
        if not browser.is_file():
            raise FileNotFoundError(f"PINOY_BROWSER does not exist: {browser}")
        return [f"--browser-executable={browser}"]
    if sys.platform == "win32":
        playwright = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
        for browser in sorted(playwright.glob("chromium_headless_shell-*/chrome-win/headless_shell.exe"),
                              reverse=True):
            return [f"--browser-executable={browser}"]
    return []


def check(story):
    folder = story_folder(story)
    run(NPX, "tsc", "--noEmit", "-p", folder / "tsconfig.json", story=story)
    run(NPX, "tsx", "--tsconfig", folder / "tsconfig.json",
        "src/engine/check/gates.ts", story=story)


def new(story):
    if story == "_template":
        raise ValueError("Choose a new story ID, not _template")
    # Validate the name before writing anything, and never overwrite a story.
    if not re.fullmatch(r"[a-z0-9][a-z0-9_]*", story):
        raise ValueError("Story ID must use only lowercase letters, digits and underscores")
    target = VIDEOS / story
    if target.exists():
        raise FileExistsError(f"Story already exists: {target}")
    shutil.copytree(VIDEOS / "_template", target)
    (CODE / "public" / story).mkdir()
    print(f"Edit the placeholder story at {target}")
    print(f"Add licensed narration/SFX under {CODE / 'public' / story}")


def output_path(story, kind):
    EXPORTS.mkdir(parents=True, exist_ok=True)
    return EXPORTS / f"{story}-{kind}.{'png' if kind == 'still' else 'mp4'}"


def render(story, kind):
    check(story)
    destination = output_path(story, kind)
    if kind == "still":
        run(NPX, "remotion", "still", "src/index.ts", "Preview", destination,
            "--frame=60", *browser_args(), story=story)
    else:
        composition = "Video" if kind == "full" else "Preview"
        settings = ["--codec=h264", "--crf=18", "--concurrency=2"]
        if kind == "sample":
            settings.append("--frames=0-59")
        run(NPX, "remotion", "render", "src/index.ts", composition, destination,
            *settings, *browser_args(), story=story)
    print(f"Output ready: {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("setup")
    actions.add_parser("discover", help="Inventory the Pinoy studio's character, world, and media assets")
    plan = actions.add_parser("plan", help="Create a unique, asset-aware brief and external-AI script prompt")
    plan.add_argument("--topic", help="Optional subject or story direction")
    plan.add_argument("--seed", help="Repeatable starting seed; saved plans are still kept unique")
    plan.add_argument("--seconds", type=int, default=60, help="Target duration from 15 to 180 seconds (default: 60)")
    plan.add_argument("--language", choices=("tl", "en"), default="tl", help="Script language: Tagalog (default) or English")
    actions.add_parser("sample", help="Render two seconds of the silent starter story")
    new_action = actions.add_parser("new", help="Copy the starter into an editable story")
    new_action.add_argument("story")
    for action in ("check", "still", "preview", "full"):
        command = actions.add_parser(action)
        command.add_argument("story")
    args = parser.parse_args()
    if args.action == "discover":
        print(f"Asset inventory ready: {write_discovery_report()}")
        return
    if args.action == "plan":
        destination = create_plan(args.topic, args.seconds, args.language, args.seed)
        print(f"Unique story brief: {destination / 'story-brief.md'}")
        print(f"Asset inventory: {destination / 'asset-inventory.json'}")
        print(f"External AI prompt: {destination / 'script-generation-prompt.md'}")
        return
    setup()
    if args.action == "new":
        new(args.story)
    elif args.action == "check":
        check(args.story)
    elif args.action == "sample":
        render("_template", "sample")
    elif args.action in ("still", "preview", "full"):
        render(args.story, args.action)


if __name__ == "__main__":
    main()
