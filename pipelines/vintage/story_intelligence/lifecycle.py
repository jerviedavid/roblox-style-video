"""Episode lifecycle and human approval record keeping."""

import json
import secrets
from datetime import datetime, timezone
from pathlib import Path


LIFECYCLE_DIR = Path(__file__).resolve().parent.parent / "workspace" / "planning" / "story-intelligence" / "productions"


STAGES = (
    "concept", "story", "production_script", "preview", "final_render_authorization",
)


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def create_record(topic, seconds, seed=None, base_dir=LIFECYCLE_DIR):
    episode_id = f"vintage-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"
    record = {
        "episode_id": episode_id,
        "topic": topic or "",
        "status": "generated",
        "lifecycle": "generated",
        "created_at": utc_now(),
        "updated_at": utc_now(),
        "seed": seed,
        "duration_seconds": seconds,
        "concepts": [],
        "selected_concept": None,
        "story_versions": [],
        "script_versions": [],
        "ai": {},
        "originality_reports": [],
        "editorial_reports": [],
        "asset_inventory": None,
        "renderer": {"status": "not_rendered", "configuration": None},
        "preview": {"status": "not_requested", "location": None, "qa": None},
        "qa_results": [],
        "approvals": {stage: {"status": "pending", "approved_at": None, "note": ""} for stage in STAGES},
        "final_render": {"status": "not_authorized", "location": None},
        "publication": {"status": "not_published", "location": None, "published_at": None},
    }
    directory = Path(base_dir) / episode_id
    directory.mkdir(parents=True, exist_ok=False)
    save_record(record, directory)
    return record, directory


def save_record(record, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    record["updated_at"] = utc_now()
    path = directory / "lifecycle.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def load_record(directory):
    directory = Path(directory)
    path = directory / "lifecycle.json"
    return json.loads(path.read_text(encoding="utf-8")), path


def update_record(directory, updates):
    record, path = load_record(directory)
    record.update(updates)
    record["updated_at"] = utc_now()
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def approve_stage(directory, stage, note=""):
    if stage not in STAGES:
        raise ValueError(f"Unknown approval stage: {stage}. Choices: {', '.join(STAGES)}")
    record, path = load_record(directory)
    record["approvals"][stage] = {
        "status": "approved", "approved_at": utc_now(), "note": note,
    }
    record["updated_at"] = utc_now()
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def reject_stage(directory, stage, reason=""):
    if stage not in STAGES:
        raise ValueError(f"Unknown approval stage: {stage}")
    record, path = load_record(directory)
    record["approvals"][stage] = {
        "status": "rejected", "approved_at": None, "note": reason,
    }
    record["updated_at"] = utc_now()
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def can_authorize_final_render(directory):
    record, _ = load_record(directory)
    required = ("concept", "story", "production_script", "preview")
    return all(record["approvals"][stage]["status"] == "approved" for stage in required)
