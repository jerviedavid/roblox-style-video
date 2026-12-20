from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from common import git_commit, git_dirty, sha256, write_json


PIPELINE = Path(__file__).resolve().parent.parent
ROOT = PIPELINE.parents[1]


def find_existing(paths: list[str | Path]) -> list[dict]:
    result = []
    for value in paths:
        if not value:
            continue
        path = Path(value).expanduser()
        if not path.is_absolute():
            path = (ROOT / path).resolve()
        result.append({"path": str(path), "exists": path.is_file() or path.is_dir(), "sha256": sha256(path) if path.is_file() else None})
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a reproducible Snx episode production record")
    parser.add_argument("--episode-id", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--premise", default="")
    parser.add_argument("--script")
    parser.add_argument("--storyboard")
    parser.add_argument("--story-date", help="Verified story creation date, YYYY-MM-DD")
    parser.add_argument("--blend")
    parser.add_argument("--scene-script")
    parser.add_argument("--audio")
    parser.add_argument("--words")
    parser.add_argument("--music")
    parser.add_argument("--sound-effects")
    parser.add_argument("--final-video")
    parser.add_argument("--config")
    parser.add_argument("--review-manifest")
    parser.add_argument("--ffmpeg-command", action="append", default=[])
    parser.add_argument("--character-asset", action="append", default=[])
    parser.add_argument("--environment-asset", action="append", default=[])
    parser.add_argument("--prop-asset", action="append", default=[])
    parser.add_argument("--animation-reference", action="append", default=[])
    parser.add_argument("--asset-source", action="append", default=[])
    parser.add_argument("--license-reference", action="append", default=[])
    parser.add_argument("--output", help="Default: project/08_ypp_evidence/production_record.json")
    args = parser.parse_args()

    if args.output:
        output = Path(args.output).expanduser().resolve()
    else:
        project = ROOT / "pipelines" / "snx-rskill2" / "workspace" / "project"
        output = project / "08_ypp_evidence" / "production_record.json"

    config_path = Path(args.config).resolve() if args.config else PIPELINE / "workspace" / "snx_config.json"
    config = json.loads(config_path.read_text(encoding="utf-8")) if config_path.is_file() else {}

    important = [args.script, args.storyboard, args.blend, args.scene_script, args.audio, args.words, args.music, args.sound_effects, args.final_video, args.config, args.review_manifest]
    record = {
        "episode_id": args.episode_id,
        "episode_title": args.title,
        "story_premise": args.premise,
        "original_script_path": args.script,
        "storyboard_path": args.storyboard,
        "story_creation_date": args.story_date,
        "character_asset_ids": args.character_asset,
        "environment_asset_ids": args.environment_asset,
        "prop_asset_ids": args.prop_asset,
        "asset_source_paths": args.asset_source,
        "asset_license_references": args.license_reference,
        "license_verification_status": "PENDING_VERIFICATION",
        "animation_references": args.animation_reference,
        "blender_project_path": args.blend,
        "scene_generation_scripts": [args.scene_script] if args.scene_script else [],
        "camera_and_lighting_settings": {},
        "narration": {"source": args.audio, "word_timing_path": args.words},
        "music_and_sound_effects": {"music": args.music, "sound_effects": args.sound_effects},
        "editing_and_assembly_scripts": [str(PIPELINE / "pipeline.py")],
        "ffmpeg_command_history": args.ffmpeg_command,
        "render_settings": {"fps": config.get("fps"), "width": config.get("width"), "height": config.get("height")},
        "final_export_path": args.final_video,
        "export_metadata": {},
        "sha256_checksums": {str(value): sha256(Path(value).resolve()) for value in important if value and Path(value).expanduser().is_file()},
        "pipeline_version": "snx-rskill2",
        "git_commit": git_commit(ROOT),
        "git_dirty": git_dirty(ROOT),
        "review_status": "DRAFT",
    }
    write_json(output, record)
    print(output)


if __name__ == "__main__":
    main()
