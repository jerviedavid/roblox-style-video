from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import sha256, write_json


def record(path: Path, base: Path) -> dict:
    path = path.expanduser()
    return {"path": str(path), "relative_path": str(path.relative_to(base)).replace("\\", "/") if path.is_relative_to(base) else str(path), "exists": path.is_file() or path.is_dir(), "sha256": sha256(path) if path.is_file() else None}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a relative evidence index for an Snx episode")
    parser.add_argument("--episode-dir", required=True)
    parser.add_argument("--base-dir", help="Index base; defaults to repository root")
    parser.add_argument("--script", action="append", default=[])
    parser.add_argument("--storyboard", action="append", default=[])
    parser.add_argument("--asset-manifest", action="append", default=[])
    parser.add_argument("--blender", action="append", default=[])
    parser.add_argument("--scene-script", action="append", default=[])
    parser.add_argument("--animation", action="append", default=[])
    parser.add_argument("--audio", action="append", default=[])
    parser.add_argument("--timeline", action="append", default=[])
    parser.add_argument("--render-log", action="append", default=[])
    parser.add_argument("--validation", action="append", default=[])
    parser.add_argument("--screen-recording", action="append", default=[], help="Manually captured evidence reference; never generated automatically")
    args = parser.parse_args()

    episode_dir = Path(args.episode_dir).expanduser().resolve()
    base = Path(args.base_dir).expanduser().resolve() if args.base_dir else Path(__file__).resolve().parents[3]
    categories = {
        "original_scripts": args.script,
        "storyboards": args.storyboard,
        "asset_manifests": args.asset_manifest,
        "blender_project_files": args.blender,
        "scene_generation_scripts": args.scene_script,
        "animation_references": args.animation,
        "audio_source_records": args.audio,
        "editing_timelines": args.timeline,
        "render_logs": args.render_log,
        "validation_reports": args.validation,
        "manual_screen_recordings": args.screen_recording,
    }
    index = {"episode_dir": str(episode_dir), "base_dir": str(base), "categories": {}}
    for category, values in categories.items():
        index["categories"][category] = [record(Path(value).resolve(), base) for value in values]

    output = episode_dir / "evidence_index.json"
    write_json(output, index)

    md = episode_dir / "evidence_index.md"
    lines = ["# Production Evidence Index", "", "Only evidence that already exists is listed as available. Large source files should remain outside Git; use relative references to the original project paths."]
    for category, values in index["categories"].items():
        lines += ["", f"## {category.replace('_', ' ').title()}"]
        if not values:
            lines.append("- No records supplied")
        for value in values:
            status = "available" if value["exists"] else "missing"
            checksum = f" (`sha256:{value['sha256']}`)" if value["sha256"] else ""
            lines.append(f"- `{value['relative_path']}` — {status}{checksum}")
    md.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(output)
    print(md)


if __name__ == "__main__":
    main()
