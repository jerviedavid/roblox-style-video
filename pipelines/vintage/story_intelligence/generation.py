"""AI-assisted concept and episode generation with explicit deterministic fallback."""

import json
import logging
import secrets
from datetime import datetime, timezone
from pathlib import Path

from .concepts import generate_concepts
from .catalog import environments
from .providers import ProviderError, AIResult
from .episode import validate_episode


LOGGER = logging.getLogger(__name__)


class GenerationResult:
    def __init__(self, data, provider, model, fallback, content=None, usage=None, fallback_reason=None):
        self.data = data
        self.provider = provider
        self.model = model
        self.fallback = fallback
        self.content = content
        self.usage = usage
        self.fallback_reason = fallback_reason


def generate_ai_concepts(topic=None, seconds=60, seed=None, history_path=None,
                        catalog=None, provider=None, *, environment=None, previous_environment=None):
    """Call an AI provider for five concepts, or return a clearly marked deterministic pack."""
    from .concepts import write_concept_pack
    from .history import HISTORY_PATH
    from .catalog import load_catalog

    history_path = history_path or HISTORY_PATH
    catalog = catalog or load_catalog()
    deterministic = generate_concepts(topic, seconds, seed, history_path, catalog,
                                      environment, previous_environment)
    if provider is None:
        deterministic["generation"] = {
            "provider": "deterministic-fallback", "model": None,
            "ai_called": False, "used_fallback": True,
        }
        return GenerationResult(deterministic, "deterministic-fallback", None, True)
    prompt = build_concepts_prompt(deterministic)
    system = ("You are a family animation story architect. Generate original, JSON-only concepts. "
              "Use only the supplied renderer assets. Never claim monetization clearance.")
    try:
        result = provider.generate_json(prompt, system=system)
        concepts = _extract_concepts(result.data)
        if not isinstance(concepts, list) or len(concepts) != 5:
            raise ProviderError("AI response must contain exactly five concepts")
        required_fields = ("concept_id", "title", "premise", "genre", "narrative_engine_id",
                           "hook", "protagonist", "motivation", "conflict", "resolution",
                           "required_assets")
        selected_assets = deterministic["concepts"][0]["required_assets"]
        for concept in concepts:
            missing = [field for field in required_fields if field not in concept]
            if missing:
                raise ProviderError(f"AI concept is missing fields: {', '.join(missing)}")
            assets = concept["required_assets"]
            for key in ("environment", "layout_seed"):
                if assets.get(key) != selected_assets.get(key):
                    raise ProviderError(f"AI concept did not preserve the selected {key}")
            if set(assets.get("characters", [])) != set(selected_assets["characters"]):
                raise ProviderError("AI concept did not preserve the selected cast")
        deterministic["concepts"] = concepts
        deterministic["generation"] = {
            "provider": result.provider, "model": result.model,
            "ai_called": True, "used_fallback": False,
            "usage": result.usage,
        }
        return GenerationResult(deterministic, result.provider, result.model, False,
                                result.content, result.usage)
    except Exception as error:
        LOGGER.warning("AI concept generation failed; using deterministic fallback: %s", error)
        deterministic["generation"] = {
            "provider": "deterministic-fallback", "model": None,
            "ai_called": False, "used_fallback": True,
            "fallback_reason": str(error),
        }
        return GenerationResult(deterministic, "deterministic-fallback", None, True,
                                fallback_reason=str(error))


def build_concepts_prompt(pack):
    return json.dumps({
        "task": "Generate exactly five materially distinct family story concepts.",
        "topic": pack["topic_lens"],
        "duration_seconds": pack["duration_seconds"],
        "target_audience": pack["target_audience"],
        "deterministic_reference_concepts": pack["concepts"],
        "required_fields": [
            "concept_id", "title", "premise", "target_audience", "duration_seconds", "genre",
            "archetype", "narrative_engine", "narrative_engine_id", "hook_category", "hook",
            "protagonist", "motivation", "conflict", "obstacle", "antagonist_or_obstacle",
            "escalation", "unexpected_development", "climax", "resolution", "emotional_payoff",
            "twist", "ending_type", "story_beats", "narrative_structure", "narration_structure",
            "dialogue_signature", "visual_moments", "required_assets",
        ],
        "output_format": {"concepts": "array of exactly five objects"},
        "rules": [
            "Keep the exact selected environment, layout_seed (when present), and cast from deterministic_reference_concepts.",
            "Use only required_assets shown in those reference concepts.",
            "Create materially different narrative engines, not title or clothing variants.",
            "Keep the opening hook and payoff connected.",
            "Do not invent character cards, locations, props, poses, effects, or monetization guarantees.",
        ],
    }, ensure_ascii=False, indent=2)


def _extract_concepts(data):
    if isinstance(data, dict):
        return data.get("concepts")
    return None


def expand_concept_to_episode(concept, catalog, provider=None, seed=None):
    """Return a complete validated episode. Use AI when available; otherwise create deterministic coverage."""
    if provider is not None:
        prompt = json.dumps({
            "task": "Expand this selected concept into one complete Vintage episode JSON object.",
            "concept": concept,
            "catalog": catalog,
            "schema_location": "story_intelligence/episode.schema.json",
            "environment": concept["required_assets"]["environment"],
            "output_format": "one JSON episode object only",
            "rules": [
                "Use only supported characters, actions, arm poses, expressions, props, effects, lighting, and camera movements.",
                "Make shots contiguous and cover duration_frames exactly.",
                "The first beat or shot must establish the opening hook.",
                "Mark the exact beat that pays off the hook.",
                "No custom_requirements may remain unresolved.",
                "Keep the concept's environment, layout_seed (when present), and cast. Reusable stages face +z and have a clear acting area centered at the origin.",
            ],
        }, ensure_ascii=False, indent=2)
        try:
            from .schema import SCHEMA_PATH
            schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
            result = provider.generate_json(prompt, schema=schema,
                                           system="You are a professional family film director and script writer. Return only valid episode JSON.")
            episode = result.data
            validate_episode(episode, catalog=catalog)
            for key in ("environment", "layout_seed"):
                if episode["assets"].get(key) != concept["required_assets"].get(key):
                    raise ProviderError(f"AI episode did not preserve the selected {key}")
            if {actor["id"] for actor in episode["assets"]["characters"]} != set(concept["required_assets"]["characters"]):
                raise ProviderError("AI episode did not preserve the selected cast")
            return episode, result, False
        except Exception as error:
            LOGGER.warning("AI episode expansion failed; using deterministic fallback: %s", error)

    episode = deterministic_episode(concept, catalog)
    validate_episode(episode, catalog=catalog)
    return episode, None, True


def deterministic_episode(concept, catalog):
    seconds = int(concept["duration_seconds"])
    frames = seconds * 30
    characters = []
    for ident in concept["required_assets"]["characters"]:
        if ident in catalog["characters"]:
            characters.append({"id": ident, "outfit": ident})
    if not characters:
        raise ProviderError("No supported characters exist for this episode")

    protagonist = concept["protagonist"]
    secondary = next((item["id"] for item in characters if item["id"] != protagonist), characters[0]["id"])
    expressions = [item for item in catalog["expressions"] if item in ("nervous", "shock", "soft", "smile", "laugh", "relief")]
    expr = expressions[0] if expressions else catalog["expressions"][0]
    action_modes = [item for item in ("stand", "stroll", "march", "bench", "sit") if item in catalog["character_modes"]]
    action = action_modes[0] if action_modes else catalog["character_modes"][0]
    arm_poses = [item for item in ("reach", "wave", "open", "hang") if item in catalog["arm_poses"]]
    pose = arm_poses[0] if arm_poses else catalog["arm_poses"][0]

    effects = list(dict.fromkeys(concept["required_assets"].get("effects", [])))
    effects = [item for item in effects if item in catalog["effect_cards"]][:2]
    required = concept["required_assets"]
    environment = required["environment"]
    reusable = environment in catalog.get("sets", {})
    world_props = environments(catalog)[environment]["world_object_ids"]
    props = [item for item in required.get("props", []) if item in catalog["held_props"] or item in world_props]
    held_prop = next((item for item in props if item in catalog["held_props"]), None)

    beat_count = 6
    beats = []
    shot_count = 6
    purpose_labels = ["Establish the hook", "Introduce the goal", "Escalate the obstacle",
                      "Make a meaningful choice", "Reveal and climax", "Resolve and end memorably"]
    beat_titles = ["hook", "goal", "escalation", "choice", "climax", "resolution"]
    for index in range(beat_count):
        start = index * frames // beat_count
        end = (index + 1) * frames // beat_count
        beats.append({
            "id": beat_titles[index], "label": purpose_labels[index],
            "start_frame": start, "end_frame": end,
            "purpose": purpose_labels[index],
            "description": concept["story_beats"][index] if index < len(concept["story_beats"])
                           else purpose_labels[index],
            "hook_payoff": index == beat_count - 1,
        })

    shots = []
    camera_moves = ["push", "pan", "tracking", "dolly", "hold", "pull"]
    camera_moves = [item for item in camera_moves if item in catalog["camera"]["movement"]]
    lighting_presets = catalog["lighting_presets"]
    for index in range(shot_count):
        start = index * frames // shot_count
        end = (index + 1) * frames // shot_count
        movement = camera_moves[index % len(camera_moves)] if camera_moves else "hold"
        actor_positions = [-1.2, -0.6, 0.0, 0.6, 1.2, 1.8] if not reusable else [-0.62, -0.51, -0.75, -0.62, -0.46, -0.6]
        blocking = []
        for char_index, character in enumerate(characters[:2]):
            ident = character["id"]
            blocking.append({
                "character": ident,
                "position": [actor_positions[index] + char_index * (1.2 if reusable else 1.5),
                             0, char_index * 0.22 if reusable else 1 + char_index * 0.3],
                "expression": ["shock", "nervous", "hope", "soft", "smile", "laugh"][index] if reusable else expr,
                "action": action,
                "left_pose": pose if index in (0, 4) else "hang",
                "right_pose": ("photo" if held_prop and char_index == 0 else
                               ["cheek", "open", "reach", "heart", "up", "wave"][index]) if reusable else (
                                   "wave" if index == 5 and "wave" in catalog["arm_poses"] else pose),
                "held_left": None,
                "held_right": held_prop if reusable and char_index == 0 else None,
            })
        shot_effects = []
        if index == 0 or index == 5:
            chosen = effects[index % len(effects)] if effects else None
            if chosen:
                shot_effects.append({
                    "effect": chosen,
                    "position": [0, 1.5, -2],
                    "start_frame": start,
                    "end_frame": end,
                    "scale": 1.0,
                })
        shots.append({
            "id": f"shot-{index + 1:02d}", "start_frame": start, "end_frame": end,
            "purpose": purpose_labels[index],
            "camera": {
                "angle": ["wide establishing shot", "medium close-up", "profile two-shot",
                          "low full-body shot", "close-up", "wide final composition"][index],
                "movement": movement,
                "position": [0.6 + index * 0.1, 2.2, 6.4 - index * 0.25],
                "look_at": [0, 2.0, -8], "fov": 48, "roll": 0,
                "end_position": [0.9 + index * 0.1, 2.4, 5.8 - index * 0.25],
                "end_look_at": [0, 2.2, -10], "end_fov": 44, "end_roll": 0,
            },
            "blocking": blocking,
            "narration": concept["premise"] if index == 0 else "",
            "dialogue": [] if index not in (2, 4) else [{
                "speaker": protagonist if index == 2 else secondary,
                "line": concept["climax"] if index == 4 else concept["conflict"],
            }],
            "sound_effects": (["soft environmental cue"] if index in (0, 5) else []),
            "lighting": {"preset": lighting_presets[min(index, len(lighting_presets) - 1)],
                         "target": [0, 0, -8]},
            "depth_of_field": {"focus": 12, "cInf": 0},
            "effects": shot_effects,
            "transition": "cut" if index != 4 else "flash",
            "continuity": ["Keep character eyelines and bench relationship consistent."],
            "world_state": {},
        })
        if reusable:
            x = [0, -0.45, 0.8, -0.65, 0.44, 0][index]
            depth = [5.4, 4.65, 5.2, 5.0, 4.65, 5.2][index]
            shots[-1]["camera"].update({
                "position": [x, 1.78, depth], "look_at": [0, 1.22, -0.25],
                "fov": 44, "end_position": [x * 0.72, 1.68, depth - 0.23],
                "end_look_at": [0, 1.18, -0.25], "end_fov": 43,
            })
            shots[-1]["lighting"] = {
                "preset": "golden" if environment == "home" else "day", "target": [0, 0, 0],
            }

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    episode_id = f"ai-{concept['concept_id']}-{stamp}-{secrets.token_hex(3)}"
    hook = {
        "category": concept["hook"]["category"],
        "mechanism": concept["hook"]["mechanism"],
        "text": concept["hook"]["text"],
        "promise": concept["hook"]["promise"],
        "payoff_beat_id": "resolution",
        "ratings": dict(concept["hook"]["ratings"]),
    }
    return {
        "schema_version": 1,
        "metadata": {
            "episode_id": episode_id,
            "title": concept["title"],
            "fps": 30,
            "duration_frames": frames,
            "aspect_ratio": "9:16",
            "audience": "children_and_families_ages_4_9",
        },
        "story": {
            "premise": concept["premise"],
            "genre": concept["genre"],
            "archetype": concept["archetype"],
            "narrative_engine": concept["narrative_engine"],
            "narrative_engine_id": concept["narrative_engine_id"],
            "protagonist": protagonist,
            "motivation": concept["motivation"],
            "conflict": concept["conflict"],
            "obstacle": concept["obstacle"],
            "antagonist_or_obstacle": concept["antagonist_or_obstacle"],
            "emotional_arc": [concept["motivation"], concept["emotional_payoff"]],
            "turning_points": list(concept["escalation"]),
            "twist": concept["twist"],
            "resolution": concept["resolution"],
            "ending_type": concept["ending_type"],
            "narrative_structure": list(concept["narrative_structure"]),
            "narration_structure": concept["narration_structure"],
            "dialogue_signature": concept["dialogue_signature"],
            "distinctive_visual_moments": list(concept["visual_moments"]),
            "visual_moments": list(concept["visual_moments"]),
        },
        "assets": {
            "environment": environment,
            **({"layout_seed": required["layout_seed"]} if reusable else {}),
            "characters": characters,
            "props": props,
            "effects": effects,
            "custom_requirements": [],
        },
        "hook": hook,
        "audio": {
            "narration": concept["premise"],
            "dialogue": [],
            "sound_effect_cues": [{"frame": 0, "cue": "soft environmental start"}],
            "music_cues": [{"frame": frames - 1, "cue": "resolve on the final moment"}],
            "duration_frames": frames,
        },
        "beats": beats,
        "shots": shots,
        "ending": {
            "type": concept["ending_type"],
            "resolution": concept["resolution"],
            "final_moment": concept["visual_moments"][-1] if concept["visual_moments"] else concept["resolution"],
        },
    }
