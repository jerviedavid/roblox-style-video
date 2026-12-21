"""Build and render Snx-style Blender shorts using the locally downloaded skill."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

from asset_catalog import write_catalog


ROOT = Path(__file__).resolve().parents[2]
PIPELINE = Path(__file__).resolve().parent
DEFAULT_WORKSPACE = PIPELINE / "workspace"
DEFAULT_SKILL_ROOT = (
    ROOT
    / "skills"
    / "dskills"
    / "rskill2"
    / "snx-style-skills-main"
    / "snx-style-skills-main"
)
DEFAULT_ASSETS = ROOT / "skills" / "dskills" / "rskill2"
NATIVE_BLENDER = "blender.exe" if os.name == "nt" else "blender"


def absolute(path):
    return Path(path).expanduser().resolve()


def config_path(value):
    return absolute(value) if value else DEFAULT_WORKSPACE / "snx_config.json"


def skill_scripts(value=None):
    root = absolute(value or os.environ.get("SNX_SKILL_ROOT") or DEFAULT_SKILL_ROOT)
    candidates = (root, root / "snx-style")
    for candidate in candidates:
        scripts = candidate / "scripts"
        if (scripts / "setup_check.py").is_file() and (scripts / "build_scene.py").is_file():
            return candidate, scripts
    raise FileNotFoundError(
        f"Could not find snx-style/scripts under {root}. "
        "Pass --skill-root or set SNX_SKILL_ROOT to the downloaded skill folder."
    )


def load_config(path):
    if not path.is_file():
        raise FileNotFoundError(f"Pipeline config not found: {path}. Run the init command first.")
    with path.open(encoding="utf-8") as source:
        config = json.load(source)
    if not isinstance(config, dict):
        raise ValueError(f"Pipeline config must contain a JSON object: {path}")
    if not config.get("project_dir"):
        raise ValueError(f"Set project_dir in {path} before running the pipeline.")
    return config


def project_dir(config):
    return absolute(config["project_dir"])


def python_executable(config):
    venv = project_dir(config) / ".venv"
    executable = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return executable if executable.is_file() else Path(sys.executable)


def runtime_env(config_file, extra=None):
    env = os.environ.copy()
    env["SNX_CONFIG"] = str(config_file)
    if extra:
        env.update(extra)
    return env


def run(command, *, env=None, cwd=None):
    print("+", subprocess.list2cmdline([str(part) for part in command]), flush=True)
    subprocess.run([str(part) for part in command], check=True, env=env, cwd=cwd)


def blender_executable(config, selected_config):
    configured = config.get("blender")
    if configured:
        candidate = absolute(configured)
        if candidate.is_file():
            return candidate
        if configured == "blender":
            found = shutil.which(NATIVE_BLENDER) or shutil.which("blender")
            if found:
                return Path(found)
        raise FileNotFoundError(f"Configured Blender executable does not exist: {configured}")
    found = shutil.which(NATIVE_BLENDER) or shutil.which("blender")
    if found:
        return Path(found)
    raise FileNotFoundError(
        "Blender 4.2 or newer was not found. Install Blender or set its full path "
        f"in {selected_config}."
    )


def run_setup_check(config_file, scripts):
    result = subprocess.run(
        [python_executable(load_config(config_file)), str(scripts / "setup_check.py"), str(config_file)],
        env=runtime_env(config_file),
        check=False,
    )
    if result.returncode:
        raise SystemExit(result.returncode)


def checked_input(path, label):
    result = absolute(path)
    if not result.is_file():
        raise FileNotFoundError(f"{label} file does not exist: {result}")
    return result


def validate_frames(start, end):
    if start < 1:
        raise ValueError("--start-frame must be at least 1")
    if end < start:
        raise ValueError("--end-frame must be greater than or equal to --start-frame")


def safe_name(name):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError("Video name must contain only letters, numbers, '-' or '_'")
    return name


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def config_fingerprint(config):
    encoded = json.dumps(config, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def build_scene(config_file, config, scripts, blender, scene, name, seconds=None):
    if scene is None:
        scene = scripts / "examples" / "scene_town.py"
    scene = checked_input(scene, "Scene script")
    destination = project_dir(config) / "builds" / safe_name(name) / str(time.time_ns())
    destination.mkdir(parents=True, exist_ok=True)
    crowd_count = config.get("crowd_count", 48)
    if isinstance(crowd_count, bool) or not isinstance(crowd_count, int) or crowd_count < 0:
        raise ValueError("crowd_count must be a non-negative integer.")
    extra = {"BD_OUT": str(destination) + os.sep, "BD_CROWD": str(crowd_count)}
    if seconds is not None:
        if seconds <= 0:
            raise ValueError("--seconds must be positive")
        extra["BD_SECONDS"] = str(seconds)
    run(
        [
            blender,
            "--background",
            "--python",
            scripts / "build_scene.py",
            "--",
            scene,
            destination,
        ],
        env=runtime_env(config_file, extra),
    )
    blends = sorted(destination.glob("*.blend"), key=lambda file: file.stat().st_mtime_ns)
    if not blends:
        raise RuntimeError(f"Scene build finished without producing a .blend file in {destination}")
    blend = blends[-1]
    print(f"Built scene: {blend}")
    return blend


def validate_camera(config_file, config, scripts, blender, blend, start, end, name):
    skill_root = scripts.parent
    camera_script = skill_root.parent / "snx-style-camera-movement" / "scripts" / "mod_camqa.py"
    checks = project_dir(config) / "checks"
    checks.mkdir(parents=True, exist_ok=True)
    if not camera_script.is_file():
        raise FileNotFoundError("The Snx camera-movement skill must be installed beside snx-style.")
    camera_report = checks / f"{name}_camera.md"
    command = [blender, "--background", blend, "--python", camera_script, "--", camera_report]
    if start is not None and end is not None:
        command.extend((start, end))
    run(command, env=runtime_env(config_file))
    return camera_report


def validate_scene(config_file, config, scripts, blender, blend, start, end, name):
    skill_root = scripts.parent
    bug_scripts = skill_root.parent / "snx-style-3d-bugs-check" / "scripts"
    intersect_script = bug_scripts / "check_intersect.py"
    hit_sheet_script = bug_scripts / "hit_sheet.py"
    compose_script = bug_scripts / "hit_sheet_compose.py"
    if not all(script.is_file() for script in (intersect_script, hit_sheet_script, compose_script)):
        raise FileNotFoundError("The complete Snx 3D bug-check skill must be installed beside snx-style.")

    camera_report = validate_camera(config_file, config, scripts, blender, blend, start, end, name)
    checks = project_dir(config) / "checks"
    checks.mkdir(parents=True, exist_ok=True)
    intersect_report = checks / f"{name}_intersections.json"
    run(
        [
            blender,
            "--background",
            "--python",
            intersect_script,
            "--",
            blend,
            6,
            intersect_report,
        ],
        env=runtime_env(config_file),
    )
    with intersect_report.open(encoding="utf-8") as source:
        issues = json.load(source)
    if issues:
        hit_dir = checks / f"{name}_intersection_hits"
        hit_sheet = checks / f"{name}_intersection_hits.jpg"
        run(
            [
                blender,
                "--background",
                blend,
                "--python",
                hit_sheet_script,
                "--",
                blend,
                intersect_report,
                hit_dir,
            ],
            env=runtime_env(config_file),
        )
        run(
            [python_executable(config), compose_script, hit_dir, hit_sheet],
            env=runtime_env(config_file),
        )
        examples = ", ".join(f"{row.get('a')} / {row.get('b')}" for row in issues[:5])
        raise RuntimeError(
            f"3D intersection check found {len(issues)} issue(s): {examples}. "
            f"Review {intersect_report} and {hit_sheet}, fix the scene, then rerun."
        )
    print(f"Automated camera and intersection checks passed. Reports: {camera_report}, {intersect_report}")


def render_and_assemble(
    config_file,
    config,
    scripts,
    blender,
    blend,
    audio,
    words,
    name,
    start,
    end,
    quality,
):
    fps = int(config.get("fps", 60))
    frames_dir = (
        project_dir(config)
        / "frames"
        / f"{name}_{sha256(blend)[:12]}_{config_fingerprint(config)[:8]}_{quality}_{start}-{end}"
    )
    frames_dir.mkdir(parents=True, exist_ok=True)
    if quality == "preview":
        percentage = config.get("preview_resolution_percent", 50)
        if isinstance(percentage, bool) or not isinstance(percentage, int) or not 1 <= percentage <= 100:
            raise ValueError("preview_resolution_percent must be an integer from 1 to 100.")
        step = config.get("preview_frame_step", 1)
        if isinstance(step, bool) or not isinstance(step, int) or step < 1:
            raise ValueError("preview_frame_step must be a positive integer.")
        renderer = PIPELINE / "render_preview.py"
        render_args = [start, end, step, frames_dir, percentage]
    else:
        renderer = scripts / "render_frames.py"
        render_args = [start, end, 1, frames_dir, "final16nb", 100]
    run(
        [
            blender,
            "--background",
            blend,
            "--python",
            renderer,
            "--",
            *render_args,
        ],
        env=runtime_env(config_file),
    )

    root = project_dir(config)
    output_dir = root / ("reviews" if quality == "preview" else "renders")
    output_dir.mkdir(parents=True, exist_ok=True)
    video = output_dir / (f"{name}_preview.mp4" if quality == "preview" else f"{name}.mp4")
    captioned = output_dir / f"{name}_{quality}_captioned.mp4"
    run(
        [
            python_executable(config),
            scripts / "assemble_seg.py",
            captioned,
            start,
            end,
            words,
            frames_dir,
        ],
        env=runtime_env(config_file),
    )
    run(
        [
            python_executable(config),
            scripts / "assemble_seg.py",
            "--join",
            video,
            audio,
            start,
            captioned,
        ],
        env=runtime_env(config_file),
    )
    print(f"Video ready: {video}")
    return video, frames_dir


def init(args):
    skill_root, _ = skill_scripts(args.skill_root)
    path = config_path(args.config)
    if path.exists() and not args.force:
        raise FileExistsError(f"Config already exists: {path}. Use --force to replace it.")
    assets = absolute(args.assets_dir or DEFAULT_ASSETS)
    project = absolute(args.project_dir or (DEFAULT_WORKSPACE / "project"))
    project.mkdir(parents=True, exist_ok=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    config = {
        "project_dir": str(project),
        "assets_dir": str(assets),
        "rig_blend": "",
        "faces_dir": "",
        "blender": shutil.which(NATIVE_BLENDER) or shutil.which("blender") or "",
        "ffmpeg": shutil.which("ffmpeg") or "ffmpeg",
        "gpu": "auto",
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "crowd_count": 48,
        "preview_resolution_percent": 50,
        "preview_frame_step": 1,
    }
    with path.open("w", encoding="utf-8", newline="\n") as output:
        json.dump(config, output, indent=2)
        output.write("\n")
    print(f"Snx config created: {path}")
    print(f"Skill source: {skill_root}")
    print(f"Assets folder: {assets}")
    print("Edit blender/rig_blend/faces_dir as needed, then run the check command.")


def setup(config_file, config, scripts):
    venv = project_dir(config) / ".venv"
    executable = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not executable.is_file():
        run([sys.executable, "-m", "venv", venv])
    run(
        [
            executable,
            "-m",
            "pip",
            "install",
            "-r",
            PIPELINE / "requirements.txt",
        ]
    )
    run_setup_check(config_file, scripts)


def prepare_assets(args):
    assets = absolute(args.assets_dir or DEFAULT_ASSETS)
    archives = (
        ("ual1", "animation_quaternius_Universal_Animation_Library[Standard].zip"),
        ("ual2", "animation_quaternius_Universal_Animation_Library_2[Standard].zip"),
        ("kaykit", "animation_kaykit_KayKit_Character_Animations_1.1_Free.zip"),
    )
    found = 0
    for asset_name, archive_name in archives:
        matches = [file for file in assets.rglob("*.zip") if file.name == archive_name]
        if not matches:
            print(f"Not found (optional): {archive_name}")
            continue
        if len(matches) > 1:
            raise RuntimeError(f"Found multiple copies of {archive_name}; keep one in the asset folder.")
        archive = matches[0]
        destination = assets / "_snx_extracted" / asset_name
        destination.mkdir(parents=True, exist_ok=True)
        root = destination.resolve()
        with zipfile.ZipFile(archive) as package:
            for entry in package.infolist():
                target = (destination / entry.filename).resolve()
                try:
                    target.relative_to(root)
                except ValueError as error:
                    raise ValueError(f"Unsafe archive path in {archive}: {entry.filename}") from error
                if entry.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with package.open(entry) as source, target.open("wb") as output:
                        shutil.copyfileobj(source, output)
        found += 1
        print(f"Extracted {archive.name} -> {destination}")
    print(f"Prepared {found} of {len(archives)} optional animation libraries in {assets / '_snx_extracted'}.")


def audit_assets(args):
    assets = absolute(args.assets_dir or DEFAULT_ASSETS)
    output = absolute(args.output or (DEFAULT_WORKSPACE / "asset_catalog.json"))
    catalog = write_catalog(assets, output)
    print(
        f"Audited {catalog['asset_count']} assets: "
        f"{catalog['directly_consumable_count']} directly consumable, "
        f"{catalog['archive_count']} archives, {catalog['invalid_count']} invalid."
    )
    print(f"License blockers: {catalog['license_blocker_count']}")
    print(f"GitHub large-file blockers: {catalog['large_file_blocker_count']}")
    print(f"Pipeline compatibility blockers: {catalog['pipeline_blocker_count']}")
    print(f"Catalog: {output}")
    if args.strict and catalog["push_blockers"]:
        raise SystemExit(
            "Asset audit failed: "
            + ", ".join(catalog["push_blockers"])
        )


def add_runtime_options(parser):
    parser.add_argument("--config", help="Path to snx_config.json")
    parser.add_argument("--skill-root", help="Downloaded snx-style-skills-main folder")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)

    initialize = actions.add_parser("init", help="Create an isolated config for this local skill/assets bundle")
    initialize.add_argument("--config", help="Config file to create")
    initialize.add_argument("--assets-dir", help="Folder containing the extracted HDRIs, textures, and downloads")
    initialize.add_argument("--project-dir", help="Folder where builds, renders, and checks are written")
    initialize.add_argument("--skill-root", help="Downloaded snx-style-skills-main folder")
    initialize.add_argument("--force", action="store_true", help="Replace the selected config file")

    check = actions.add_parser("check", help="Run the Snx skill's official dependency and asset check")
    add_runtime_options(check)

    setup_command = actions.add_parser("setup", help="Create an isolated Python environment and check requirements")
    add_runtime_options(setup_command)

    prepare = actions.add_parser("prepare-assets", help="Extract the nested optional animation libraries")
    prepare.add_argument("--assets-dir", help="Folder containing the extracted rskill2 downloads")

    audit = actions.add_parser("audit-assets", help="Validate and catalog assets for pipeline and GitHub use")
    audit.add_argument("--assets-dir", help="Folder containing the rskill2 downloads")
    audit.add_argument("--output", help="Catalog JSON output path")
    audit.add_argument(
        "--strict",
        action="store_true",
        help="Fail for invalid/unsupported files, unknown licenses, or files at least 50 MiB",
    )

    build = actions.add_parser("build", help="Build a Blender scene without rendering it")
    add_runtime_options(build)
    build.add_argument("--scene", help="Scene script; defaults to the included town example")
    build.add_argument("--name", default="short", help="Build folder name")
    build.add_argument("--seconds", type=float, help="Override the example scene duration")

    generate = actions.add_parser("generate", help="Render a captioned, narrated preview or final video")
    add_runtime_options(generate)
    generate.add_argument("--name", default="short", help="Output video name")
    generate.add_argument("--scene", help="Scene script for a preview build (defaults to the town example)")
    generate.add_argument("--blend", help="Reuse a previously built .blend scene")
    generate.add_argument("--audio", required=True, help="Recorded narration audio file")
    generate.add_argument("--words", required=True, help="Word timing JSON for one-word captions")
    generate.add_argument("--start-frame", type=int, default=1)
    generate.add_argument("--end-frame", type=int, required=True)
    generate.add_argument("--seconds", type=float, help="Override the example scene duration when building")
    generate.add_argument("--quality", choices=("preview", "final"), default="preview")
    generate.add_argument(
        "--approve-preview",
        action="store_true",
        help="Confirm that you reviewed the matching preview before starting the final render",
    )
    generate.add_argument("--publish-ready", action="store_true", help="Create the clean YouTube export and compliance evidence for a final render")
    generate.add_argument("--title", help="Episode title used in the production record")
    generate.add_argument("--premise", help="Original story premise used in the production record")
    generate.add_argument("--script", help="Path to the original script")
    generate.add_argument("--storyboard", help="Path to the approved storyboard")
    generate.add_argument("--story-date", help="Verified story creation date, YYYY-MM-DD")
    generate.add_argument("--watermark-reviewed", action="store_true", help="Human confirmed no known third-party watermark or platform UI")
    generate.add_argument("--creative-contribution", action="store_true", help="Human confirmed the episode has a distinct creative contribution")
    generate.add_argument("--distinct-narrative", action="store_true", help="Human confirmed the episode has a distinct narrative")
    generate.add_argument("--repetitive-pattern-reviewed", action="store_true", help="Human/editorial repetitive-pattern review completed")
    generate.add_argument("--human-review", action="store_true", help="Human reviewer approved the final publishing workflow")
    args = parser.parse_args()

    if args.action == "init":
        init(args)
        return
    if args.action == "prepare-assets":
        prepare_assets(args)
        return
    if args.action == "audit-assets":
        audit_assets(args)
        return

    path = config_path(args.config)
    config = load_config(path)
    _, scripts = skill_scripts(args.skill_root)
    if args.action == "setup":
        setup(path, config, scripts)
        return
    if args.action == "check":
        run_setup_check(path, scripts)
        return

    run_setup_check(path, scripts)
    blender = blender_executable(config, path)

    if args.action == "build":
        name = safe_name(args.name)
        blend = build_scene(path, config, scripts, blender, args.scene, name, args.seconds)
        validate_camera(path, config, scripts, blender, blend, None, None, name)
        return

    name = safe_name(args.name)
    validate_frames(args.start_frame, args.end_frame)
    audio = checked_input(args.audio, "Narration")
    words = checked_input(args.words, "Word-timing")
    blend = absolute(args.blend) if args.blend else None
    if blend is not None and not blend.is_file():
        raise FileNotFoundError(f"Blender scene does not exist: {blend}")

    review_manifest = project_dir(config) / "reviews" / f"{name}_preview.json"
    if args.quality == "final":
        if not blend:
            raise ValueError("Final renders require --blend so they use the exact scene you reviewed.")
        if not args.approve_preview:
            raise ValueError("Review the preview first, then pass --approve-preview for the final render.")
        if not review_manifest.is_file():
            raise FileNotFoundError(f"No preview record found at {review_manifest}; render a preview first.")
        with review_manifest.open(encoding="utf-8") as source:
            reviewed = json.load(source)
        expected = {
            "blend_sha256": sha256(blend),
            "audio_sha256": sha256(audio),
            "words_sha256": sha256(words),
            "start_frame": args.start_frame,
            "end_frame": args.end_frame,
            "config_sha256": config_fingerprint(config),
        }
        changed = [key for key, value in expected.items() if reviewed.get(key) != value]
        if changed:
            raise ValueError(
                "The preview does not match the final inputs (" + ", ".join(changed) + "). "
                "Render and review a new preview before the final."
            )
        validate_scene(path, config, scripts, blender, blend, args.start_frame, args.end_frame, name)
    elif blend is None:
        blend = build_scene(path, config, scripts, blender, args.scene, name, args.seconds)

    if args.quality == "preview":
        validate_camera(path, config, scripts, blender, blend, args.start_frame, args.end_frame, name)

    video, frames_dir = render_and_assemble(
        path,
        config,
        scripts,
        blender,
        blend,
        audio,
        words,
        name,
        args.start_frame,
        args.end_frame,
        args.quality,
    )
    if args.quality == "final" and args.publish_ready:
        compliance_dir = project_dir(config) / "08_ypp_evidence"
        compliance_dir.mkdir(parents=True, exist_ok=True)
        orientation = "landscape" if int(config.get("width", 1080)) > int(config.get("height", 1920)) else "vertical"
        youtube_video = compliance_dir / f"{name}_youtube.mp4"
        run([
            python_executable(config), PIPELINE / "compliance" / "youtube_export.py",
            "--input", video, "--output", youtube_video, "--config", path,
            "--orientation", orientation, "--fps", int(config.get("fps", 30)),
        ])
        validation = compliance_dir / "export_validation.json"
        run([
            python_executable(config), PIPELINE / "compliance" / "export_validator.py",
            "--input", youtube_video, "--expected-path", youtube_video,
            "--width", 1920 if orientation == "landscape" else 1080,
            "--height", 1080 if orientation == "landscape" else 1920,
            "--fps", int(config.get("fps", 30)), "--watermark-review", "--output", validation,
        ])
        run([
            python_executable(config), PIPELINE / "compliance" / "production_record.py",
            "--episode-id", name, "--title", args.title or name, "--premise", args.premise or "",
            "--script", args.script or "", "--storyboard", args.storyboard or "", "--story-date", args.story_date or "",
            "--blend", blend, "--scene-script", args.scene or "", "--audio", audio, "--words", words,
            "--final-video", youtube_video, "--config", path, "--review-manifest", review_manifest,
            "--output", compliance_dir / "production_record.json",
        ])
        evidence_args = [python_executable(config), PIPELINE / "compliance" / "evidence_collector.py", "--episode-dir", compliance_dir]
        if args.script:
            evidence_args += ["--script", args.script]
        if args.storyboard:
            evidence_args += ["--storyboard", args.storyboard]
        if blend:
            evidence_args += ["--blender", blend]
        if args.scene:
            evidence_args += ["--scene-script", args.scene]
        evidence_args += ["--audio", audio, "--timeline", words, "--validation", validation]
        run(evidence_args)
        preflight_args = [
            python_executable(config), PIPELINE / "compliance" / "preflight_check.py",
            "--episode-dir", compliance_dir, "--production-record", compliance_dir / "production_record.json",
            "--licensing-register", PIPELINE / "compliance" / "asset_licensing_register.json",
            "--validation-report", validation,
        ]
        if args.script:
            preflight_args += ["--script", args.script]
        if args.storyboard:
            preflight_args += ["--storyboard", args.storyboard]
        preflight_args += ["--blend", blend, "--audio", audio, "--final-video", youtube_video]
        if args.watermark_reviewed:
            preflight_args += ["--no-watermarks"]
        if args.creative_contribution:
            preflight_args += ["--creative-contribution"]
        if args.distinct_narrative:
            preflight_args += ["--distinct-narrative"]
        if args.repetitive_pattern_reviewed:
            preflight_args += ["--repetitive-pattern-review"]
        if args.human_review:
            preflight_args += ["--human-review"]
        run(preflight_args)
        print(f"Publishing compliance evidence: {compliance_dir}")
    if args.quality == "preview":
        sheet = video.parent / f"{name}_contact_sheet.jpg"
        run(
            [
                python_executable(config),
                PIPELINE / "contact_sheet.py",
                frames_dir,
                sheet,
            ],
            env=runtime_env(path),
        )
        manifest = {
            "blend_sha256": sha256(blend),
            "audio_sha256": sha256(audio),
            "words_sha256": sha256(words),
            "start_frame": args.start_frame,
            "end_frame": args.end_frame,
            "config_sha256": config_fingerprint(config),
            "blend": str(blend),
            "video": str(video),
            "contact_sheet": str(sheet),
        }
        with review_manifest.open("w", encoding="utf-8", newline="\n") as output:
            json.dump(manifest, output, indent=2)
            output.write("\n")
        print(f"Review the preview video and contact sheet before a final render: {video}, {sheet}")


if __name__ == "__main__":
    main()
