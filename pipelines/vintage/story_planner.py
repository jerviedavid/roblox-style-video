"""Asset-aware concept planning for the isolated Vintage animation pipeline."""

import hashlib
import json
import random
import re
import secrets
import zipfile
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKSPACE = ROOT / "pipelines" / "vintage" / "workspace"
PROJECT = WORKSPACE / "video"
PLUGIN_ARCHIVE = ROOT / "skills" / "dskills" / "dskills1" / "2D-Vintage-Animation.plugin"
PLANNING = WORKSPACE / "planning"
FPS = 30

MOTIFS = [
    {
        "id": "leaf",
        "name": "a golden leaf",
        "asset": "leaf effect card",
        "asset_type": "effect_cards",
        "asset_key": "leaf",
        "hook": "A golden leaf lands on the bench, then lifts against the wind.",
        "reveal": "The leaf marks small places where the friends once helped each other, not a way out of the park.",
        "reversal": "They were not following a mysterious stranger; they were retracing kindness they had already shared.",
        "payoff": "They leave one final leaf beside the path as a promise to notice each other again.",
    },
    {
        "id": "sun",
        "name": "a tiny smiling sun",
        "asset": "sunny effect card",
        "asset_type": "effect_cards",
        "asset_key": "sunny",
        "hook": "A tiny sun-shaped glow appears above the lake before sunrise.",
        "reveal": "The glow appears when one friend turns toward the person already standing beside them.",
        "reversal": "The sign was never pointing toward someone missing; it was revealing the friend who had stayed.",
        "payoff": "They walk toward the real sunrise together, leaving the glow behind.",
    },
    {
        "id": "photo",
        "name": "a drifting photograph",
        "asset": "held photo prop",
        "asset_type": "held_props",
        "asset_key": "photo",
        "hook": "A photograph keeps returning to the empty seat on the lakeside bench.",
        "reveal": "One friend points out the little heart between the two figures that the other had overlooked.",
        "reversal": "The photo is not evidence that their best days are over; it shows they were happiest when they noticed each other.",
        "payoff": "They lower the photo and make a new memory together.",
    },
    {
        "id": "heart",
        "name": "a glowing heart",
        "asset": "heart effect card and glowing world links",
        "asset_type": "effect_cards",
        "asset_key": "heart",
        "hook": "A small glowing heart appears between two friends who are not speaking.",
        "reveal": "It grows brighter not when either friend wins, but when one finally listens to the other.",
        "reversal": "The heart was not measuring who was right; it was responding to the moment they understood each other.",
        "payoff": "They stop chasing the light and notice the person beside them.",
    },
    {
        "id": "mug",
        "name": "a warm mug",
        "asset": "mug effect card",
        "asset_type": "effect_cards",
        "asset_key": "mug",
        "hook": "A glowing image of a warm mug appears on the bench just as the park goes quiet.",
        "reveal": "The little image brightens when one friend makes room for the other, just as a friend once did for them.",
        "reversal": "The mug is not a prize to find; it recalls the quiet company one friend had mistaken for nothing.",
        "payoff": "The image fades, but the friends stay and share the quiet bench.",
    },
    {
        "id": "shield",
        "name": "a little heart-shield",
        "asset": "shield effect card",
        "asset_type": "effect_cards",
        "asset_key": "shield",
        "hook": "A tiny heart-shaped shield floats between a nervous friend and the lake.",
        "reveal": "It grows whenever the friend takes one small brave step toward crossing the pier.",
        "reversal": "The shield was never rescuing the lead; their friend was waiting nearby while they found their courage.",
        "payoff": "They cross the pier side by side, and the shield fades.",
    },
    {
        "id": "sparkle",
        "name": "a trail of impossible sparkles",
        "asset": "sparkle effect card",
        "asset_type": "effect_cards",
        "asset_key": "sparkle",
        "hook": "A trail of sparkles appears on the path and stops at the pier's edge.",
        "reveal": "The trail marks little kindnesses the friends once did for each other without noticing.",
        "reversal": "The sparkles were not leading to a hidden treasure; they were showing what the friends already meant to each other.",
        "payoff": "They add one last sparkle by helping someone else.",
    },
    {
        "id": "dream",
        "name": "a tiny dream bubble",
        "asset": "dream effect card",
        "asset_type": "effect_cards",
        "asset_key": "dream",
        "hook": "A dream bubble floats over the bench, showing a place neither friend has seen.",
        "reveal": "The bubble is assembled from ordinary details in the park that the friends remember differently.",
        "reversal": "The dream is not a faraway place; it is the familiar park seen through both friends' memories.",
        "payoff": "They point out their favorite details and explore the park together.",
    },
]

THEMES = {
    "patience": ("waiting for the right moment", "{lead} keeps rushing ahead whenever {friend} asks them to wait."),
    "courage": ("taking one small step despite being afraid", "{lead} is afraid to cross the pier alone, but will not admit why."),
    "belonging": ("finding a place beside someone", "{lead} assumes {friend} has forgotten their promise to meet at the park."),
    "honesty": ("saying the thing both friends are avoiding", "{lead} pretends everything is fine instead of telling {friend} what is wrong."),
    "change": ("accepting that a familiar place can feel different", "{lead} keeps trying to recreate a perfect day that has already passed."),
    "kindness": ("noticing a quiet act that usually goes unseen", "{lead} mistakes {friend}'s small act of care for a goodbye."),
    "curiosity": ("following a strange clue without knowing where it leads", "{lead} follows every clue except the one offered by {friend}."),
    "gratitude": ("recognizing the value of an ordinary shared moment", "{lead} searches for a grand surprise and overlooks the quiet thing {friend} keeps doing."),
}

LOCATIONS = [
    "the lakeside bench",
    "the end of the wooden pier",
    "the flower beds beside the shore path",
    "the lamplit path above the lake",
    "the water's edge beneath the trees",
    "the quiet path with the distant houses behind it",
]


def _read_source(relative_path):
    """Read the live project source, or fall back to the bundled plugin archive."""
    project_file = PROJECT / "web" / relative_path
    if project_file.is_file():
        return project_file.read_text(encoding="utf-8")

    kit_path = f"skills/2d-vintage-animation/kit/web/{relative_path}"
    if PLUGIN_ARCHIVE.is_file():
        with zipfile.ZipFile(PLUGIN_ARCHIVE) as archive:
            if kit_path in archive.namelist():
                return archive.read(kit_path).decode("utf-8")
    raise FileNotFoundError(
        f"Cannot discover Vintage assets: missing {project_file} and bundled source {kit_path}"
    )


def _source_label(relative_path):
    project_file = PROJECT / "web" / relative_path
    if project_file.is_file():
        return project_file.relative_to(ROOT).as_posix()
    kit_path = f"skills/2d-vintage-animation/kit/web/{relative_path}"
    return f"{PLUGIN_ARCHIVE.relative_to(ROOT).as_posix()}!/{kit_path}"


def _object_keys(source, name):
    match = re.search(rf"\b{name}\s*=\s*\{{(.*?)^\s*\}};", source, re.MULTILINE | re.DOTALL)
    if not match:
        return []
    return re.findall(r"^\s*([A-Za-z_$][\w$]*)\s*:", match.group(1), re.MULTILINE)


def discover_assets():
    cast = _read_source("cast.js")
    toonbase = _read_source("toonbase.js")
    main = _read_source("main.js")

    face_match = re.search(r"const\s+FACE\s*=\s*\{(.*?)^\s*\};", toonbase, re.MULTILINE | re.DOTALL)
    faces = re.findall(r"^\s*([A-Za-z_$][\w$]*)\s*:", face_match.group(1), re.MULTILINE) if face_match else []
    pose_source = cast.split("// ---------- held props", 1)[0]
    poses = list(dict.fromkeys(re.findall(r"case\s+'([^']+)'", pose_source)))
    prop_source = cast.split("// ---------- held props", 1)[1].split("// ---------- small shared shapes", 1)[0]
    props = list(dict.fromkeys(re.findall(r"kind\s*===\s*'([^']+)'", prop_source)))
    fx_source = cast.split("export function drawFx", 1)[1]
    effects = list(dict.fromkeys(re.findall(r"case\s+'([^']+)'", fx_source)))
    templates = _object_keys(cast, "OUT")
    if not templates or not faces or not poses or not props or not effects:
        raise ValueError("Could not identify all Vintage cast, expression, pose, prop, and effect assets from source")
    if len(templates) < 2:
        raise ValueError("Story planning needs at least two available character templates")

    locations = [
        "grassy park and flower beds",
        "lakeshore and open water",
        "stone shoreline and paved paths",
        "wooden bench and lampposts",
        "wooden pier",
        "trees, bushes, distant hills, and small houses",
    ]
    if "const bench = grp" not in main or "const pierM" not in main:
        raise ValueError("Could not confirm the built-in bench and pier in Vintage web/main.js")

    return {
        "pipeline": "Vintage 2D Animation",
        "source_of_truth": [
            _source_label("cast.js"),
            _source_label("toonbase.js"),
            _source_label("main.js"),
        ],
        "characters": {
            "available_templates": templates,
            "customization": "The renderer supports custom color palettes and styling through web/cast.js; new cast designs require implementation work.",
        },
        "expressions": faces,
        "character_poses": poses,
        "held_props": props,
        "effect_cards": effects,
        "existing_environment": locations,
        "production_limits": [
            "The set is a single built-in lakeside park; other locations require custom environment work.",
            "The listed characters, poses, props, and effect cards are renderer capabilities, not separate downloadable image/model files.",
            "Do not assume an unlisted prop or character exists. Mark requested additions as custom work.",
            "Use the existing 9:16, 1080 x 1920, 30 fps composition unless the brief explicitly changes it.",
        ],
    }


def _fingerprint(concept):
    value = "|".join((concept["theme"], concept["motif_id"], concept["conflict"], concept["location"]))
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _used_fingerprints(plans_dir):
    used = set()
    if plans_dir.is_dir():
        for path in plans_dir.glob("*/story-brief.json"):
            try:
                saved_plan = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as error:
                raise ValueError(f"Cannot check uniqueness; invalid saved plan: {path}") from error
            try:
                used.add(saved_plan["fingerprint"])
            except KeyError as error:
                raise ValueError(f"Cannot check uniqueness; missing fingerprint in {path}") from error
    return used


def _make_concept(rng, topic, character_templates, available_motifs):
    theme = rng.choice(list(THEMES))
    lesson, conflict_template = THEMES[theme]
    motif = rng.choice(available_motifs)
    location = rng.choice(LOCATIONS)
    character, friend = rng.sample(character_templates, 2)
    lead_name, friend_name = character.replace("_", " ").title(), friend.replace("_", " ").title()
    conflict = conflict_template.format(lead=lead_name, friend=friend_name)
    title = {
        "leaf": "The Leaf That Wouldn't Land",
        "sun": "The Sun in the Lake",
        "photo": "The Photograph That Found Its Way Home",
        "heart": "The Heart Between Two Friends",
        "mug": "The Warm Mug on the Empty Bench",
        "shield": "The Little Shield at the Water's Edge",
        "sparkle": "The Sparkles Along the Pier",
        "dream": "The Dream Bubble at the Bench",
    }[motif["id"]]

    topic_line = f"Audience/topic lens: {topic.strip()}" if topic and topic.strip() else None
    return {
        "title": title,
        "theme": theme,
        "theme_lesson": lesson,
        "motif_id": motif["id"],
        "motif": motif["name"],
        "motif_asset": motif["asset"],
        "motif_asset_key": motif["asset_key"],
        "motif_asset_type": motif["asset_type"],
        "hook": motif["hook"],
        "reveal": motif["reveal"],
        "payoff": motif["payoff"],
        "conflict": conflict,
        "location": location,
        "lead": character,
        "friend": friend,
        "lead_name": lead_name,
        "friend_name": friend_name,
        "reversal": motif["reversal"],
        "topic": topic_line,
    }


def _slug(value):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value.lower())).strip("-")


def _duration_words(seconds):
    return round(seconds * 3.7)


def _render_brief(concept, seconds, inventory):
    duration_frames = seconds * FPS
    beats = [
        ("Hook", 0.00, 0.10, concept["hook"]),
        ("Setup", 0.10, 0.28, f"Establish {concept['lead_name']} and {concept['friend_name']} at {concept['location']}; show the unresolved problem."),
        ("Escalation", 0.28, 0.52, "The motif appears in new places as the friends test their assumptions; use only the listed set and effect assets."),
        ("Turn", 0.52, 0.72, concept["reveal"] + " " + concept["reversal"]),
        ("Choice", 0.72, 0.88, f"{concept['lead_name']} acts on the lesson of {concept['theme']}: {concept['theme_lesson']}."),
        ("Payoff", 0.88, 1.00, concept["payoff"]),
    ]
    beat_lines = []
    for label, start, end, description in beats:
        a = round(duration_frames * start)
        b = round(duration_frames * end)
        beat_lines.append(f"| {label} | {a}-{b} | {a / FPS:.1f}-{b / FPS:.1f}s | {description} |")
    topic = f"\n**Topic lens:** {concept['topic'].split(': ', 1)[1]}\n" if concept["topic"] else ""
    return f"""# {concept['title']} — story concept brief

**Target:** Vintage 2D Animation · {seconds}s · 9:16 · 30 fps ({duration_frames} frames)
**Theme:** {concept['theme']} — {concept['theme_lesson']}
**Logline:** At {concept['location']}, {concept['lead_name']} and {concept['friend_name']} follow {concept['motif']} while they face this conflict: {concept['conflict']} The apparent meaning is overturned, and a simple choice reveals what they actually need.
{topic}
## Originality anchors

- **Visual hook:** {concept['hook']}
- **Character conflict:** {concept['conflict']}
- **Reversal:** {concept['reversal']}
- **Emotional reveal:** {concept['reveal']}
- **Payoff:** {concept['payoff']}
- **Distinct combination:** {concept['theme']} + {concept['motif']} + {concept['location']}

## Asset plan — confirm assets before scriptwriting

### Ready in the renderer

- **Cast:** {', '.join(inventory['characters']['available_templates'])}; assign {concept['lead_name']} as lead and {concept['friend_name']} as the second character.
- **Motif visual:** {concept['motif_asset']}.
- **Environment:** {concept['location']} in the existing lakeside park.
- **Character poses:** {', '.join(inventory['character_poses'])}.
- **Expressions:** {', '.join(inventory['expressions'])}.
- **Effects:** {', '.join(inventory['effect_cards'])}.
- **Other built-in world elements:** {', '.join(inventory['existing_environment'])}.

### Not included / do not invent

{chr(10).join(f"- {item}" for item in inventory['production_limits'])}

## Script beats

| Beat | Frames | Approx. time | Story action |
|---|---:|---:|---|
{chr(10).join(beat_lines)}

## Asset readiness

**Ready:** {concept['motif_asset']}, {', '.join(inventory['characters']['available_templates'])} character cards, existing lakeside park and pier, built-in expressions/poses/effects.
**Custom work:** Only required if the final script introduces a new character, location, or prop not listed above. Have the scriptwriter flag such requests rather than silently adding them.
"""


def _render_prompt(concept, seconds, inventory):
    expected_words = _duration_words(seconds)
    assets = json.dumps(inventory, ensure_ascii=False, indent=2)
    return f"""# Prompt for the external scriptwriting AI

Write the spoken narration and a frame-aware shot plan for the approved concept below. Do not generate or edit renderer code.

## Approved concept

- Title: {concept['title']}
- Theme: {concept['theme']} — {concept['theme_lesson']}
- Logline: At {concept['location']}, {concept['lead_name']} and {concept['friend_name']} follow {concept['motif']} while they face this conflict: {concept['conflict']}
- Audience/topic lens: {concept['topic'].split(': ', 1)[1] if concept['topic'] else 'broad family-friendly audience'}
- Hook: {concept['hook']}
- Conflict: {concept['conflict']}
- Reversal: {concept['reversal']}
- Reveal: {concept['reveal']}
- Payoff: {concept['payoff']}
- Approved visual motif asset: {concept['motif_asset']}

## Asset inventory from the actual Vintage renderer

```json
{assets}
```

## Deliverables

1. A distinct, original narration of about {expected_words} spoken words for {seconds} seconds at roughly 3.7 words per second. Start with a visual hook; build through setup and escalating actions; land the reversal and emotional payoff cleanly. Write natural spoken English with no production directions mixed into the narration.
2. A shot table that covers frames 0-{seconds * FPS - 1} at 30 fps. Use one row per sentence or compact phrase. Include frame range, narration words, visible action, character pose/expression, camera size/move, lighting, and optional SFX cue. Frame 0 must already show the hook.
3. Keep the plot specific to these two friends and this unusual visual event. Avoid generic moralizing, familiar fable retreads, borrowed/copyrighted characters, and endings that merely explain the theme.

## Asset constraints

- Use only the listed character templates, existing lakeside park locations, supported poses, expressions, props, and effects.
- Never claim an unlisted object, character, or location is already available. If essential, mark it **CUSTOM ASSET REQUIRED** in the shot table and suggest a listed-asset alternative.
- Keep the story visually understandable without captions and avoid dialogue-dependent visual beats.
- Do not write code or change the approved concept, motif, or twist.

Return the narration first, then the frame-numbered shot table, then a short list of any custom assets (write “None” if none).
"""


def create_plan(topic=None, seconds=60, seed=None):
    if not 15 <= seconds <= 180:
        raise ValueError("Planning duration must be between 15 and 180 seconds")
    plans_dir = PLANNING / "plans"
    plans_dir.mkdir(parents=True, exist_ok=True)
    inventory = discover_assets()
    available_motifs = [
        motif for motif in MOTIFS
        if motif["asset_key"] in inventory[motif["asset_type"]]
    ]
    if not available_motifs:
        raise ValueError("No story motifs are supported by the assets discovered in the Vintage renderer")
    used = _used_fingerprints(plans_dir)
    seed_value = seed if seed is not None else secrets.token_hex(16)
    for attempt in range(1000):
        rng = random.Random(f"{seed_value}:{attempt}")
        concept = _make_concept(
            rng, topic, inventory["characters"]["available_templates"], available_motifs
        )
        fingerprint = _fingerprint(concept)
        if fingerprint not in used:
            break
    else:
        raise RuntimeError("Could not create a unique plan after 1000 attempts; try another seed or topic")

    concept.update({
        "fingerprint": fingerprint,
        "seed": str(seed_value),
        "uniqueness_attempt": attempt + 1,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "duration_seconds": seconds,
    })
    base = _slug(concept["title"]) or "vintage-story"
    destination = plans_dir / f"{base}-{secrets.token_hex(3)}"
    destination.mkdir()
    (destination / "story-brief.json").write_text(
        json.dumps(concept, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (destination / "asset-inventory.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (destination / "story-brief.md").write_text(
        _render_brief(concept, seconds, inventory), encoding="utf-8"
    )
    (destination / "script-generation-prompt.md").write_text(
        _render_prompt(concept, seconds, inventory), encoding="utf-8"
    )
    return destination


def write_discovery_report():
    inventory = discover_assets()
    output = PLANNING / "asset-inventory.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output
