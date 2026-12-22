"""Episode specification validation and renderer capability checks."""

import json
import math
from pathlib import Path

from .catalog import environments, load_catalog
from .hooks import score_hook
from .schema import validate_json_schema


FPS = 30
REQUIRED_TOP_LEVEL = (
    "schema_version", "metadata", "story", "assets", "hook", "audio", "beats", "shots", "ending",
)
REQUIRED_STORY_FIELDS = (
    "premise", "genre", "archetype", "narrative_engine", "narrative_engine_id", "protagonist", "motivation",
    "conflict", "obstacle", "emotional_arc", "turning_points", "twist", "resolution",
    "ending_type", "narrative_structure", "visual_moments",
)


class EpisodeValidationError(ValueError):
    """Raised when an episode cannot be safely adapted to the current renderer."""

    def __init__(self, errors):
        self.errors = list(errors)
        super().__init__("Episode validation failed:\n- " + "\n- ".join(self.errors))


def load_episode(path):
    path = Path(path)
    with path.open(encoding="utf-8") as source:
        episode = json.load(source)
    if not isinstance(episode, dict):
        raise EpisodeValidationError(["episode JSON must contain an object"])
    return episode


def validate_episode(episode, catalog=None, audio_duration_seconds=None):
    """Validate schema essentials, asset use, coverage, hook payoff, and audio timing."""
    catalog = catalog or load_catalog()
    errors = validate_json_schema(episode)
    if errors:
        raise EpisodeValidationError(errors)
    errors = []
    _require_fields(episode, REQUIRED_TOP_LEVEL, "episode", errors)
    if errors:
        raise EpisodeValidationError(errors)
    if episode.get("schema_version") != 1:
        errors.append("schema_version must be 1")

    metadata = episode.get("metadata")
    story = episode.get("story")
    assets = episode.get("assets")
    hook = episode.get("hook")
    audio = episode.get("audio")
    beats = episode.get("beats")
    shots = episode.get("shots")
    ending = episode.get("ending")
    if not isinstance(metadata, dict):
        errors.append("metadata must be an object")
        metadata = {}
    if not isinstance(story, dict):
        errors.append("story must be an object")
        story = {}
    if not isinstance(assets, dict):
        errors.append("assets must be an object")
        assets = {}
    if not isinstance(hook, dict):
        errors.append("hook must be an object")
        hook = {}
    if not isinstance(audio, dict):
        errors.append("audio must be an object")
        audio = {}
    if not isinstance(beats, list):
        errors.append("beats must be an array")
        beats = []
    if not isinstance(shots, list):
        errors.append("shots must be an array")
        shots = []
    if not isinstance(ending, dict):
        errors.append("ending must be an object")
        ending = {}

    _require_fields(metadata, ("episode_id", "title", "fps", "duration_frames", "aspect_ratio", "audience"),
                    "metadata", errors)
    _require_fields(story, REQUIRED_STORY_FIELDS, "story", errors)
    _require_fields(assets, ("environment", "characters", "props", "effects"), "assets", errors)
    _require_fields(hook, ("category", "mechanism", "text", "promise", "payoff_beat_id", "ratings"),
                    "hook", errors)
    _require_fields(audio, ("narration", "dialogue", "sound_effect_cues", "music_cues", "duration_frames"),
                    "audio", errors)
    _require_fields(ending, ("type", "resolution", "final_moment"), "ending", errors)

    frames = metadata.get("duration_frames")
    if isinstance(metadata.get("fps"), bool) or metadata.get("fps") != FPS:
        errors.append("metadata.fps must be 30")
    if not isinstance(frames, int) or isinstance(frames, bool) or frames < 1:
        errors.append("metadata.duration_frames must be a positive integer")
        frames = 0
    if metadata.get("audience") != "children_and_families_ages_4_9":
        errors.append("metadata.audience must be children_and_families_ages_4_9")
    _validate_story(story, errors)
    _validate_assets(assets, catalog, errors)
    _validate_beats(beats, hook, frames, errors)
    _validate_shots(shots, assets, catalog, frames, errors)
    _validate_audio(audio, frames, audio_duration_seconds, errors)
    _validate_ending(ending, errors)
    if errors:
        raise EpisodeValidationError(errors)
    return {"valid": True, "frames": frames, "duration_seconds": round(frames / FPS, 3)}


def _validate_story(story, errors):
    for field in REQUIRED_STORY_FIELDS:
        if not isinstance(story.get(field), str) and field not in {
            "emotional_arc", "turning_points", "narrative_structure", "visual_moments"
        }:
            errors.append(f"story.{field} must be a non-empty string")
        elif isinstance(story.get(field), str) and not story[field].strip():
            errors.append(f"story.{field} must be a non-empty string")
    for field in ("emotional_arc", "turning_points", "narrative_structure", "visual_moments"):
        value = story.get(field)
        minimum = 2 if field in ("emotional_arc", "turning_points", "visual_moments") else 3
        if not isinstance(value, list) or len(value) < minimum or any(not isinstance(item, str) or not item.strip() for item in value):
            errors.append(f"story.{field} must contain at least {minimum} non-empty strings")


def _validate_assets(assets, catalog, errors):
    available = environments(catalog)
    environment = available.get(assets.get("environment"))
    if environment is None:
        errors.append(
            f"assets.environment {assets.get('environment')!r} is unavailable; "
            f"available sets: {', '.join(available)} (mark alternatives as custom work)"
        )
    elif environment["id"] in catalog.get("sets", {}) and "layout_seed" not in assets:
        errors.append("assets.layout_seed is required for a reusable Vintage set")
    characters = assets.get("characters")
    if not isinstance(characters, list) or not characters:
        errors.append("assets.characters must be a non-empty array")
        characters = []
    seen = set()
    for index, character in enumerate(characters):
        prefix = f"assets.characters[{index}]"
        if not isinstance(character, dict):
            errors.append(f"{prefix} must be an object")
            continue
        ident, outfit = character.get("id"), character.get("outfit")
        if ident in seen:
            errors.append(f"duplicate character id: {ident}")
        seen.add(ident)
        if ident not in catalog["characters"]:
            errors.append(f"{prefix}.id {ident!r} is not a supported character card")
        if outfit not in catalog["outfits"]:
            errors.append(f"{prefix}.outfit {outfit!r} is not a supported outfit")
        elif ident != outfit:
            errors.append(f"{prefix}.outfit must match the renderer's card id {ident!r}")

    props = assets.get("props")
    if not isinstance(props, list) or any(not isinstance(item, str) for item in props):
        errors.append("assets.props must be an array of asset identifiers")
        props = []
    allowed_props = set(catalog["held_props"]) | set((environment or {}).get("world_object_ids", []))
    for prop in props:
        if prop not in allowed_props:
            errors.append(f"asset prop {prop!r} is not supported by the renderer")
    effects = assets.get("effects")
    if not isinstance(effects, list) or any(not isinstance(item, str) for item in effects):
        errors.append("assets.effects must be an array of effect-card identifiers")
        effects = []
    for effect in effects:
        if effect not in catalog["effect_cards"]:
            errors.append(f"asset effect {effect!r} is not supported by the renderer")
    custom = assets.get("custom_requirements", [])
    if not isinstance(custom, list) or any(not isinstance(item, str) or not item.strip() for item in custom):
        errors.append("assets.custom_requirements must be an array of descriptive strings")
    elif custom:
        errors.append("assets.custom_requirements must be resolved before renderer adaptation")


def _validate_beats(beats, hook, frames, errors):
    if len(beats) < 3:
        errors.append("beats must contain at least three story beats")
    ids = set()
    payoffs = []
    for index, beat in enumerate(beats):
        prefix = f"beats[{index}]"
        if not isinstance(beat, dict):
            errors.append(f"{prefix} must be an object")
            continue
        _require_fields(beat, ("id", "label", "start_frame", "end_frame", "purpose", "description", "hook_payoff"),
                        prefix, errors)
        if beat.get("id") in ids:
            errors.append(f"duplicate beat id: {beat.get('id')}")
        ids.add(beat.get("id"))
        start, end = beat.get("start_frame"), beat.get("end_frame")
        if not _is_int(start) or not _is_int(end) or start < 0 or end <= start or end > frames:
            errors.append(f"{prefix} has invalid frame bounds")
        if beat.get("hook_payoff") is True:
            payoffs.append(beat.get("id"))
    payoff_id = hook.get("payoff_beat_id")
    if payoff_id not in payoffs:
        errors.append("hook.payoff_beat_id must reference a beat explicitly marked hook_payoff")
    try:
        score_hook(hook.get("ratings", {}))
    except ValueError as error:
        errors.append(f"hook ratings: {error}")


def _validate_shots(shots, assets, catalog, frames, errors):
    if not shots:
        errors.append("shots must not be empty")
        return
    roster = {character.get("id") for character in assets.get("characters", []) if isinstance(character, dict)}
    props = set(assets.get("props", []))
    effect_assets = set(assets.get("effects", []))
    environment = environments(catalog).get(assets.get("environment"), catalog["environment"])
    allowed_world_fields = set(environment["world_state_fields"])
    previous_end = 0
    ids = set()
    for index, shot in enumerate(shots):
        prefix = f"shots[{index}]"
        if not isinstance(shot, dict):
            errors.append(f"{prefix} must be an object")
            continue
        _require_fields(shot, ("id", "start_frame", "end_frame", "purpose", "camera", "blocking",
                               "narration", "dialogue", "sound_effects", "lighting", "effects",
                               "transition", "continuity", "world_state"), prefix, errors)
        if shot.get("id") in ids:
            errors.append(f"duplicate shot id: {shot.get('id')}")
        ids.add(shot.get("id"))
        start, end = shot.get("start_frame"), shot.get("end_frame")
        if not _is_int(start) or not _is_int(end) or start != previous_end or end <= start or end > frames:
            errors.append(f"{prefix} timing must be contiguous, positive, and within the episode")
            if _is_int(end) and end > previous_end:
                previous_end = end
        else:
            previous_end = end

        camera = shot.get("camera", {})
        if not isinstance(camera, dict):
            errors.append(f"{prefix}.camera must be an object")
            camera = {}
        _require_fields(camera, ("angle", "movement", "position", "look_at", "fov", "roll",
                                 "end_position", "end_look_at", "end_fov", "end_roll"),
                        f"{prefix}.camera", errors)
        if camera.get("movement") not in catalog["camera"]["movement"]:
            errors.append(f"{prefix}.camera.movement is not a supported camera direction")
        _validate_vector(camera.get("position"), f"{prefix}.camera.position", errors)
        _validate_vector(camera.get("look_at"), f"{prefix}.camera.look_at", errors)
        _validate_vector(camera.get("end_position"), f"{prefix}.camera.end_position", errors)
        _validate_vector(camera.get("end_look_at"), f"{prefix}.camera.end_look_at", errors)
        _validate_number(camera.get("fov"), 20, 70, f"{prefix}.camera.fov", errors)
        _validate_number(camera.get("roll"), -15, 15, f"{prefix}.camera.roll", errors)
        _validate_number(camera.get("end_fov"), 20, 70, f"{prefix}.camera.end_fov", errors)
        _validate_number(camera.get("end_roll"), -15, 15, f"{prefix}.camera.end_roll", errors)

        blocking = shot.get("blocking")
        if not isinstance(blocking, list):
            errors.append(f"{prefix}.blocking must be an array")
            blocking = []
        seen_characters = set()
        for actor_index, actor in enumerate(blocking):
            actor_prefix = f"{prefix}.blocking[{actor_index}]"
            if not isinstance(actor, dict):
                errors.append(f"{actor_prefix} must be an object")
                continue
            _require_fields(actor, ("character", "position", "expression", "action", "left_pose",
                                   "right_pose", "held_left", "held_right"), actor_prefix, errors)
            ident = actor.get("character")
            if ident not in roster:
                errors.append(f"{actor_prefix}.character {ident!r} is not in assets.characters")
            if ident in seen_characters:
                errors.append(f"{prefix} blocks character {ident!r} more than once")
            seen_characters.add(ident)
            _validate_vector(actor.get("position"), f"{actor_prefix}.position", errors)
            if actor.get("expression") not in catalog["expressions"]:
                errors.append(f"{actor_prefix}.expression is unsupported")
            if actor.get("action") not in catalog["character_modes"]:
                errors.append(f"{actor_prefix}.action is unsupported")
            for key in ("left_pose", "right_pose"):
                if actor.get(key) is not None and actor.get(key) not in catalog["arm_poses"]:
                    errors.append(f"{actor_prefix}.{key} is unsupported")
            for key in ("held_left", "held_right"):
                item = actor.get(key)
                if item is not None and (item not in catalog["held_props"] or item not in props):
                    errors.append(f"{actor_prefix}.{key} {item!r} is not declared and supported")

        lighting = shot.get("lighting", {})
        if not isinstance(lighting, dict):
            errors.append(f"{prefix}.lighting must be an object")
            lighting = {}
        if lighting.get("preset") not in catalog["lighting_presets"]:
            errors.append(f"{prefix}.lighting.preset is unsupported")
        if lighting.get("to") is not None and lighting.get("to") not in catalog["lighting_presets"]:
            errors.append(f"{prefix}.lighting.to is unsupported")
        _validate_vector(lighting.get("target"), f"{prefix}.lighting.target", errors)
        if "mix" in lighting:
            _validate_number(lighting["mix"], 0, 1, f"{prefix}.lighting.mix", errors)

        depth_of_field = shot.get("depth_of_field")
        if not isinstance(depth_of_field, dict):
            errors.append(f"{prefix}.depth_of_field must be an object")
            depth_of_field = {}
        _require_fields(depth_of_field, ("focus", "cInf"), f"{prefix}.depth_of_field", errors)
        _validate_number(depth_of_field.get("focus"), 0, 900, f"{prefix}.depth_of_field.focus", errors)
        _validate_number(depth_of_field.get("cInf"), 0, 1, f"{prefix}.depth_of_field.cInf", errors)

        world_state = shot.get("world_state")
        if not isinstance(world_state, dict):
            errors.append(f"{prefix}.world_state must be an object")
            world_state = {}
        for key, value in world_state.items():
            if key not in allowed_world_fields:
                errors.append(f"{prefix}.world_state.{key} is not a renderer world-state field")
            elif key in ("covered", "reflection"):
                _validate_number(value, 0, 1, f"{prefix}.world_state.{key}", errors)
            elif key == "photos" and value is not None:
                if not isinstance(value, list) or len(value) > 3:
                    errors.append(f"{prefix}.world_state.photos must be null or a list of at most 3 boats")
                else:
                    for boat_index, boat in enumerate(value):
                        if not isinstance(boat, list) or len(boat) != 5 or any(not _is_number(n) for n in boat):
                            errors.append(f"{prefix}.world_state.photos[{boat_index}] must be [x,y,z,rotation,scale]")
            elif key == "thread" and value is not None:
                _validate_thread(value, f"{prefix}.world_state.thread", props, errors)
            elif key == "mind" and value is not None:
                _validate_mind(value, f"{prefix}.world_state.mind", props,
                               environment["world_state_prop_requirements"].get(key), errors)
            elif key == "balloon" and value is not None:
                _validate_balloon(value, f"{prefix}.world_state.balloon", props, roster, errors)
        requirements = environment["world_state_prop_requirements"]
        for field in set(world_state) & requirements.keys():
            required_prop = requirements[field]
            if required_prop not in props:
                errors.append(f"{prefix}.world_state.{field} requires assets.props to include {required_prop!r}")

        for effect_index, effect in enumerate(shot.get("effects", [])):
            effect_prefix = f"{prefix}.effects[{effect_index}]"
            if not isinstance(effect, dict):
                errors.append(f"{effect_prefix} must be an object")
                continue
            if effect.get("effect") not in catalog["effect_cards"] or effect.get("effect") not in effect_assets:
                errors.append(f"{effect_prefix}.effect is undeclared or unsupported")
            _validate_vector(effect.get("position"), f"{effect_prefix}.position", errors)
            if not _is_int(effect.get("start_frame")) or not _is_int(effect.get("end_frame")) or \
                    effect.get("start_frame", -1) < start or effect.get("end_frame", frames + 1) > end or \
                    effect.get("end_frame", 0) <= effect.get("start_frame", 0):
                errors.append(f"{effect_prefix} frame range must be a positive interval within its shot")
        if shot.get("transition") not in ("cut", "flash"):
            errors.append(f"{prefix}.transition must be cut or flash; other transitions need renderer work")
    if previous_end != frames:
        errors.append(f"shots cover {previous_end} frames; metadata.duration_frames is {frames}")


def _validate_audio(audio, frames, audio_duration_seconds, errors):
    duration_frames = audio.get("duration_frames")
    if not _is_int(duration_frames) or abs(duration_frames - frames) > 1:
        errors.append("audio.duration_frames must match the episode within one frame")
    for cue_type in ("sound_effect_cues", "music_cues"):
        cues = audio.get(cue_type, [])
        if not isinstance(cues, list):
            errors.append(f"audio.{cue_type} must be an array")
            continue
        for index, cue in enumerate(cues):
            if not isinstance(cue, dict) or not _is_int(cue.get("frame")) or not cue.get("cue"):
                errors.append(f"audio.{cue_type}[{index}] needs an integer frame and cue text")
            elif not 0 <= cue["frame"] < frames:
                errors.append(f"audio.{cue_type}[{index}].frame is outside the episode")
    if audio_duration_seconds is not None:
        expected_seconds = frames / FPS
        if not math.isfinite(audio_duration_seconds) or abs(audio_duration_seconds - expected_seconds) > 1 / FPS:
            errors.append(
                f"audio file must match {expected_seconds:.3f}s within one frame; "
                f"found {audio_duration_seconds:.3f}s"
            )


def _validate_ending(ending, errors):
    for field in ("type", "resolution", "final_moment"):
        if not isinstance(ending.get(field), str) or not ending[field].strip():
            errors.append(f"ending.{field} must be non-empty text")


def _validate_thread(value, prefix, props, errors):
    if "connection_thread" not in props:
        errors.append(f"{prefix} requires assets.props to include 'connection_thread'")
    if not isinstance(value, dict):
        errors.append(f"{prefix} must be null or an object")
        return
    _validate_vector(value.get("from"), f"{prefix}.from", errors)
    _validate_vector(value.get("to"), f"{prefix}.to", errors)
    for field in ("grow", "snap"):
        if field in value:
            _validate_number(value[field], 0, 1, f"{prefix}.{field}", errors)


def _validate_mind(value, prefix, props, required_prop, errors):
    if required_prop and required_prop not in props:
        errors.append(f"{prefix} requires assets.props to include {required_prop!r}")
    if not isinstance(value, dict):
        errors.append(f"{prefix} must be null or an object")
        return
    links = value.get("links")
    if not isinstance(links, list) or len(links) != 4:
        errors.append(f"{prefix}.links must contain four progress values")
    else:
        for index, link in enumerate(links):
            _validate_number(link, 0, 1, f"{prefix}.links[{index}]", errors)
    if "glow" in value:
        _validate_number(value["glow"], 0, 1, f"{prefix}.glow", errors)


def _validate_balloon(value, prefix, props, roster, errors):
    if "balloon" not in props:
        errors.append(f"{prefix} requires assets.props to include 'balloon'")
    if not isinstance(value, dict):
        errors.append(f"{prefix} must be null or an object")
        return
    if value.get("mode") not in ("held", "free"):
        errors.append(f"{prefix}.mode must be held or free")
    for key in ("pos", "base"):
        if key in value and value[key] is not None:
            _validate_vector(value[key], f"{prefix}.{key}", errors)
    for key in ("drift", "sway"):
        if key in value and value[key] is not None and (
            not isinstance(value[key], list) or len(value[key]) != 2 or any(not _is_number(n) for n in value[key])
        ):
            errors.append(f"{prefix}.{key} must be a two-number vector")
    for key in ("lift", "rise", "scale", "tilt"):
        if key in value and not _is_number(value[key]):
            errors.append(f"{prefix}.{key} must be numeric")
    if value.get("mode") == "held":
        if not isinstance(value.get("actor"), str) or value.get("actor") not in roster:
            errors.append(f"{prefix}.actor must refer to a declared character")
        if value.get("side") not in ("L", "R"):
            errors.append(f"{prefix}.side must be L or R")
        if not isinstance(value.get("sway"), list) or len(value["sway"]) != 2:
            errors.append(f"{prefix}.sway is required for a held balloon")
    elif value.get("mode") == "free":
        if not isinstance(value.get("drift"), list) or len(value["drift"]) != 2:
            errors.append(f"{prefix}.drift is required for a free balloon")


def _validate_vector(value, label, errors):
    if not isinstance(value, list) or len(value) != 3 or any(not _is_number(item) for item in value):
        errors.append(f"{label} must be a three-number vector")


def _validate_number(value, minimum, maximum, label, errors):
    if not _is_number(value) or not minimum <= value <= maximum:
        errors.append(f"{label} must be between {minimum} and {maximum}")


def _require_fields(value, fields, label, errors):
    if not isinstance(value, dict):
        errors.append(f"{label} must be an object")
        return
    for field in fields:
        if field not in value:
            errors.append(f"{label}.{field} is required")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
