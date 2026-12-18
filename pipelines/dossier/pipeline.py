"""Windows-friendly isolated runner for the VintageDossier documentary pack."""

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "skills" / "dskills" / "dskills1" / "Voxstyle documentary" / "VintageDossier-Pack"
STUDIO = ROOT / "pipelines" / "dossier" / "workspace" / "studio"
ENGINE = STUDIO / "00-setup" / "engine"
TOOLS = STUDIO / "00-setup" / "tools"
NPM = "npm.cmd" if sys.platform == "win32" else "npm"
NPX = "npx.cmd" if sys.platform == "win32" else "npx"


def run(*args, cwd=STUDIO):
    subprocess.run([str(arg) for arg in args], cwd=cwd, check=True)


def python_executable():
    return STUDIO / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def browser_args():
    specified = os.environ.get("DOSSIER_BROWSER")
    if specified:
        browser = Path(specified)
        if not browser.is_file():
            raise FileNotFoundError(f"DOSSIER_BROWSER does not exist: {browser}")
        return [f"--browser-executable={browser}"]
    if sys.platform == "win32":
        playwright = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
        for browser in sorted(playwright.glob("chromium_headless_shell-*/chrome-win/headless_shell.exe"),
                              reverse=True):
            return [f"--browser-executable={browser}"]
    return []


def setup():
    if not (SOURCE / "00-setup" / "engine" / "package.json").is_file():
        raise FileNotFoundError(f"Missing dossier pack: {SOURCE}")
    if not (ENGINE / "package.json").is_file():
        shutil.copytree(SOURCE, STUDIO, dirs_exist_ok=True)
    if not (ENGINE / "node_modules" / ".bin" / ("remotion.cmd" if sys.platform == "win32" else "remotion")).is_file():
        run(NPM, "install", cwd=ENGINE)
    if not python_executable().is_file():
        run(sys.executable, "-m", "venv", STUDIO / ".venv")
    if not (STUDIO / ".python-ready").is_file():
        run(python_executable(), "-m", "pip", "install", "-r", ROOT / "pipelines" / "dossier" / "requirements.txt")
        (STUDIO / ".python-ready").touch()
    public = ENGINE / "public"
    if not (public / "desk.jpg").is_file() or not (public / "grain0.png").is_file():
        run(python_executable(), TOOLS / "make_textures.py", public, "--seed", "3")
    if not (public / "sfx" / "projector.wav").is_file():
        run(python_executable(), TOOLS / "make_sfx_dossier.py", public / "sfx")
    run(NPX, "tsc", "-p", ".", cwd=ENGINE)
    print(f"Dossier studio ready: {STUDIO}")


def sample():
    output = STUDIO / "99-exports"
    output.mkdir(exist_ok=True)
    run(NPX, "remotion", "still", "SelfTest", output / "selftest.jpg",
        "--frame=90", *browser_args(), cwd=ENGINE)
    run(NPX, "remotion", "render", "SelfTest", output / "selftest.mp4",
        "--frames=0-59", "--concurrency=2", *browser_args(), cwd=ENGINE)
    print(f"Sample video ready: {output / 'selftest.mp4'}")


def project(slug):
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", slug):
        raise ValueError("Project name must be lowercase words separated by hyphens")
    return STUDIO / "02-videos" / slug


def composition(slug):
    return "".join(part.capitalize() for part in slug.split("-"))


def new(slug):
    folder = project(slug)
    if folder.exists() or (ENGINE / "src" / "videos" / slug).exists():
        raise FileExistsError(f"Project already exists: {folder}")
    root = ENGINE / "src" / "Root.tsx"
    content = root.read_text(encoding="utf-8")
    marker = "// VIDEO-REGISTRY:"
    if marker not in content or "\n</>;" not in content:
        raise ValueError(f"Unknown composition registry format: {root}")
    folder.mkdir(parents=True)
    (folder / "in").mkdir()
    video = ENGINE / "src" / "videos" / slug
    video.mkdir(parents=True)
    shutil.copy2(ROOT / "pipelines" / "dossier" / "Video.tsx", video / "Video.tsx")
    timeline = {
        "slug": slug, "title": slug.replace("-", " ").title(), "duration": 6,
        "cards": [
            {"t": 0.2, "title": "YOUR OPENING", "detail": "Replace this with a verified fact"},
            {"t": 3.0, "title": "YOUR EVIDENCE", "detail": "Add dates, sources and original imagery"}
        ],
        "ev": {}, "sfx": [{"t": 0, "name": "projector", "gain": -27, "loop": True}]
    }
    (video / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n", encoding="utf-8")
    identifier = composition(slug)
    content = content.replace(
        marker, f'import {{ Video as {identifier} }} from "./videos/{slug}/Video";\n'
        f'import {identifier}Timeline from "./videos/{slug}/timeline.json";\n' + marker
    )
    content = content.replace(
        "\n</>;", f'\n  <Composition id="{identifier}" component={{{identifier}}} width={{1920}} '
        f'height={{1080}} fps={{30}} durationInFrames={{Math.ceil({identifier}Timeline.duration * 30)}} />\n</>;'
    )
    root.write_text(content, encoding="utf-8")
    run(NPX, "tsc", "-p", ".", cwd=ENGINE)
    print(f"Project ready: {folder}; author {video / 'timeline.json'} and Video.tsx")


def read_timeline(slug):
    folder = project(slug)
    timeline_file = ENGINE / "src" / "videos" / slug / "timeline.json"
    if not timeline_file.is_file():
        raise FileNotFoundError(f"Missing timeline: {timeline_file}")
    timeline = json.loads(timeline_file.read_text(encoding="utf-8"))
    if timeline.get("slug") != slug or not isinstance(timeline.get("duration"), (int, float)) or timeline["duration"] <= 0:
        raise ValueError(f"Invalid slug or duration in {timeline_file}")
    if not folder.is_dir():
        raise FileNotFoundError(f"Missing project: {folder}")
    return timeline_file, timeline


def voice_duration(voice):
    if not voice.is_file():
        raise FileNotFoundError(f"Missing narration: {voice}")
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(voice)],
        check=True, text=True, capture_output=True
    )
    return float(result.stdout.strip())


def mix(slug, voice):
    timeline_file, timeline = read_timeline(slug)
    duration = voice_duration(voice)
    if abs(timeline["duration"] - (duration + 1)) > 0.5:
        raise ValueError(f"Timeline duration {timeline['duration']}s must be narration {duration:.2f}s + 1s (within 0.5s)")
    output = ENGINE / "public" / slug / "mix.wav"
    output.parent.mkdir(exist_ok=True)
    run(python_executable(), TOOLS / "mix.py", timeline_file, voice, ENGINE / "public" / "sfx", output)
    print(f"Audio mix ready: {output}")


def render(slug, preview=False, chunk_seconds=60):
    timeline_file, timeline = read_timeline(slug)
    audio = ENGINE / "public" / slug / "mix.wav"
    if not audio.is_file():
        raise FileNotFoundError(f"Missing {audio}; run 'mix {slug} <voice.wav>' first")
    frames = math.ceil(timeline["duration"] * 30)
    root = (ENGINE / "src" / "Root.tsx").read_text(encoding="utf-8")
    identifier = composition(slug)
    if f'id="{identifier}"' not in root or f"component={{{identifier}}}" not in root:
        raise ValueError(f"Register {identifier} in Root.tsx before rendering")
    if chunk_seconds < 1:
        raise ValueError("--chunk-seconds must be positive")
    output = STUDIO / "99-exports" / f"{slug}{'-preview' if preview else ''}.mp4"
    output.parent.mkdir(exist_ok=True)
    if preview:
        end = min(frames, 150) - 1
        run(NPX, "remotion", "render", identifier, output, f"--frames=0-{end}",
            "--scale=0.5", "--concurrency=2", *browser_args(), cwd=ENGINE)
        print(f"Preview ready: {output}")
        return
    chunks = output.parent / f".chunks_{slug}"
    chunks.mkdir(exist_ok=True)
    pieces = []
    for i, start in enumerate(range(0, frames, chunk_seconds * 30)):
        end = min(frames - 1, start + chunk_seconds * 30 - 1)
        piece = chunks / f"part_{i:03}.mp4"
        if piece.is_file():
            result = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0",
                 "-show_entries", "stream=nb_frames", "-of", "default=noprint_wrappers=1:nokey=1", str(piece)],
                capture_output=True, text=True, check=True
            )
            if result.stdout.strip() != str(end - start + 1):
                raise ValueError(f"Stale render chunk {piece}; remove it before retrying")
        else:
            run(NPX, "remotion", "render", identifier, piece, f"--frames={start}-{end}",
                "--muted", "--concurrency=2", "--crf=18", *browser_args(), cwd=ENGINE)
        pieces.append(piece.name)
    playlist = chunks / "list.txt"
    playlist.write_text("".join(f"file '{piece}'\n" for piece in pieces), encoding="utf-8")
    run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
        "-i", playlist, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "256k", "-shortest", output)
    print(f"Video ready: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("setup")
    actions.add_parser("sample")
    new_cmd = actions.add_parser("new")
    new_cmd.add_argument("slug")
    mix_cmd = actions.add_parser("mix")
    mix_cmd.add_argument("slug")
    mix_cmd.add_argument("voice", type=Path)
    render_cmd = actions.add_parser("render")
    render_cmd.add_argument("slug")
    render_cmd.add_argument("--preview", action="store_true")
    render_cmd.add_argument("--chunk-seconds", type=int, default=60)
    args = parser.parse_args()
    setup()
    if args.action == "sample":
        sample()
    elif args.action == "new":
        new(args.slug)
    elif args.action == "mix":
        mix(args.slug, args.voice.resolve())
    elif args.action == "render":
        render(args.slug, args.preview, args.chunk_seconds)


if __name__ == "__main__":
    main()
