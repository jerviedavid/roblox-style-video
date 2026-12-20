"""Append-only approved episode history and originality review."""

import json
from pathlib import Path

from .episode import validate_episode
from .originality import normalize_episode, review_originality


HISTORY_PATH = Path(__file__).resolve().parent / "episodes.json"


def load_history(path=HISTORY_PATH):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Approved episode history is missing: {path}")
    with path.open(encoding="utf-8") as source:
        history = json.load(source)
    if history.get("history_version") != 1 or not isinstance(history.get("episodes"), list):
        raise ValueError(f"Unsupported or malformed approved episode history: {path}")
    return history


def review_episode(episode, path=HISTORY_PATH, threshold=0.62):
    return review_originality(episode_identity(episode), load_history(path), threshold)


def approve_episode(episode, path=HISTORY_PATH, catalog=None):
    """Validate and append an explicitly approved specification; never silently replace history."""
    validate_episode(episode, catalog=catalog)
    history_path = Path(path)
    history = load_history(history_path)
    record = normalize_episode(episode)
    existing_ids = {entry.get("episode_id") for entry in history["episodes"]}
    if record["episode_id"] in existing_ids:
        raise ValueError(f"Episode id is already in approved history: {record['episode_id']}")
    history["episodes"].append(record)
    history_path.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record


def episode_identity(episode):
    return normalize_episode(episode)
