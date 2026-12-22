"""Generate diverse, renderer-bounded story concepts and scriptwriter prompts."""

import json
import random
import re
import secrets
from copy import deepcopy
from datetime import datetime
from pathlib import Path

from .catalog import environments, load_catalog
from .history import HISTORY_PATH, load_history
from .hooks import score_hook
from .originality import review_originality


FPS = 30
PACKS_DIR = Path(__file__).resolve().parents[1] / "workspace" / "planning" / "story-intelligence" / "packs"
TARGET_AUDIENCE = "children_and_families_ages_4_9"

BLUEPRINTS = [
    {
        "id": "misplaced-leaf-mystery",
        "title": "The Leaf That Wouldn't Land",
        "genre": "gentle mystery",
        "archetype": "clue trail reveals a character's quiet habit",
        "narrative_engine": "observe a visual clue, test guesses, and infer a pattern",
        "narrative_engine_id": "clue_pattern_investigation",
        "hook_category": "unusual_discovery",
        "hook_mechanism": "A single golden leaf lands upright on the bench, even though no tree is overhead.",
        "hook_promise": "Find out why the leaf keeps appearing in the same impossible place.",
        "premise": "Jun follows a golden leaf that keeps landing upright on the lakeside bench, while Kito tests increasingly silly explanations.",
        "protagonist": "jun",
        "motivation": "Jun wants to solve the leaf's impossible landing before Kito calls the mystery finished.",
        "conflict": "Jun treats every odd detail as a clue while Kito rushes to announce an answer.",
        "obstacle": "Each new landing seems to contradict the last guess.",
        "antagonist_or_obstacle": "A pattern that is easy to misread, not a villain.",
        "escalation": ["The leaf appears near the path.", "The friends test a breeze and a branch.", "Kito's quick answer fails when the leaf appears by the bench again."],
        "unexpected_development": "The leaf is a drawn effect card, and its appearances mark where Jun and Kito paused to help each other earlier.",
        "climax": "Kito stops guessing and asks Jun to look at the whole path; Jun notices the clues point back to their shared starting place.",
        "resolution": "They leave the last leaf beside the bench and decide to make a new helpful memory together.",
        "emotional_payoff": "Curiosity turns into appreciation for small, unnoticed kindness.",
        "twist": "The leaf is not leading to a hidden prize; it marks the friends' own trail of helpful moments.",
        "ending_type": "quiet visual callback",
        "story_structure": ["hook", "introduce the friends", "set a solve-the-clue goal", "first leaf appears", "test wrong guesses", "choose to observe together", "leaf trail reveals a shared pattern", "trace the final clue", "share the bench", "a leaf settles between them"],
        "narration_structure": "visual question, observations, playful wrong guesses, pattern reveal, warm callback",
        "dialogue_signature": "short guesses answered by visual reactions",
        "visual_moments": ["a leaf balanced upright on the bench", "Kito pointing at an obviously wrong tree", "Jun tracing a path of leaf appearances", "the final leaf between the friends"],
        "props": [],
        "effects": ["leaf"],
        "actions": ["cheek", "reach", "stroll", "stand"],
        "expressions": ["nervous", "shock", "soft", "laugh"],
        "camera_coverage": ["close-up insert", "wide reveal", "profile two-shot", "slow push-in"],
    },
    {
        "id": "marching-mismatch",
        "title": "The Marching Mismatch",
        "genre": "physical comedy",
        "archetype": "competing plans become a shared rhythm",
        "narrative_engine": "comic escalation through mismatched timing and movement",
        "narrative_engine_id": "physical_synchronization_comedy",
        "hook_category": "comedy",
        "hook_mechanism": "Jun and Kito march into frame in perfect sync, then both freeze on opposite feet.",
        "hook_promise": "See whether the friends can finish one walk without copying the wrong step.",
        "premise": "Jun and Kito each insist on setting the walking rhythm around the park, turning one short stroll into a harmless parade of wrong-footed poses.",
        "protagonist": "kito",
        "motivation": "Kito wants to prove there is one best way to walk in step.",
        "conflict": "Jun and Kito keep copying each other's pace a beat too late.",
        "obstacle": "Every attempt to lead makes the other friend overcorrect.",
        "antagonist_or_obstacle": "Their competitive timing and stubborn need to lead.",
        "escalation": ["They start a grand march.", "One speeds up while the other slows down.", "They stop, restart, and accidentally mirror each other's pose."],
        "unexpected_development": "Neither can lead while watching the other for mistakes; the simplest slow stroll is the only pace they can share.",
        "climax": "They both choose the same small step without waiting to win the lead.",
        "resolution": "The friends turn their failed march into a silly two-person parade.",
        "emotional_payoff": "Cooperation feels more fun than being right.",
        "twist": "The perfect rhythm appears only when neither friend tries to control it.",
        "ending_type": "comic pose button",
        "story_structure": ["hook", "show their matching goal", "declare a leader", "first pace mismatch", "bigger overcorrections", "choose a new rhythm", "discover their slow shared pace", "one final synchronized turn", "walk together", "freeze in an intentionally silly pose"],
        "narration_structure": "quick setup, escalating comic beats, pause, reversal, punchline callback",
        "dialogue_signature": "brief competitive claims followed by synchronized silence",
        "visual_moments": ["perfect march that ends on opposite feet", "two exaggerated freezes", "a slow stroll finally in sync", "a proud two-person parade pose"],
        "props": [],
        "effects": ["burst", "stars"],
        "actions": ["march", "stroll", "stand", "fall"],
        "expressions": ["stern", "nervous", "shock", "laugh"],
        "camera_coverage": ["wide two-shot", "low full-body shot", "reaction close-ups", "tracking move"],
    },
    {
        "id": "last-boat-before-dawn",
        "title": "The Last Boat Before Dawn",
        "genre": "gentle adventure",
        "archetype": "a gentle deadline changes the characters' goal",
        "narrative_engine": "countdown to a visible change, followed by a choice about what matters",
        "narrative_engine_id": "gentle_countdown_choice",
        "hook_category": "countdown",
        "hook_mechanism": "A paper boat glides toward the end of the pier as the sky changes from dusk toward dawn.",
        "hook_promise": "Find out whether the friends can send one last boat on its way before morning.",
        "premise": "Jun and Kito try to guide the last drifting paper boat to the open water before dawn, but each rescue attempt sends it in a different direction.",
        "protagonist": "jun",
        "motivation": "Jun wants to make the tiny boat's journey feel important.",
        "conflict": "Jun wants to control the boat's route while Kito wants to stop it from drifting away.",
        "obstacle": "The boat keeps moving beyond their imagined route, and dawn is arriving.",
        "antagonist_or_obstacle": "The characters' different ideas about what a successful journey looks like.",
        "escalation": ["They follow the boat along the shore.", "A turn in the camera makes it seem lost.", "The sky brightens before either can agree on a route."],
        "unexpected_development": "The boat's journey is already complete when the friends stop trying to own its direction.",
        "climax": "They choose to wave goodbye rather than chase the drifting boat.",
        "resolution": "The friends watch the boat move into open water and start their own walk into the new day.",
        "emotional_payoff": "Letting something continue without controlling it can be an act of care.",
        "twist": "The boat did not need rescuing; the friends needed to agree on when to let it go.",
        "ending_type": "dawn transition",
        "story_structure": ["hook", "introduce the boat and friends", "set a reach-the-open-water goal", "boat drifts away", "two rescue plans fail", "choose to stop chasing", "realize the boat is already on its way", "wave goodbye together", "begin a new walk", "boat becomes a tiny shape in dawn light"],
        "narration_structure": "immediate image, clear deadline, two escalating plans, choice, dawn payoff",
        "dialogue_signature": "one practical suggestion and one imaginative suggestion per obstacle",
        "visual_moments": ["a tiny boat near the pier", "friends hurrying in opposite directions", "the changing dawn light", "a small boat and two waving silhouettes"],
        "props": ["paper_boats"],
        "effects": ["sparkle"],
        "actions": ["reach", "march", "wave"],
        "expressions": ["nervous", "shock", "hope", "soft"],
        "camera_coverage": ["water-level insert", "tracking profile", "high wide", "backlit final wide"],
    },
    {
        "id": "bench-seat-standoff",
        "title": "The Great Bench Seat Standoff",
        "genre": "character comedy",
        "archetype": "politeness turns into a comic stalemate, resolved by sharing",
        "narrative_engine": "repeated offers and refusals build a visual comic pattern",
        "narrative_engine_id": "politeness_stalemate",
        "hook_category": "character_dilemma",
        "hook_mechanism": "Two friends arrive at an empty bench and both bow, each insisting the other sit first.",
        "hook_promise": "Find out how two very polite friends can both get a turn.",
        "premise": "Jun and Kito keep giving up the same empty bench to be kind, until their polite standoff becomes more exhausting than the walk.",
        "protagonist": "kito",
        "motivation": "Kito wants Jun to feel welcome, even if it means standing all afternoon.",
        "conflict": "Both friends offer the bench and neither accepts.",
        "obstacle": "Each polite gesture is mistaken for a reason to refuse again.",
        "antagonist_or_obstacle": "A well-meaning loop of over-politeness.",
        "escalation": ["They gesture to the bench.", "They trade places and repeat the offer.", "They become tired but still refuse to sit."],
        "unexpected_development": "They notice the bench has room for both and that neither needs to lose for the other to feel welcome.",
        "climax": "They sit down together at the same time.",
        "resolution": "They share the bench and laugh at how long it took.",
        "emotional_payoff": "Kindness can include accepting care, not only offering it.",
        "twist": "The solution was never deciding who deserved the seat; the bench was wide enough for both.",
        "ending_type": "shared visual payoff",
        "story_structure": ["hook", "introduce the empty bench", "set a be-kind goal", "first offer is refused", "the offer loop repeats", "choose to ask instead of guess", "notice there is room for both", "sit together", "share a quiet moment", "two matching relieved smiles"],
        "narration_structure": "visual setup, repeating gag with variation, quiet pause, shared solution",
        "dialogue_signature": "polite offers with progressively sillier gestures",
        "visual_moments": ["simultaneous bow", "friends swapping places around the bench", "both nearly sitting then standing again", "a shared relaxed bench pose"],
        "props": [],
        "effects": ["puff", "sparkle"],
        "actions": ["stand", "bench", "sit", "wave"],
        "expressions": ["soft", "nervous", "shock", "relief"],
        "camera_coverage": ["symmetrical wide", "alternating medium shots", "bench-level insert", "slow push-in"],
    },
    {
        "id": "silent-encore",
        "title": "The Silent Encore",
        "genre": "playful friendship story",
        "archetype": "an unnoticed audience becomes a surprise performer",
        "narrative_engine": "a performance changes when the observer joins in",
        "narrative_engine_id": "audience_to_duet_reversal",
        "hook_category": "emotional_curiosity",
        "hook_mechanism": "Jun bows to an empty park, then hears one very enthusiastic clap from off-screen.",
        "hook_promise": "Discover who is watching Jun's tiny performance and why they stay quiet.",
        "premise": "Jun invents a one-character show beside the lakeside path, unaware that Kito is copying every pose just out of frame.",
        "protagonist": "jun",
        "motivation": "Jun wants to make Kito smile without asking directly.",
        "conflict": "Jun performs for an audience they believe is not there, while Kito is too shy to reveal themself.",
        "obstacle": "Each time Jun turns toward the sound, Kito freezes in a matching pose.",
        "antagonist_or_obstacle": "Mutual shyness and a playful misunderstanding.",
        "escalation": ["Jun tries a grand pose.", "A silent copy appears in a new camera angle.", "Jun makes the performance smaller and more personal."],
        "unexpected_development": "Kito steps into frame and turns the audience into a duet.",
        "climax": "The friends perform one deliberately ridiculous pose together.",
        "resolution": "They bow to each other, not to an imaginary crowd.",
        "emotional_payoff": "A small invitation can make it easier for a shy friend to join.",
        "twist": "The mystery audience was copying the performance because they wanted to take part.",
        "ending_type": "playful mirrored pose",
        "story_structure": ["hook", "introduce the performer", "set a make-a-friend-smile goal", "a clap answers the bow", "copycat poses appear", "choose a simple invitation", "Kito steps into view", "perform together", "bow to one another", "hold the mirrored pose"],
        "narration_structure": "curious hook, visual repetition, changing camera reveals, warm comic button",
        "dialogue_signature": "mostly physical performance with one inviting line",
        "visual_moments": ["bow to empty space", "off-screen clap reaction", "matching silhouettes at opposite frame edges", "two friends bowing to each other"],
        "props": [],
        "effects": ["burst", "stars"],
        "actions": ["wave", "open", "stand", "stroll"],
        "expressions": ["nervous", "shock", "hope", "laugh"],
        "camera_coverage": ["wide with negative space", "edge-of-frame reveal", "alternating close-ups", "centered two-shot"],
    },
    {
        "id": "two-friends-one-photo",
        "title": "Two Friends, One New Photo",
        "genre": "warm character drama",
        "archetype": "a keepsake changes from a reminder into an invitation",
        "narrative_engine": "a familiar picture prompts a new choice in the present",
        "narrative_engine_id": "keepsake_reframed",
        "hook_category": "emotional_curiosity",
        "hook_mechanism": "Kito holds a tiny photo backward, yet Jun recognizes the moment in it immediately.",
        "hook_promise": "Find out why the friends remember the same picture differently.",
        "premise": "A keepsake photo sends Jun and Kito into a gentle disagreement about their best park memory, until they notice what both versions leave out.",
        "protagonist": "kito",
        "motivation": "Kito wants to preserve one perfect memory exactly as it was.",
        "conflict": "Jun wants to make a new memory while Kito keeps comparing today with the picture.",
        "obstacle": "Each friend focuses on a different detail and misses the other person's feeling.",
        "antagonist_or_obstacle": "Nostalgia and a fear that new moments will replace old ones.",
        "escalation": ["They point out different details in the photo.", "They try to recreate the pose but keep looking away.", "The picture becomes a reason not to begin."],
        "unexpected_development": "The photo is small enough to share, and their different memories both fit in it.",
        "climax": "Kito lowers the photo and asks Jun to make a new pose together.",
        "resolution": "They hold the photo beside their new matching pose.",
        "emotional_payoff": "A new memory can sit beside an old one without erasing it.",
        "twist": "The photo was not asking them to recreate the past; it was a reason to meet in the present.",
        "ending_type": "image-to-live-pose match",
        "story_structure": ["hook", "introduce the photo", "set a recreate-the-memory goal", "friends disagree over the details", "failed pose recreations", "choose to add something new", "notice both versions belong", "make a new shared pose", "hold the photo beside it", "match the picture's heart gesture"],
        "narration_structure": "keepsake hook, alternating memories, gentle disagreement, visual match, hopeful close",
        "dialogue_signature": "short memory corrections ending in a shared question",
        "visual_moments": ["photo held up against the real park", "two mismatched recreation attempts", "photo lowered as the friends face each other", "live pose echoes the card"],
        "props": ["photo"],
        "effects": ["heart", "sparkle"],
        "actions": ["photo", "reach", "wave", "stand"],
        "expressions": ["soft", "sadlook", "hope", "relief"],
        "camera_coverage": ["photo insert", "over-the-shoulder", "profile two-shot", "gentle close-up"],
    },
    {
        "id": "cloud-curtain",
        "title": "The Cloud's Last Curtain Call",
        "genre": "gentle visual fantasy",
        "archetype": "a changing view teaches the characters to adapt their plan",
        "narrative_engine": "a visual obstacle appears to end the show but creates a new stage",
        "narrative_engine_id": "obstacle_reframed_as_stage",
        "hook_category": "visual_anomaly",
        "hook_mechanism": "A cloud covers the moon exactly when the friends begin their moon-watching game.",
        "hook_promise": "See whether the friends can finish their game without the view they expected.",
        "premise": "Jun and Kito plan a moonlit wave to the water, but a passing cloud keeps hiding their target at the most dramatic moment.",
        "protagonist": "jun",
        "motivation": "Jun wants to complete the moon-watching game exactly as planned.",
        "conflict": "Jun keeps restarting while Kito suggests changing the game.",
        "obstacle": "The cloud repeatedly covers the moon.",
        "antagonist_or_obstacle": "A passing cloud and the lead's need for a perfect plan.",
        "escalation": ["They begin the wave.", "The cloud covers the moon.", "They restart with bigger, sillier poses."],
        "unexpected_development": "Kito notices the changing light and turns the game into a shadow-free waving contest.",
        "climax": "Jun chooses to play with the changing sky instead of waiting for a perfect view.",
        "resolution": "The moon returns to a game that has already become fun.",
        "emotional_payoff": "Flexibility can turn a small disappointment into a shared game.",
        "twist": "The cloud was not ruining the moment; waiting for perfect timing was.",
        "ending_type": "returning image with a new meaning",
        "story_structure": ["hook", "introduce the game", "set a perfect-wave goal", "cloud covers the moon", "restart and fail again", "choose a new game", "the cloud becomes a curtain", "finish the game together", "moon returns", "friends wave without waiting"],
        "narration_structure": "visual interruption, repeated comic restart, reframing, satisfying return",
        "dialogue_signature": "one repeated restart phrase that changes meaning at the end",
        "visual_moments": ["moon disappears behind cloud", "two overlarge wave poses", "cloud clears as the friends laugh", "final wave with no gaze held on the moon"],
        "props": ["moon", "moon_cloud"],
        "effects": ["sparkle", "glow"],
        "actions": ["wave", "reach", "stroll", "stand"],
        "expressions": ["shock", "stern", "laugh", "relief"],
        "camera_coverage": ["skyward wide", "reaction close-up", "profile two-shot", "slow pull-back"],
    },
    {
        "id": "one-boat-two-captains",
        "title": "One Boat, Two Captains",
        "genre": "light adventure",
        "archetype": "two leaders discover a third option",
        "narrative_engine": "opposing plans compete until a shared observation changes the goal",
        "narrative_engine_id": "competing_plans_shared_observation",
        "hook_category": "contradiction",
        "hook_mechanism": "Two friends point in opposite directions while the same paper boat drifts between them.",
        "hook_promise": "Find out which captain can guide the boat to the right destination.",
        "premise": "Jun and Kito appoint themselves captains of one drifting paper boat and argue over its destination until they notice it is already moving toward open water.",
        "protagonist": "jun",
        "motivation": "Jun wants to give the boat a grand destination.",
        "conflict": "The friends give the same boat opposite orders.",
        "obstacle": "They are so busy directing each other that they stop watching the water.",
        "antagonist_or_obstacle": "The captains' rivalry and inattention.",
        "escalation": ["Each points in a different direction.", "They march along opposite sides of the pier.", "The boat continues past their argument."],
        "unexpected_development": "They discover the boat has already reached the open-water path without either captain's help.",
        "climax": "They agree to be lookouts together instead of competing captains.",
        "resolution": "The friends wave the boat onward and share the lookout.",
        "emotional_payoff": "Listening together can reveal a path neither person could see alone.",
        "twist": "The boat never needed a captain; the friends needed to notice what was happening.",
        "ending_type": "shared lookout",
        "story_structure": ["hook", "name the captains", "choose a destination", "contradictory directions", "opposite marches", "stop to observe", "boat reaches open water", "choose shared lookout duty", "wave together", "hold a balanced wide composition"],
        "narration_structure": "contradictory hook, alternating plans, escalating movement, shared observation, comic resolution",
        "dialogue_signature": "overlapping directions that become one shared sentence",
        "visual_moments": ["opposite pointing poses", "friends marching on opposite sides of the pier", "small boat passing between them", "matching lookout pose"],
        "props": ["paper_boats"],
        "effects": ["burst", "sparkle"],
        "actions": ["reach", "march", "stand", "wave"],
        "expressions": ["stern", "shock", "hope", "relief"],
        "camera_coverage": ["top-down geography", "opposed profile shots", "water-level insert", "wide two-shot"],
    },
    {
        "id": "a-wave-too-soon",
        "title": "The Wave That Came Too Soon",
        "genre": "gentle emotional comedy",
        "archetype": "a misread gesture becomes a direct invitation",
        "narrative_engine": "a repeated gesture is interpreted three ways before the character asks",
        "narrative_engine_id": "gesture_misread_then_asked",
        "hook_category": "character_dilemma",
        "hook_mechanism": "Jun waves at the empty path, and Kito immediately waves back from behind a tree.",
        "hook_promise": "Learn whether the wave was meant for Kito, a passerby, or someone else.",
        "premise": "A wave between Jun and Kito keeps arriving at the wrong moment, turning a simple greeting into an increasingly elaborate guessing game.",
        "protagonist": "jun",
        "motivation": "Jun wants to greet Kito without interrupting whatever Kito is doing.",
        "conflict": "Both friends think the other's wave was meant for someone else.",
        "obstacle": "They keep reacting to guessed intentions instead of asking.",
        "antagonist_or_obstacle": "A harmless misunderstanding and the characters' hesitation.",
        "escalation": ["One wave is answered too early.", "A second wave is mistaken for a goodbye.", "The friends make bigger signals from farther away."],
        "unexpected_development": "The largest gesture is harder to read than a simple wave and smile.",
        "climax": "Jun walks closer and makes a small, unmistakable invitation.",
        "resolution": "Kito joins Jun on the path.",
        "emotional_payoff": "A small honest gesture can be clearer than an impressive one.",
        "twist": "The friends were not missing each other's signals; they were making the signals too complicated.",
        "ending_type": "gesture callback",
        "story_structure": ["hook", "introduce the distant friends", "set a say-hello goal", "wave is answered too soon", "signals grow elaborate", "choose a simple approach", "small wave is understood", "walk together", "exchange a clear greeting", "repeat the opening wave with a smile"],
        "narration_structure": "misread signal, playful variations, silence before choice, direct payoff",
        "dialogue_signature": "questions replace guesses at the turning point",
        "visual_moments": ["wave answered from behind a tree", "oversized goodbye gesture", "small wave in close-up", "opening image repeated with both friends in frame"],
        "props": [],
        "effects": ["puff", "sparkle"],
        "actions": ["wave", "reach", "stroll"],
        "expressions": ["nervous", "shock", "soft", "relief"],
        "camera_coverage": ["long-lens two-shot", "occluded reveal", "close-up gesture", "tracking two-shot"],
    },
    {
        "id": "the-quietest-parade",
        "title": "The Quietest Parade",
        "genre": "surreal comedy",
        "archetype": "a grand plan becomes a smaller and funnier version of itself",
        "narrative_engine": "scale contrast between a character's grand gestures and a tiny audience",
        "narrative_engine_id": "scale_contrast_comedy",
        "hook_category": "contradiction",
        "hook_mechanism": "Kito opens both arms for a huge parade, but only one leaf drifts by.",
        "hook_promise": "Find out how Kito will make a parade for an audience of one.",
        "premise": "Kito plans the grandest lakeside parade ever, while Jun keeps pointing out that the whole audience is one leaf and one friend.",
        "protagonist": "kito",
        "motivation": "Kito wants to make a moment that feels grand and unforgettable.",
        "conflict": "Kito's oversized plan keeps getting interrupted by the quiet scale of the park.",
        "obstacle": "Every grand gesture makes the small audience feel farther away.",
        "antagonist_or_obstacle": "Kito's belief that a moment must be enormous to matter.",
        "escalation": ["A grand opening pose gets no response.", "Kito adds more gestures.", "Jun responds only with one small wave."],
        "unexpected_development": "Kito discovers the tiny parade works best when it is meant for one friend.",
        "climax": "The two friends make one small, perfectly synchronized parade step.",
        "resolution": "They bow to the leaf and then to each other.",
        "emotional_payoff": "A small moment can be important when it is shared.",
        "twist": "The audience was never too small; the performance was aimed too wide.",
        "ending_type": "tiny-scale punchline",
        "story_structure": ["hook", "announce the parade", "set a grandness goal", "first pose gets no response", "gestures grow bigger", "choose a smaller audience", "one friend joins", "perform one shared step", "bow to the leaf", "hold on a small smile"],
        "narration_structure": "grand claim, visual undercut, escalating scale, intimate reveal, quiet punchline",
        "dialogue_signature": "grand announcements answered by tiny observations",
        "visual_moments": ["huge parade pose with one leaf", "Kito's increasingly large arms", "Jun's tiny wave", "two friends bowing to a leaf"],
        "props": [],
        "effects": ["leaf", "burst"],
        "actions": ["open", "march", "stroll", "stand"],
        "expressions": ["grin", "shock", "soft", "laugh"],
        "camera_coverage": ["extreme wide", "close reaction", "low angle", "quiet centered ending"],
    },
]


def generate_concepts(topic=None, seconds=60, seed=None, history_path=HISTORY_PATH, catalog=None,
                      environment=None, previous_environment=None):
    if not isinstance(seconds, int) or isinstance(seconds, bool) or not 15 <= seconds <= 180:
        raise ValueError("Concept duration must be an integer from 15 to 180 seconds")
    catalog = catalog or load_catalog()
    if len(catalog["characters"]) < 2:
        raise RuntimeError("The concept blueprints require two verified Vintage character cards")
    history = load_history(history_path)
    seed_value = str(seed if seed is not None else secrets.token_hex(8))
    rng = random.Random(seed_value)
    available = environments(catalog)
    sets = catalog.get("sets", {})
    if environment is None:
        choices = [ident for ident in sets if ident != previous_environment] or list(sets)
        environment = rng.choice(choices) if choices else catalog["environment"]["id"]
    if environment not in available:
        raise ValueError(f"Unknown Vintage environment {environment!r}; choose from {', '.join(available)}")
    reusable = environment in sets
    environment_props = available[environment]["world_object_ids"]
    characters = catalog["characters"][:2]
    layout_seed = None
    if reusable:
        characters = rng.sample(catalog["characters"][2:], 2)
        layout_seed = rng.getrandbits(32)
    candidates = []
    for blueprint in BLUEPRINTS:
        if reusable and blueprint["id"] in {"bench-seat-standoff", "last-boat-before-dawn",
                                            "one-boat-two-captains", "cloud-curtain"}:
            continue
        blueprint = _adapt_blueprint(blueprint, characters, sets[environment]["label"] if reusable else None)
        if not set(blueprint["actions"]) <= set(catalog["character_modes"]) | set(catalog["arm_poses"]):
            continue
        if blueprint["protagonist"] not in characters:
            continue
        if not set(blueprint["expressions"]) <= set(catalog["expressions"]):
            continue
        if not set(blueprint["effects"]) <= set(catalog["effect_cards"]):
            continue
        if not set(blueprint["props"]) <= set(catalog["held_props"]) | set(environment_props):
            continue
        concept = _make_concept(blueprint, seconds, topic, catalog, characters, environment, layout_seed)
        concept["originality_review"] = review_originality(_identity(concept), history)
        candidates.append(concept)
    candidates = [
        concept for concept in candidates
        if not concept["originality_review"]["most_similar"]
        or not concept["originality_review"]["most_similar"]["above_threshold"]
    ]
    rng.shuffle(candidates)
    candidates.sort(key=lambda item: (
        item["originality_review"]["most_similar"]["similarity_score"]
        if item["originality_review"]["most_similar"] else 0
    ))
    selected = []
    used_engines = set()
    for concept in candidates:
        if concept["narrative_engine"] in used_engines:
            continue
        selected.append(concept)
        used_engines.add(concept["narrative_engine"])
        if len(selected) == 5:
            break
    if len(selected) < 5:
        raise RuntimeError(
            f"Only {len(selected)} distinct, low-similarity concepts remain; review history or create new story engines"
        )
    return {
        "pack_id": f"concept-pack-{datetime.now().astimezone().strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}",
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "topic_lens": topic or "",
        "target_audience": TARGET_AUDIENCE,
        "duration_seconds": seconds,
        "fps": FPS,
        "seed": seed_value,
        "history_count": len(history["episodes"]),
        "originality_note": "Similarity is advisory and does not determine copyright, policy, or monetization eligibility.",
        "concepts": selected,
    }


def write_concept_pack(pack, destination_root=PACKS_DIR):
    destination_root = Path(destination_root)
    destination = destination_root / _slug(pack["pack_id"])
    destination.mkdir(parents=True, exist_ok=False)
    json_path = destination / "concept-pack.json"
    markdown_path = destination / "concept-pack.md"
    json_path.write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_concept_pack(pack), encoding="utf-8")
    return destination


def render_concept_pack(pack):
    blocks = []
    for number, concept in enumerate(pack["concepts"], 1):
        anchors = concept["story_beats"]
        frames = pack["duration_seconds"] * FPS
        beat_lines = [
            f"| {index + 1} | {index * frames // len(anchors)}-{(index + 1) * frames // len(anchors) - 1} | {beat} |"
            for index, beat in enumerate(anchors)
        ]
        top = concept["originality_review"]["most_similar"]
        score = f"{top['similarity_score']}% vs. {top['title']}" if top else "no approved episode history"
        blocks.append(f"""## {number}. {concept['title']}

- **Premise:** {concept['premise']}
- **Audience / duration:** Ages 4-9 and families; {pack['duration_seconds']} seconds
- **Genre / narrative engine:** {concept['genre']} / {concept['narrative_engine']}
- **Hook:** {concept['hook']['text']} (category: {concept['hook']['category']}; advisory score: {concept['hook']['score']}/100)
- **Protagonist / motivation:** {concept['protagonist']} / {concept['motivation']}
- **Conflict / obstacle:** {concept['conflict']} / {concept['obstacle']}
- **Escalation:** {' '.join(concept['escalation'])}
- **Unexpected development:** {concept['unexpected_development']}
- **Climax:** {concept['climax']}
- **Resolution / emotional payoff:** {concept['resolution']} / {concept['emotional_payoff']}
- **Twist / ending:** {concept['twist']} / {concept['ending_type']}
- **Distinctive visuals:** {'; '.join(concept['visual_moments'])}
- **Required assets:** {json.dumps(concept['required_assets'], ensure_ascii=False)}
- **Originality comparison:** {score}; advisory, not a monetization verdict.

| Beat | Frames | Story purpose |
|---|---:|---|
{chr(10).join(beat_lines)}

### Prompt for external scriptwriter

{concept['scriptwriter_prompt']}
""")
    return f"""# Vintage Story Concept Pack

**Audience:** Ages 4-9 and families  
**Duration:** {pack['duration_seconds']} seconds at 30 fps  
**Renderer environment:** {pack['concepts'][0]['required_assets']['environment']}

**Topic lens:** {pack['topic_lens'] or 'open'}  

Five concepts are selected from different narrative engines and compared with {pack['history_count']} approved episode(s). Similarity scores are advisory only.

{chr(10).join(blocks)}
"""


def _make_concept(blueprint, seconds, topic, catalog, characters, environment, layout_seed):
    ratings = {
        "immediate_comprehension": 4,
        "curiosity_gap": 4,
        "visual_impact": 4,
        "story_relevance": 5,
        "promise_payoff_consistency": 5,
        "age_suitability": 5,
    }
    concept = {
        "concept_id": blueprint["id"],
        "title": blueprint["title"],
        "premise": blueprint["premise"],
        "target_audience": TARGET_AUDIENCE,
        "duration_seconds": seconds,
        "genre": blueprint["genre"],
        "archetype": blueprint["archetype"],
        "narrative_engine": blueprint["narrative_engine"],
        "narrative_engine_id": blueprint["narrative_engine_id"],
        "hook_category": blueprint["hook_category"],
        "hook": {
            "category": blueprint["hook_category"],
            "mechanism": blueprint["hook_mechanism"],
            "text": blueprint["hook_mechanism"],
            "promise": blueprint["hook_promise"],
            "payoff": blueprint["resolution"],
            "payoff_beat_id": "resolution",
            "ratings": ratings,
            "score": score_hook(ratings)["score"],
        },
        "protagonist": blueprint["protagonist"],
        "other_character": characters[1] if blueprint["protagonist"] == characters[0] else characters[0],
        "motivation": blueprint["motivation"],
        "conflict": blueprint["conflict"],
        "obstacle": blueprint["obstacle"],
        "antagonist_or_obstacle": blueprint["antagonist_or_obstacle"],
        "escalation": list(blueprint["escalation"]),
        "unexpected_development": blueprint["unexpected_development"],
        "climax": blueprint["climax"],
        "resolution": blueprint["resolution"],
        "emotional_payoff": blueprint["emotional_payoff"],
        "twist": blueprint["twist"],
        "ending_type": blueprint["ending_type"],
        "story_beats": list(blueprint["story_structure"]),
        "narrative_structure": list(blueprint["story_structure"]),
        "narration_structure": blueprint["narration_structure"],
        "dialogue_signature": blueprint["dialogue_signature"],
        "visual_moments": list(blueprint["visual_moments"]),
        "topic_lens": topic or "",
        "required_assets": {
            "environment": environment,
            "characters": [blueprint["protagonist"], characters[1] if blueprint["protagonist"] == characters[0]
                           else characters[0]],
            "props": list(blueprint["props"]),
            "effects": list(blueprint["effects"]),
            "actions": list(blueprint["actions"]),
            "character_modes": [item for item in blueprint["actions"] if item in catalog["character_modes"]],
            "arm_poses": [item for item in blueprint["actions"] if item in catalog["arm_poses"]],
            "expressions": list(blueprint["expressions"]),
            "camera_coverage": list(blueprint["camera_coverage"]),
            "custom_requirements": [],
        },
        "renderer_capability_note": "Use the selected environment and listed capabilities; other assets require custom work.",
        "scriptwriter_prompt": "",
    }
    if layout_seed is not None:
        concept["required_assets"]["layout_seed"] = layout_seed
    concept["scriptwriter_prompt"] = _scriptwriter_prompt(concept, catalog)
    return concept


def _scriptwriter_prompt(concept, catalog):
    assets = concept["required_assets"]
    layout = f" Use layout_seed {assets['layout_seed']}." if "layout_seed" in assets else ""
    return f"""Write an original family-friendly narration and a complete shot-by-shot episode specification for "{concept['title']}" for viewers ages 4-9. Do not write or modify renderer code.

Approved premise: {concept['premise']}
Narrative engine: {concept['narrative_engine']}
Hook and promise: {concept['hook']['text']} / {concept['hook']['promise']}
Protagonist and motivation: {concept['protagonist']} / {concept['motivation']}
Conflict and obstacle: {concept['conflict']} / {concept['obstacle']}
Escalation: {' '.join(concept['escalation'])}
Reveal: {concept['unexpected_development']}
Climax: {concept['climax']}
Resolution and emotional payoff: {concept['resolution']} / {concept['emotional_payoff']}
Twist: {concept['twist']}
Target: {concept['duration_seconds']} seconds, 30 fps, {concept['duration_seconds'] * FPS} frames.

Use the episode schema at story_intelligence/episode.schema.json. Use environment `{assets['environment']}`.{layout} Cast: {', '.join(assets['characters'])} (each outfit matches its card ID). Actions/modes: {', '.join(catalog['character_modes'])}. Arm poses: {', '.join(catalog['arm_poses'])}. Expressions: {', '.join(catalog['expressions'])}. Held props: {', '.join(catalog['held_props'])}. Effects: {', '.join(catalog['effect_cards'])}. Lighting: {', '.join(catalog['lighting_presets'])}.

Include a hook-payoff beat id, varied camera angles and moves, clear visual action that works without narration, character motivations and decisions, sound/music cue sheets, a memorable ending, and continuity notes. Keep the plot materially different from previous episodes. Do not claim cues are renderer-playable audio; sound is mixed externally. Return one JSON episode object only. Mark any unsupported art as custom requirements; do not invent built-in assets."""


def _identity(concept):
    return {
        "episode_id": concept["concept_id"],
        "title": concept["title"],
        "premise": concept["premise"],
        "genre": concept["genre"],
        "archetype": concept["archetype"],
        "narrative_engine": concept["narrative_engine"],
        "narrative_engine_id": concept["narrative_engine_id"],
        "hook_category": concept["hook_category"],
        "main_character": concept["protagonist"],
        "character_motivations": [concept["motivation"]],
        "central_conflict": concept["conflict"],
        "antagonist_or_obstacle": concept["antagonist_or_obstacle"],
        "environment": concept["required_assets"]["environment"],
        "important_props": concept["required_assets"]["props"],
        "emotional_arc": [concept["motivation"], concept["emotional_payoff"]],
        "major_turning_points": concept["escalation"],
        "twist": concept["twist"],
        "resolution": concept["resolution"],
        "ending_type": concept["ending_type"],
        "narrative_structure": concept["narrative_structure"],
        "narration_structure": concept["narration_structure"],
        "dialogue_signature": concept["dialogue_signature"],
        "distinctive_visual_moments": concept["visual_moments"],
    }


def _adapt_blueprint(blueprint, characters, setting):
    adapted = deepcopy(blueprint)
    replacements = {"jun": characters[0], "kito": characters[1]}

    def replace(value):
        if isinstance(value, dict):
            return {key: replace(item) for key, item in value.items()}
        if isinstance(value, list):
            return [replace(item) for item in value]
        if isinstance(value, str):
            if value.lower() in replacements:
                return replacements[value.lower()]
            for old, new in replacements.items():
                value = re.sub(rf"\b{old}\b", new.title(), value, flags=re.IGNORECASE)
        if setting:
            value = re.sub(r"\blakeside(?: path| bench)?\b", lambda match: {
                "lakeside path": setting, "lakeside bench": "seat"
            }.get(match[0], setting), value)
            value = re.sub(r"\bpark\b", setting, value)
            value = re.sub(r"\bbench\b", "seat", value)
            value = re.sub(r"\btree\b", "plant", value)
        return value

    return replace(adapted)


def _slug(value):
    slug = re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value.lower())).strip("-")
    return slug or "concept-pack"
