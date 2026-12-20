"""Internal editorial quality gate; results are not platform or monetization guarantees."""

import re

from .episode import EpisodeValidationError, validate_episode
from .history import episode_identity
from .hooks import score_hook
from .originality import review_originality


AGE_SENSITIVE_TERMS = {
    "blood", "cruel", "death", "die", "gun", "kill", "murder", "weapon",
    "terrifying", "nightmare", "torture",
}
MISLEADING_TITLE_PHRASES = {
    "you won't believe", "shocking", "secret they hide", "guaranteed",
    "instant cure", "this changes everything",
}
KNOWN_BRAND_TERMS = {
    "disney", "pokemon", "pokémon", "minecraft", "super mario", "sonic the hedgehog",
    "peppa pig", "paw patrol", "hello kitty",
}


def editorial_review(episode, history, catalog):
    findings = []
    try:
        validation = validate_episode(episode, catalog=catalog)
    except EpisodeValidationError as error:
        return {
            "status": "revise",
            "findings": [{"level": "blocker", "check": "episode_schema", "message": item}
                         for item in error.errors],
            "monetization_note": "Internal editorial review only; it is not legal advice or a platform monetization verdict.",
        }

    identity = episode_identity(episode)
    originality = review_originality(identity, history)
    score = score_hook(episode["hook"]["ratings"])["score"]
    _finding(findings, score >= 65, "hook_effectiveness",
             f"Hook score is {score}/100; verify the visual promise is paid off on screen.",
             "warning" if score < 65 else "pass")
    _finding(findings, _story_has_progression(episode), "narrative_progression",
             "The specification has a goal, obstacles, character choice, reveal, climax, and resolution.",
             "warning")
    _finding(findings, _shots_have_visual_action(episode), "visual_storytelling",
             "Every shot has a narrative purpose; verify the story remains understandable with audio muted.",
             "warning")
    if originality["most_similar"]:
        match = originality["most_similar"]
        _finding(findings, not match["above_threshold"], "originality",
                 f"Highest similarity is {match['similarity_score']}% against {match['title']}; "
                 "compare story mechanics and revise if this is a superficial variation.",
                 "warning")
    else:
        _finding(findings, True, "originality", "No approved episode history exists yet.", "pass")

    text = _episode_text(episode).lower()
    sensitive = sorted(term for term in AGE_SENSITIVE_TERMS if re.search(rf"\b{re.escape(term)}\b", text))
    _finding(findings, not sensitive, "age_appropriateness",
             "Potentially sensitive terms require adult editorial review: " + ", ".join(sensitive),
             "warning")
    title = episode["metadata"]["title"].lower()
    misleading = sorted(phrase for phrase in MISLEADING_TITLE_PHRASES if phrase in title)
    _finding(findings, not misleading, "title_and_thumbnail_integrity",
             "Potentially misleading title phrasing: " + ", ".join(misleading),
             "warning")
    branded = sorted(term for term in KNOWN_BRAND_TERMS if term in text)
    _finding(findings, not branded, "copyright_and_branding",
             "Possible third-party brand/character references need licensing and originality review: "
             + ", ".join(branded),
             "manual_review")
    audio = episode["audio"]
    duration_seconds = validation["duration_seconds"]
    words = len(re.findall(r"\b[\w'-]+\b", audio.get("narration", "")))
    rate = words / duration_seconds if duration_seconds else 0
    rate_ok = not words or 1.0 <= rate <= 4.2
    _finding(findings, rate_ok, "audio_pacing",
             f"Narration density is {rate:.2f} words per second; a listening pass and audio-mix QA remain required.",
             "warning" if not rate_ok else "manual_review")
    _finding(findings, True, "audio_quality",
             "Check intelligibility, loudness, clipping, SFX masking, and sync in the final mix.",
             "manual_review")
    _finding(findings, True, "asset_licensing",
             "Confirm ownership/license for every source audio or media asset; code capability alone does not grant rights.",
             "manual_review")
    _finding(findings, True, "platform_quality",
             "Passing this internal gate does not guarantee YouTube or Facebook distribution or monetization.",
             "manual_review")

    levels = {item["level"] for item in findings}
    status = "revise" if "blocker" in levels or any(
        item["level"] == "warning" and item["check"] in {"originality", "age_appropriateness"}
        for item in findings
    ) else "pass_with_manual_review"
    return {
        "status": status,
        "hook_score": score,
        "duration_seconds": duration_seconds,
        "originality": originality,
        "findings": findings,
        "monetization_note": "Passing this internal editorial gate is not a guarantee of monetization, policy compliance, or distribution.",
    }


def _story_has_progression(episode):
    story = episode["story"]
    return bool(
        story.get("motivation") and story.get("conflict") and story.get("turning_points")
        and story.get("twist") and story.get("resolution") and episode["ending"].get("final_moment")
    )


def _shots_have_visual_action(episode):
    return all(
        shot.get("purpose") and (shot.get("blocking") or shot.get("effects") or shot.get("world_state"))
        for shot in episode["shots"]
    )


def _episode_text(episode):
    return " ".join([
        episode["metadata"]["title"],
        *[str(value) for value in episode["story"].values()],
        *[str(value) for value in episode["ending"].values()],
        *[line.get("line", "") for line in episode["audio"].get("dialogue", [])],
        *[shot.get("narration", "") for shot in episode["shots"]],
        *[line.get("line", "") for shot in episode["shots"] for line in shot.get("dialogue", [])],
    ])


def _finding(findings, passed, check, message, fail_level):
    if passed:
        findings.append({"level": "pass", "check": check, "message": message})
    else:
        findings.append({"level": fail_level, "check": check, "message": message})
