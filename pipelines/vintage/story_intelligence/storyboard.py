"""Render shot-by-shot storyboards from validated episode specifications."""

from pathlib import Path

from .episode import validate_episode


FPS = 30


def render_storyboard(episode, catalog=None):
    validate_episode(episode, catalog=catalog)
    meta = episode["metadata"]
    lines = [
        f"# {meta['title']} - Director's storyboard",
        "",
        f"**Runtime:** {meta['duration_frames']} frames / {meta['duration_frames'] / FPS:.2f}s at {FPS} fps",
        f"**Audience:** {meta['audience']}",
        f"**Environment:** {episode['assets']['environment']}",
        "",
        "All frame ranges are inclusive in this document; the JSON specification stores end frames as exclusive.",
        "",
    ]
    for shot in episode["shots"]:
        start, end = shot["start_frame"], shot["end_frame"]
        end_time = end / FPS
        start_time = start / FPS
        camera = shot["camera"]
        blocking = shot["blocking"]
        lines.extend([
            f"## {shot['id']} - frames {start}-{end - 1} ({start_time:.2f}-{end_time:.2f}s)",
            "",
            f"- **Duration:** {end - start} frames ({(end - start) / FPS:.2f}s)",
            f"- **Narrative purpose:** {shot['purpose']}",
            f"- **Camera:** {camera['angle']}; {camera['movement']}; "
            f"FOV {camera['fov']} to {camera['end_fov']}; "
            f"position {camera['position']} to {camera['end_position']}",
            f"- **Lighting:** {shot['lighting']['preset']}"
            + (f" to {shot['lighting']['to']}" if shot['lighting'].get("to") else ""),
            f"- **Depth of field:** focus {shot['depth_of_field']['focus']}, "
            f"strength {shot['depth_of_field']['cInf']}",
            f"- **Blocking:** {_format_blocking(blocking)}",
            f"- **Narration:** {shot['narration'] or '(none)'}",
            f"- **Dialogue:** {_format_dialogue(shot['dialogue'])}",
            f"- **Sound effects:** {', '.join(shot['sound_effects']) or '(none; cue sheet only)'}",
            f"- **Visual effects:** {_format_effects(shot['effects'])}",
            f"- **Transition:** {shot['transition']}",
            f"- **Continuity:** {'; '.join(shot['continuity']) or 'Maintain cast, prop, eyeline, and spatial continuity.'}",
            "",
        ])
    lines.extend([
        "## Editorial end check",
        "",
        f"- **Ending type:** {episode['ending']['type']}",
        f"- **Resolution:** {episode['ending']['resolution']}",
        f"- **Final moment:** {episode['ending']['final_moment']}",
        "- Review visual clarity with narration muted; this storyboard is not a render or a platform monetization guarantee.",
        "",
    ])
    return "\n".join(lines)


def write_storyboard(episode, destination, catalog=None):
    destination = Path(destination)
    if destination.exists():
        raise FileExistsError(f"Refusing to overwrite existing storyboard: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(render_storyboard(episode, catalog=catalog), encoding="utf-8")
    return destination


def _format_blocking(blocking):
    if not blocking:
        return "No character cards in frame."
    return "; ".join(
        f"{actor['character']} at {actor['position']}, {actor['expression']}, "
        f"{actor['action']}, arms {actor['left_pose']}/{actor['right_pose']}"
        for actor in blocking
    )


def _format_dialogue(dialogue):
    if not dialogue:
        return "(none)"
    return "; ".join(f"{line['speaker']}: {line['line']}" for line in dialogue)


def _format_effects(effects):
    if not effects:
        return "(none)"
    return "; ".join(
        f"{effect['effect']} at {effect['position']} "
        f"(frames {effect['start_frame']}-{effect['end_frame'] - 1})"
        for effect in effects
    )
