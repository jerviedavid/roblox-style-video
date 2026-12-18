"""Run the bundled blocky 3D story studio independently of the Roblox renderer."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "skills" / "dskills" / "dskills2" / "Roblox Animation" / "blocky-3d-story-video"
WORKSPACE = ROOT / "pipelines" / "blocky" / "workspace"
STUDIO = WORKSPACE / "studio"
ARCHIVE = SOURCE / "blocky-3d-story-video.skill"
PREFIX = "blocky-3d-story-video/template/"
NPM = "npm.cmd" if sys.platform == "win32" else "npm"
NPX = "npx.cmd" if sys.platform == "win32" else "npx"


def run(*args, cwd=None):
    subprocess.run([str(arg) for arg in args], cwd=cwd or STUDIO, check=True)


def python_executable():
    return STUDIO / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def browser_args():
    specified = os.environ.get("BLOCKY_BROWSER")
    if specified:
        browser = Path(specified)
        if not browser.is_file():
            raise FileNotFoundError(f"BLOCKY_BROWSER does not exist: {browser}")
        return [f"--browser-executable={browser}"]
    if sys.platform == "win32":
        playwright = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
        for browser in sorted(playwright.glob("chromium_headless_shell-*/chrome-win/headless_shell.exe"),
                              reverse=True):
            return [f"--browser-executable={browser}"]
    return []


def setup():
    if not ARCHIVE.is_file():
        raise FileNotFoundError(f"Missing skill archive: {ARCHIVE}")
    if not (STUDIO / "package.json").is_file():
        STUDIO.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ARCHIVE) as package:
            for entry in package.infolist():
                if not entry.filename.startswith(PREFIX):
                    continue
                relative = Path(entry.filename.removeprefix(PREFIX))
                target = (STUDIO / relative).resolve()
                if not target.is_relative_to(STUDIO.resolve()):
                    raise ValueError(f"Unsafe skill entry: {entry.filename}")
                if entry.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with package.open(entry) as src, target.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
        if not (STUDIO / "package.json").is_file():
            raise ValueError("Skill archive does not contain a studio template")
    if not (STUDIO / "node_modules" / ".bin" / ("remotion.cmd" if sys.platform == "win32" else "remotion")).exists():
        run(NPM, "install")
    run(NPM, "run", "typecheck")
    if not python_executable().is_file():
        run(sys.executable, "-m", "venv", STUDIO / ".venv")
    if not (STUDIO / ".python-ready").exists():
        run(python_executable(), "-m", "pip", "install", "-r", "requirements.txt")
        (STUDIO / ".python-ready").touch()
    extra = SOURCE / "extra-sounds"
    if extra.is_dir():
        sfx = STUDIO / "sfx"
        sfx.mkdir(exist_ok=True)
        for sound in extra.glob("*.wav"):
            if not (sfx / sound.name).exists():
                shutil.copy2(sound, sfx / sound.name)
    print(f"Blocky studio ready: {STUDIO}")


def project_path(name):
    if not name or Path(name).name != name or name in (".", "..") or not all(
        char.isalnum() or char in "-_" for char in name
    ):
        raise ValueError("Project name must contain only letters, numbers, '-' or '_'")
    return STUDIO / "projects" / name


def project_dir(name):
    directory = project_path(name)
    if not (directory / "story.json").is_file():
        raise FileNotFoundError(f"Missing project story: {directory / 'story.json'}")
    return directory


def new_project(name):
    source = project_dir("example")
    destination = project_path(name)
    if destination.exists():
        raise FileExistsError(f"Project already exists: {destination}")
    destination.mkdir()
    for file in ("script.txt", "cast.json"):
        shutil.copy2(source / file, destination / file)
    story = json.loads((source / "story.json").read_text(encoding="utf-8"))
    story["audio"] = f"audio/{name}.wav"
    (destination / "story.json").write_text(json.dumps(story, indent=2) + "\n", encoding="utf-8")
    (destination / "audio").mkdir()
    print(f"Project scaffold ready: {destination} (replace the example story and script before publishing)")


def build(name):
    project = project_dir(name)
    if not (project / "words.json").is_file():
        raise FileNotFoundError(
            f"Missing {project / 'words.json'}; align an approved narration first "
            f"(see {WORKSPACE.parent / 'README.md'})"
        )
    run(NPX, "tsx", "scripts/build-video.ts", f"projects/{name}")
    run(NPX, "tsx", "scripts/storyboard.ts", f"projects/{name}")
    return project


def sample_voice(project):
    voice = project / "audio" / "narration.wav"
    if not voice.is_file():
        if sys.platform != "win32":
            raise RuntimeError("Bundled test voice requires Windows System.Speech; supply a recorded narration")
        voice.parent.mkdir(parents=True, exist_ok=True)
        run("powershell", "-NoProfile", "-File", "scripts/tts_test.ps1",
            "-Script", str(project / "script.txt"), "-Out", str(voice))
    if not (project / "words.json").is_file():
        run(python_executable(), "scripts/align.py", voice, project / "script.txt",
            project / "words.json")
    return voice


def mix(name, voice):
    project = project_dir(name)
    sound = STUDIO / "public" / "audio" / f"{name}.wav"
    run(python_executable(), "scripts/mix_audio.py", voice, project / "words.json",
        sound, "--sounds", project / "sounds.json", "--sfx-dir", "sfx")
    return sound


def storyboard(name):
    project = build(name)
    output = STUDIO / "out" / f"{name}_board"
    run(NPX, "remotion", "render", "src/index.ts", "Final", output,
        f"--props=projects/{name}/storyboard.json", "--sequence", "--image-format=jpeg",
        "--gl=angle", "--concurrency=1", "--timeout=180000", *browser_args())
    sheet = STUDIO / "out" / f"{name}_storyboard.jpg"
    run(python_executable(), "scripts/board_sheet.py", project, output, sheet)
    print(f"Storyboard ready: {sheet}")


def render(name, frames=None):
    project = project_dir(name)
    final = project / "final.json"
    if not final.is_file():
        raise FileNotFoundError(f"Missing {final}; run 'storyboard {name}' first")
    if not (STUDIO / "public" / "audio" / f"{name}.wav").is_file():
        raise FileNotFoundError(f"Missing audio mix; follow {WORKSPACE.parent / 'README.md'}")
    output = STUDIO / "out" / f"{name}{'_preview' if frames else ''}.mp4"
    args = [NPX, "remotion", "render", "src/index.ts", "Final", output,
            f"--props=projects/{name}/final.json", "--gl=angle", "--crf=16",
            "--concurrency=2", "--timeout=180000", *browser_args()]
    if frames is not None:
        if frames < 1:
            raise ValueError("--frames must be positive")
        args.append(f"--frames=0-{frames - 1}")
    run(*args)
    print(f"Video ready: {output}")


def main(source=SOURCE, workspace=WORKSPACE):
    global SOURCE, WORKSPACE, STUDIO, ARCHIVE
    SOURCE = source
    WORKSPACE = workspace
    STUDIO = workspace / "studio"
    ARCHIVE = source / "blocky-3d-story-video.skill"
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("setup", help="Extract the studio and install its isolated dependencies")
    actions.add_parser("sample", help="Make a preview with a robotic test voice (Windows)")
    new = actions.add_parser("new", help="Scaffold a separate story project from the bundled example")
    new.add_argument("project")
    for action in ("storyboard", "render"):
        command = actions.add_parser(action)
        command.add_argument("project", help="Project folder name under studio/projects")
        if action == "render":
            command.add_argument("--frames", type=int, help="Render only the first N frames")
    args = parser.parse_args()
    setup()
    if args.action == "sample":
        name = "example"
        project = project_dir(name)
        voice = sample_voice(project)
        build(name)
        mix(name, voice)
        render(name, frames=60)
    elif args.action == "new":
        new_project(args.project)
    elif args.action == "storyboard":
        storyboard(args.project)
    elif args.action == "render":
        render(args.project, args.frames)


if __name__ == "__main__":
    main()
