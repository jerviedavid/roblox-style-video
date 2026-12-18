"""Run the skill2rick cartoon-short kit without changing other video pipelines."""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOURCE = (ROOT / "skills" / "dskills" / "skill2rick"
          / "drive-download-20261218T085207Z-1-001"
          / "cartoon-short-kit" / "cartoon-short-kit")
WORKSPACE = HERE / "workspace"
KIT = WORKSPACE / "kit"
VENDOR = WORKSPACE / "vendor" / "claude-animated-shorts"
PROJECTS = WORKSPACE / "projects"


def run(command, cwd, *, capture=False):
    return subprocess.run([str(x) for x in command], cwd=cwd, check=True,
                          text=True, capture_output=capture)


def setup():
    if not (KIT / "engine" / "main.js").is_file():
        if not (SOURCE / "engine" / "main.js").is_file():
            raise FileNotFoundError(f"Extract the cartoon-short-kit first: {SOURCE}")
        shutil.copytree(SOURCE, KIT)
    if not (HERE / "node_modules" / "playwright" / "package.json").is_file():
        run(["npm.cmd" if os.name == "nt" else "npm", "ci", "--ignore-scripts"], HERE)
    if not (VENDOR / "templates" / "bridge" / "toon.ts").is_file():
        VENDOR.parent.mkdir(parents=True, exist_ok=True)
        run(["git", "clone", "--depth", "1",
             "https://github.com/mromidev/claude-animated-shorts.git", VENDOR], HERE)
    print(f"Cartoon kit ready: {KIT}")


def project(slug):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        raise ValueError("Project name must contain only lowercase letters, digits and hyphens")
    return PROJECTS / slug


def build_cast(folder):
    source = (VENDOR / "templates" / "bridge" / "toon.ts").read_text(encoding="utf-8")
    script = ("const m=require('node:module'),fs=require('node:fs');"
              "process.stdout.write(m.stripTypeScriptTypes("
              "fs.readFileSync(process.argv[1],'utf8'),{mode:'transform'}))")
    result = run(["node", "-e", script, VENDOR / "templates" / "bridge" / "toon.ts"],
                 folder, capture=True)
    web = folder / "web"
    (web / "toonbase.js").write_text(result.stdout, encoding="utf-8")
    (web / "toon.js").write_text(
        result.stdout + "\n" + (web / "roman.js").read_text(encoding="utf-8"),
        encoding="utf-8")


def new(slug):
    folder = project(slug)
    if folder.exists():
        raise FileExistsError(f"Project already exists: {folder}")
    web = folder / "web"
    (web / "lib").mkdir(parents=True)
    for source in (KIT / "engine").glob("*.js"):
        shutil.copy2(source, web / source.name)
    shutil.copy2(KIT / "engine" / "index.html", web / "index.html")
    shutil.copy2(KIT / "example" / "soldier" / "story.js", web / "story.js")
    shutil.copy2(KIT / "example" / "soldier" / "audio.py", folder / "audio.py")
    for source in (KIT / "tools").glob("*.mjs"):
        shutil.copy2(source, folder / source.name)
    for source in (KIT / "tools").glob("*.py"):
        shutil.copy2(source, folder / source.name)
    shutil.copy2(HERE / "package.json", folder / "package.json")
    shutil.copy2(HERE / "node_modules" / "three" / "build" / "three.module.js",
                 web / "lib" / "three.module.js")
    build_cast(folder)
    print(f"Project ready: {folder}. Replace the example world, cast, and story before publishing.")


def existing(slug):
    folder = project(slug)
    if not (folder / "web" / "toon.js").is_file():
        raise FileNotFoundError(f"Unknown project: {folder}; run 'new {slug}' first")
    return folder


def story_info(folder):
    script = ("import('./web/story.js').then(m=>console.log("
              "JSON.stringify({fps:m.FPS,total:m.TOTAL})))")
    result = run(["node", "-e", script], folder, capture=True)
    info = json.loads(result.stdout)
    if info["fps"] != 30 or not isinstance(info["total"], int) or info["total"] < 1:
        raise ValueError(f"Invalid FPS or TOTAL in {folder / 'web' / 'story.js'}")
    return info["total"]


def duration(voice):
    if not voice.is_file():
        raise FileNotFoundError(f"Missing narration: {voice}")
    result = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                  "-of", "csv=p=0", voice], voice.parent, capture=True)
    return float(result.stdout.strip())


def render(slug, start, end, voice=None):
    folder = existing(slug)
    total = story_info(folder)
    if start < 0 or end < start or end >= total:
        raise ValueError(f"Frame range must be within 0-{total - 1}")
    if voice and (start != 0 or end != total - 1):
        raise ValueError("Narration can only be attached to a complete story render")
    if voice and abs(duration(voice) - total / 30) > 1 / 30:
        raise ValueError(f"Narration must match story TOTAL ({total / 30:.3f}s) within one frame")
    frames = folder / "work" / "frames"
    output = folder / "out" / f"{slug}-{start}-{end}.mp4"
    frames.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(exist_ok=True)
    run(["node", "render.mjs", frames, f"{start}-{end}"], folder)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
               "-framerate", "30", "-start_number", str(start),
               "-i", frames / "f%04d.jpg"]
    if voice:
        command.extend(["-i", voice, "-map", "0:v:0", "-map", "1:a:0"])
    command.extend(["-frames:v", str(end - start + 1), "-c:v", "libx264",
                    "-crf", "18", "-pix_fmt", "yuv420p"])
    if voice:
        command.extend(["-c:a", "aac", "-b:a", "192k"])
    command.extend(["-movflags", "+faststart", output])
    run(command, folder)
    print(f"Video ready: {output}")


def timing(slug, voice, script):
    folder = existing(slug)
    if not voice.is_file() or not script.is_file():
        raise FileNotFoundError("Provide existing voice and script files")
    run(["python", "timing.py", voice, script, "--out", folder / "work"], folder)
    print(f"Review {folder / 'work' / 'phrases.json'} and adjust story.js to its frames30")


def sheet(slug):
    folder = existing(slug)
    script = ("import('./web/story.js').then(m=>console.log("
              "JSON.stringify(m.SHOTS.map(s=>Math.floor((s.a+s.b)/2)))))")
    frames = json.loads(run(["node", "-e", script], folder, capture=True).stdout)
    if not frames or any(not isinstance(frame, int) for frame in frames):
        raise ValueError(f"No valid shot frames in {folder / 'web' / 'story.js'}")
    stills = folder / "work" / "stills"
    run(["node", "render.mjs", stills, ",".join(map(str, frames))], folder)
    output = folder / "out" / "contact-sheet.jpg"
    output.parent.mkdir(exist_ok=True)
    run(["python", "sheet.py", stills, output], folder)
    print(f"Review all shots before the full render: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("setup")
    create = actions.add_parser("new")
    create.add_argument("slug")
    for action in ("cast", "sheet"):
        command = actions.add_parser(action)
        command.add_argument("slug")
    sample = actions.add_parser("sample", help="Render 12 silent frames of the worked example")
    sample.add_argument("slug")
    render_action = actions.add_parser("render")
    render_action.add_argument("slug")
    render_action.add_argument("--frames", help="Inclusive frame range, for example 0-59")
    render_action.add_argument("--voice", type=Path, help="Narration for a complete render")
    timing_action = actions.add_parser("timing")
    timing_action.add_argument("slug")
    timing_action.add_argument("voice", type=Path)
    timing_action.add_argument("script", type=Path)
    args = parser.parse_args()
    setup()
    if args.action == "new":
        new(args.slug)
    elif args.action == "cast":
        build_cast(existing(args.slug))
    elif args.action == "sheet":
        sheet(args.slug)
    elif args.action == "sample":
        render(args.slug, 0, 11)
    elif args.action == "render":
        folder = existing(args.slug)
        total = story_info(folder)
        match = re.fullmatch(r"(\d+)-(\d+)", args.frames) if args.frames else None
        if args.frames and not match:
            parser.error("--frames must be an inclusive range like 0-59")
        start, end = (int(match[1]), int(match[2])) if match else (0, total - 1)
        render(args.slug, start, end, args.voice.resolve() if args.voice else None)
    elif args.action == "timing":
        timing(args.slug, args.voice.resolve(), args.script.resolve())


if __name__ == "__main__":
    main()
