from __future__ import annotations

import argparse
import json
from pathlib import Path


def exists(value: str | None) -> bool:
    return bool(value and Path(value).expanduser().is_file())


def item(items: list[dict], name: str, status: str, detail: str) -> None:
    items.append({"name": name, "status": status, "detail": detail})


def main() -> None:
    parser = argparse.ArgumentParser(description="Human-review preflight for a Snx episode")
    parser.add_argument("--episode-dir", required=True)
    parser.add_argument("--production-record")
    parser.add_argument("--licensing-register")
    parser.add_argument("--validation-report")
    parser.add_argument("--script")
    parser.add_argument("--storyboard")
    parser.add_argument("--blend")
    parser.add_argument("--audio")
    parser.add_argument("--final-video")
    parser.add_argument("--human-review", action="store_true")
    parser.add_argument("--creative-contribution", action="store_true")
    parser.add_argument("--distinct-narrative", action="store_true")
    parser.add_argument("--no-watermarks", action="store_true")
    parser.add_argument("--repetitive-pattern-review", action="store_true", help="Acknowledge that an editor reviewed repetitive story-pattern risk")
    args = parser.parse_args()

    episode_dir = Path(args.episode_dir).expanduser().resolve()
    record_path = Path(args.production_record).resolve() if args.production_record else episode_dir / "production_record.json"
    licensing_path = Path(args.licensing_register).resolve() if args.licensing_register else episode_dir.parent / "asset_licensing_register.json"
    validation_path = Path(args.validation_report).resolve() if args.validation_report else episode_dir / "export_validation.json"

    items: list[dict] = []
    item(items, "original_story_and_script", "PASS" if exists(args.script) else "FAIL", "Original script file exists" if exists(args.script) else "Original script is missing")
    item(items, "storyboard", "PASS" if exists(args.storyboard) else "FAIL", "Storyboard exists" if exists(args.storyboard) else "Storyboard is missing")
    item(items, "character_and_asset_selection", "MANUAL_REVIEW", "Confirm character, environment, prop, and model selections are documented")
    if licensing_path.is_file():
        licensing = json.loads(licensing_path.read_text(encoding="utf-8"))
        outstanding = [
            asset.get("asset_name", "unnamed asset")
            for asset in licensing.get("assets", [])
            if asset.get("verification_status") in {"UNKNOWN", "PENDING_VERIFICATION", "RESTRICTED"}
        ]
        if outstanding:
            item(items, "external_asset_sources", "FAIL", "Licensing unresolved for: " + ", ".join(outstanding))
        else:
            item(items, "external_asset_sources", "PASS", "No UNKNOWN, PENDING_VERIFICATION, or RESTRICTED assets remain")
    else:
        item(items, "external_asset_sources", "FAIL", f"Asset licensing register missing: {licensing_path}")
    item(items, "music_and_audio_sources", "PASS" if exists(args.audio) else "FAIL", "Narration/audio file exists" if exists(args.audio) else "Narration/audio source is missing")
    item(items, "blender_scene", "PASS" if exists(args.blend) else "FAIL", "Blender project exists" if exists(args.blend) else "Blender project is missing")
    item(items, "pipeline_render", "PASS" if exists(args.final_video) else "FAIL", "Final video exists" if exists(args.final_video) else "Final video is missing")

    if validation_path.is_file():
        report = json.loads(validation_path.read_text(encoding="utf-8"))
        failed = [x for x in report.get("items", []) if x.get("status") == "FAIL"]
        item(items, "technical_validation", "FAIL" if failed else "PASS", f"{len(failed)} validation failure(s)" if failed else "No validation failures reported")
    else:
        item(items, "technical_validation", "FAIL", f"Validation report missing: {validation_path}")

    item(items, "watermarks_and_platform_ui", "PASS" if args.no_watermarks else "MANUAL_REVIEW", "Human check confirmed no known third-party watermarks/UI" if args.no_watermarks else "Full-video review is required; automated detection is not reliable")
    item(items, "creative_contribution", "PASS" if args.creative_contribution else "MANUAL_REVIEW", "Human reviewer confirmed distinct creative contribution" if args.creative_contribution else "Human review required")
    item(items, "distinct_narrative", "PASS" if args.distinct_narrative else "MANUAL_REVIEW", "Human reviewer confirmed a distinct narrative" if args.distinct_narrative else "Human review required")
    item(items, "repetitive_story_pattern_review", "PASS" if args.repetitive_pattern_review else "MANUAL_REVIEW", "Editorial pattern review completed" if args.repetitive_pattern_review else "Editorial review of repetitive patterns is required")
    item(items, "human_review", "PASS" if args.human_review else "MANUAL_REVIEW", "Human reviewer approved the episode" if args.human_review else "Final human approval is outstanding")

    if record_path.is_file():
        item(items, "production_record", "PASS", f"Production record found: {record_path}")
    else:
        item(items, "production_record", "FAIL", f"Production record missing: {record_path}")

    blocked = [x for x in items if x["status"] == "FAIL"]
    manual = [x for x in items if x["status"] == "MANUAL_REVIEW"]
    readiness = "BLOCKED" if blocked else ("NEEDS_MANUAL_REVIEW" if manual else "READY_FOR_REVIEW")

    report = {"episode_dir": str(episode_dir), "readiness": readiness, "items": items,
              "licensing_register": str(licensing_path), "production_record": str(record_path),
              "validation_report": str(validation_path)}
    output = episode_dir / "preflight_report.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    report_md = episode_dir / "COMPLIANCE_REPORT.md"
    lines = ["# Episode Compliance Report", "", f"**Internal status:** `{readiness}`", "", "| Check | Status | Detail |", "|---|---|---|"]
    for x in items:
        lines.append(f"| {x['name']} | {x['status']} | {x['detail']} |")
    lines += ["", "> Internal production status only. It does not represent YouTube monetization approval."]
    report_md.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(output)
    print(report_md)


if __name__ == "__main__":
    main()
