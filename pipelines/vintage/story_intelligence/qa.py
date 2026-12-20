"""Structured automated QA for Vintage episode production attempts."""

from pathlib import Path

from .episode import EpisodeValidationError, validate_episode
from .editorial import editorial_review


def qa_episode(episode, catalog, history=None, preview_output=None,
               render_error=None, audio_duration=None):
    findings = []
    try:
        validation = validate_episode(episode, catalog=catalog, audio_duration_seconds=audio_duration)
        _finding(findings, "schema", "pass", "Episode passes the declared JSON and renderer capability checks.")
    except EpisodeValidationError as error:
        validation = None
        for message in error.errors:
            _finding(findings, "schema", "fail", message)

    if validation:
        story = episode["story"]
        shots = episode["shots"]
        characters = {item["id"] for item in episode["assets"]["characters"]}
        blocked_characters = {
            actor["character"] for shot in shots for actor in shot["blocking"]
        } - characters
        _finding(findings, "assets", "fail" if blocked_characters else "pass",
                 "Unknown character in shot: " + ", ".join(sorted(blocked_characters))
                 if blocked_characters else "All shot characters are declared assets.")

        ids = [shot["id"] for shot in shots]
        _finding(findings, "scene_references", "pass" if len(ids) == len(set(ids)) else "fail",
                 "Shot IDs are unique." if len(ids) == len(set(ids)) else "Duplicate shot IDs detected.")

        positions = [(actor["character"], tuple(actor["position"]), actor["action"])
                     for shot in shots for actor in shot["blocking"]]
        _finding(findings, "continuity", "pass" if positions else "warning",
                 "Character positions and actions are present for all blocked shots." if positions
                 else "No character blocking was found.")

        beat_ids = {beat["id"] for beat in episode["beats"]}
        payoff = episode["hook"]["payoff_beat_id"]
        _finding(findings, "hook", "pass" if payoff in beat_ids else "fail",
                 "Hook payoff beat is explicitly linked." if payoff in beat_ids
                 else "Hook payoff beat is missing.")

        repetition = len(set(str(item["camera"]["movement"]) for item in shots))
        _finding(findings, "repetition", "warning" if repetition == 1 and len(shots) > 1 else "pass",
                 "Every shot uses the same camera movement; review visual pacing."
                 if repetition == 1 and len(shots) > 1 else "Shot camera movements vary or are appropriately limited.")

        editorial = editorial_review(episode, history or {"episodes": []}, catalog)
        for item in editorial["findings"]:
            _finding(findings, f"editorial:{item['check']}", item["level"], item["message"])

    if render_error:
        _finding(findings, "render", "fail", f"Renderer failed: {render_error}")
    elif preview_output is not None:
        preview = Path(preview_output)
        if preview.is_file() and preview.stat().st_size > 0:
            _finding(findings, "render", "pass", f"Preview file exists and is non-empty: {preview}")
        else:
            _finding(findings, "render", "fail", "Preview output is missing or empty.")

    levels = {item["level"] for item in findings}
    if "fail" in levels:
        status = "fail"
    elif "warning" in levels or "manual_review" in levels:
        status = "warning"
    else:
        status = "pass"
    return {
        "status": status,
        "can_finalize": status != "fail",
        "findings": findings,
        "summary": {"pass": sum(item["level"] == "pass" for item in findings),
                    "warning": sum(item["level"] in ("warning", "manual_review") for item in findings),
                    "fail": sum(item["level"] == "fail" for item in findings)},
    }


def _finding(findings, check, level, message):
    findings.append({"check": check, "level": level, "message": message})
