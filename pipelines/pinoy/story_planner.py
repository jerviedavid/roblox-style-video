"""Discover Pinoy studio assets and create unique, asset-aware story briefs."""

import hashlib
import json
import random
import re
import secrets
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKSPACE = ROOT / "pipelines" / "pinoy" / "workspace"
STUDIO = WORKSPACE / "pinoy-animated-shorts"
SOURCE = (ROOT / "skills" / "dskills" / "skill1rick"
          / "drive-download-20261218T085114Z-1-001"
          / "pinoy-animated-shorts" / "pinoy-animated-shorts")
CODE = STUDIO / "code"
PLANNING = WORKSPACE / "planning"
FPS = 30

STORY_WORLDS = [
    {
        "id": "barrio",
        "label": "Philippine barrio and nipa-hut world",
        "story_id": "02_fe_del_mundo",
        "kit": "barrio",
        "location": "a nipa-hut interior opening onto a barrio yard and riverbank",
        "motifs": [
            ("nested bamboo baskets", "NestedBaskets", "The smallest basket keeps appearing in a different place each morning."),
            ("clothesline and single shirt", "Clothesline", "A shirt keeps returning to the line after its owner has folded it away."),
            ("lit gasera", "Gasera", "An oil lamp refuses to go out whenever someone is about to leave."),
            ("river crossing", "River", "A small object appears on the opposite riverbank whenever the friends disagree."),
            ("paper card", "Card", "A blank card reveals a new drawing only after someone helps a neighbor."),
        ],
        "cast": ["fe", "nanay", "lolo", "aling", "mang"],
        "visual_warning": "The kit depicts a specific period barrio setting. Do not mix it with modern props or change the historical period without custom assets.",
    },
    {
        "id": "downtown",
        "label": "1930s downtown street",
        "story_id": "01_example",
        "kit": "downtown",
        "location": "a 1930s downtown sidewalk and storefront block",
        "motifs": [
            ("street clock", "StreetClock", "The street clock seems to lose a minute every time the friends argue."),
            ("passing car", "Car", "The same brightly colored car passes the same corner at the wrong time."),
            ("street-side meter", "Meter", "A coin appears in the meter just before the friends give up on their plan."),
        ],
        "cast": ["youngman", "grandma", "youngwoman", "kid"],
        "visual_warning": "This is the bundled 1930s downtown kit, not a Filipino barrio. Identify it honestly or mark a Filipino street conversion as custom environment work.",
    },
    {
        "id": "grocery",
        "label": "1930s corner grocery",
        "story_id": "01_example",
        "kit": "grocery",
        "location": "inside and outside a 1930s corner grocery",
        "motifs": [
            ("folding-chair shopping cart", "Cart", "A cart rolls back to the same aisle whenever one friend avoids the other's question."),
            ("grocery-store shelf", "Set", "A character searches the shelves for a missing item, while their friend has already placed it in the cart."),
            ("grocery-store checkout", "Set", "The characters race to finish shopping but discover they have each chosen something the other needs."),
        ],
        "cast": ["youngman", "grandma", "shopper", "shopper2", "kid"],
        "visual_warning": "This is the bundled 1930s US-style grocery. Do not portray it as a Filipino store without custom art and set changes.",
    },
]

THEMES = [
    ("pagdamay", "showing up for someone through a small, practical act"),
    ("katapatan", "being honest before a misunderstanding grows"),
    ("tapang", "taking one manageable step despite fear"),
    ("pakikinig", "noticing what someone is saying without words"),
    ("pagbabago", "letting a familiar routine change without losing its meaning"),
    ("pasasalamat", "recognizing care that has been present all along"),
    ("pagkakaisa", "solving a problem by sharing the work"),
    ("pag-asa", "finding a useful next step when the first plan fails"),
]

RELATIONSHIPS = [
    "two siblings who keep trying to solve the same problem in opposite ways",
    "a grandchild and grandparent who have stopped asking each other for help",
    "two neighbors who each believe the other is too busy to care",
    "a young helper and an elder who disagree about what the community needs",
    "two friends who made a promise but remember its meaning differently",
    "a parent and child preparing for a difficult change",
    "a shopkeeper and a regular customer who quietly help each other",
    "two cousins competing to be useful and overlooking the person beside them",
]

CONFLICTS = [
    "One person rushes ahead while the other is trying to warn them about a simple, visible problem.",
    "Both characters keep a small worry secret because each thinks the other has enough to handle.",
    "A helpful gesture is mistaken for rejection, and the characters avoid one another.",
    "The lead clings to an old routine while their friend needs them to adapt.",
    "The characters race to fix the visible problem and ignore its everyday cause.",
    "One character assumes a missing object proves a promise was broken.",
    "A proud character refuses a practical offer of help, making a small task harder than it needs to be.",
    "The characters disagree about who should receive credit for their shared success.",
]

def _source_root():
    if (CODE / "src" / "engine").is_dir():
        return CODE
    if (SOURCE / "code" / "src" / "engine").is_dir():
        return SOURCE / "code"
    raise FileNotFoundError(
        f"Cannot discover Pinoy assets. Expected studio source under {CODE} or {SOURCE / 'code'}"
    )


def _read(relative_path):
    root = _source_root()
    path = root / relative_path
    if not path.is_file():
        raise FileNotFoundError(f"Pinoy asset discovery source is missing: {path}")
    return path.read_text(encoding="utf-8")


def _source_label(relative_path):
    path = _source_root() / relative_path
    return path.relative_to(ROOT).as_posix()


def _union_members(source, type_name):
    match = re.search(rf"export\s+type\s+{re.escape(type_name)}\s*=\s*(.*?);", source, re.DOTALL)
    if not match:
        return []
    return list(dict.fromkeys(re.findall(r"'([^']+)'", match.group(1))))


def _record_keys(source, name):
    match = re.search(
        rf"export\s+const\s+{re.escape(name)}\b[^=]*=\s*\{{(.*?)^\}};",
        source, re.MULTILINE | re.DOTALL,
    )
    if not match:
        return []
    return re.findall(r"^\s*([A-Za-z_$][\w$]*)\s*:", match.group(1), re.MULTILINE)


def _kit_exports(kit):
    root = _source_root() / "src" / "engine" / "kits" / kit
    if not root.is_dir():
        return []
    exports = set()
    for path in root.glob("*.tsx"):
        source = path.read_text(encoding="utf-8")
        exports.update(re.findall(r"export\s+const\s+([A-Z][A-Za-z0-9_]*)\s*:\s*React\.FC", source))
        exports.update(re.findall(r"export\s+function\s+([A-Z][A-Za-z0-9_]*)\b", source))
        for match in re.finditer(r"export\s*\{([^}]+)\}", source):
            exports.update(
                name.strip().split(" as ")[-1]
                for name in match.group(1).split(",")
                if re.fullmatch(r"[A-Z][A-Za-z0-9_]*(?:\s+as\s+[A-Z][A-Za-z0-9_]*)?", name.strip())
            )
    return sorted(exports)


def _story_inventory():
    videos = _source_root() / "src" / "videos"
    stories = []
    if not videos.is_dir():
        raise FileNotFoundError(f"Pinoy stories directory is missing: {videos}")
    for folder in sorted(videos.iterdir()):
        if not folder.is_dir() or folder.name == "_template":
            continue
        set_file = folder / "set.tsx"
        stage_file = folder / "stage.ts"
        if not set_file.is_file() or not stage_file.is_file():
            continue
        set_source = set_file.read_text(encoding="utf-8")
        stage_source = stage_file.read_text(encoding="utf-8")
        imports = []
        for match in re.finditer(r"import\s*\{([^}]+)\}\s*from\s*['\"]([^'\"]+)['\"]", set_source):
            names = [
                name.strip().split(" as ")[-1]
                for name in match.group(1).split(",")
                if not name.strip().startswith("type ")
                and name.strip().split(" as ")[-1] != "useMats"
            ]
            if "/engine/kits/" in match.group(2):
                imports.extend(names)
        people = list(dict.fromkeys(re.findall(r"P\(['\"]([A-Za-z0-9_]+)['\"]", stage_source)))
        stories.append({
            "id": folder.name,
            "source": folder.relative_to(ROOT).as_posix(),
            "available": "editable source story",
            "set_components": list(dict.fromkeys(imports)),
            "cast_used": people,
        })
    return stories


def discover_assets():
    root = _source_root()
    charparts = _read("src/engine/chars/charparts.ts")
    rig = _read("src/engine/chars/rig.tsx")
    barrio = _read("src/engine/kits/barrio/barrio.tsx")
    downtown = _read("src/engine/kits/downtown/street.tsx")
    grocery = _read("src/engine/kits/grocery/store.tsx")
    looks = _record_keys(charparts, "LOOKS")
    characters = _union_members(charparts, "Who")
    expressions = _union_members(charparts, "Expr")
    actions = _union_members(rig, "ActName")
    if not characters or not looks or not expressions or not actions:
        raise ValueError("Could not read the Pinoy character, look, expression, or action inventory")

    kit_components = {
        kit: _kit_exports(kit) for kit in ("barrio", "downtown", "grocery")
    }
    if any(not components for components in kit_components.values()):
        raise ValueError("Could not discover component exports for all bundled Pinoy environment kits")
    story_assets = _story_inventory()
    public = root / "public"
    public_assets = []
    if public.is_dir():
        for path in sorted(public.rglob("*")):
            if path.is_file():
                public_assets.append({
                    "path": path.relative_to(ROOT).as_posix(),
                    "bytes": path.stat().st_size,
                })
    return {
        "pipeline": "Pinoy Animated Shorts",
        "source_of_truth": [
            _source_label("src/engine/chars/charparts.ts"),
            _source_label("src/engine/chars/rig.tsx"),
            _source_label("src/engine/kits/barrio/barrio.tsx"),
            _source_label("src/engine/kits/downtown/street.tsx"),
            _source_label("src/engine/kits/grocery/store.tsx"),
        ],
        "characters": characters,
        "character_looks": looks,
        "actions": actions,
        "expressions": expressions,
        "environment_kits": kit_components,
        "bundled_story_assets": story_assets,
        "public_media": public_assets,
        "production_limits": [
            "A character name in the shared rig is a supported template, not proof that a particular real person is depicted accurately.",
            "Only exported environment-kit components and media listed here are already available; other locations, props, and effects need custom work.",
            "The barrio kit is period-specific; the downtown and grocery kits are 1930s US-style scenes, not Filipino locations.",
            "Historical, medical, scientific, and biographical claims require independent fact-checking and credible sources before narration.",
            "The starter story timeline and captions are placeholders; the chosen script must be timed and gated before rendering.",
        ],
    }


def _fingerprint(concept):
    fields = ("world_id", "theme", "relationship", "conflict", "motif_key", "lead", "friend", "reversal")
    return hashlib.sha256("|".join(concept[field] for field in fields).encode("utf-8")).hexdigest()


def _saved_fingerprints(plans_dir):
    fingerprints = set()
    if not plans_dir.is_dir():
        return fingerprints
    for path in plans_dir.glob("*/story-brief.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError(f"Cannot verify story uniqueness; invalid saved plan: {path}") from error
        if not isinstance(data.get("fingerprint"), str):
            raise ValueError(f"Cannot verify story uniqueness; missing fingerprint in {path}")
        fingerprints.add(data["fingerprint"])
    return fingerprints


def _available_worlds(inventory):
    worlds = []
    for world in STORY_WORLDS:
        components = inventory["environment_kits"][world["kit"]]
        motifs = [item for item in world["motifs"] if item[1] in components]
        if world["story_id"] in {story["id"] for story in inventory["bundled_story_assets"]} and motifs:
            worlds.append((world, motifs))
    if not worlds:
        raise ValueError("No complete Pinoy story world and motif could be matched to discovered assets")
    return worlds


def _worlds_for_topic(worlds, topic):
    normalized = (topic or "").lower()
    if any(term in normalized for term in ("barrio", "philippines", "filipino", "pinoy", "tagalog")):
        requested = "barrio"
    elif any(term in normalized for term in ("grocery", "shop", "store")):
        requested = "grocery"
    elif any(term in normalized for term in ("downtown", "street", "city")):
        requested = "downtown"
    else:
        return worlds
    matched = [entry for entry in worlds if entry[0]["id"] == requested]
    return matched or worlds


def _concept(rng, worlds):
    world, motifs = rng.choice(worlds)
    theme, lesson = rng.choice(THEMES)
    relationship = rng.choice(RELATIONSHIPS)
    conflict = rng.choice(CONFLICTS)
    motif, motif_key, hook = rng.choice(motifs)
    cast = world["cast"]
    lead, friend = rng.sample(cast, 2)
    lead_name, friend_name = lead.replace("_", " ").title(), friend.replace("_", " ").title()
    title = f"The Mystery of {motif.title()} — {theme.title()}"
    return {
        "title": title,
        "world_id": world["id"],
        "world": world["label"],
        "location": world["location"],
        "visual_warning": world["visual_warning"],
        "theme": theme,
        "theme_lesson": lesson,
        "relationship": relationship,
        "conflict": conflict,
        "motif": motif,
        "motif_key": motif_key,
        "hook": hook,
        "lead": lead,
        "friend": friend,
        "lead_name": lead_name,
        "friend_name": friend_name,
        "reversal": f"The clue is not a test or a reward: it reveals that {friend_name} has been quietly offering practical help to {lead_name}.",
        "payoff": f"{lead_name} recognizes {friend_name}'s help, and they solve the practical problem together before offering the same kindness to someone else.",
    }


def _slug(value):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value.lower())).strip("-")


def _brief(concept, seconds, language, inventory):
    frames = seconds * FPS
    beats = [
        ("Hook", 0.00, 0.10, concept["hook"]),
        ("Setup", 0.10, 0.28, f"Introduce {concept['lead_name']} and {concept['friend_name']}, their relationship, and the immediate practical problem."),
        ("Escalation", 0.28, 0.52, f"The characters try different solutions using the {concept['motif']} and the existing {concept['world']} set."),
        ("Turn", 0.52, 0.72, concept["reversal"]),
        ("Choice", 0.72, 0.88, f"Let the lead put the lesson of {concept['theme']} into one visible action: {concept['theme_lesson']}."),
        ("Payoff", 0.88, 1.00, concept["payoff"]),
    ]
    rows = []
    for name, start, end, description in beats:
        a, b = round(frames * start), round(frames * end)
        rows.append(f"| {name} | {a}-{b - 1} | {a / FPS:.1f}-{b / FPS:.1f}s | {description} |")
    language_name = "natural spoken Tagalog" if language == "tl" else "natural spoken English"
    components = inventory["environment_kits"][concept["world_id"]]
    return f"""# {concept['title']} — Pinoy story concept and asset plan

**Target:** {seconds}s · {frames} frames · 30 fps · 9:16 · narration language: {language_name}
**World:** {concept['world']} — {concept['location']}
**Theme:** {concept['theme']} — {concept['theme_lesson']}
**Relationship:** {concept['relationship']}
**Lead / friend:** {concept['lead_name']} / {concept['friend_name']} (supported character templates: {', '.join(inventory['characters'])})

## Original concept

**Logline:** In {concept['location']}, {concept['lead_name']} and {concept['friend_name']} face this problem: {concept['conflict']} A strange clue tied to {concept['motif']} appears to offer an easy answer, but the reveal changes what the characters think they need.

- **Frame-zero hook:** {concept['hook']}
- **Conflict:** {concept['conflict']}
- **Reversal:** {concept['reversal']}
- **Emotional theme:** {concept['theme']} — {concept['theme_lesson']}
- **Payoff:** {concept['payoff']}

## Assets confirmed in the Pinoy studio

- **Environment module:** `{concept['world_id']}` — components exported: {', '.join(components)}.
- **Motif component:** `{concept['motif_key']}` — {concept['motif']}.
- **Character templates:** `{concept['lead']}`, `{concept['friend']}`; looks are configurable in `engine/chars/charparts.ts`.
- **Character actions:** {', '.join(inventory['actions'])}.
- **Expressions:** {', '.join(inventory['expressions'])}.
- **Already-authored example assets:** {', '.join(concept['world_id'] and next(s['set_components'] for s in inventory['bundled_story_assets'] if s['id'] == next(w['story_id'] for w in STORY_WORLDS if w['id'] == concept['world_id'])))}.

### Asset boundary

**World warning:** {concept['visual_warning']}

{chr(10).join(f"- {item}" for item in inventory['production_limits'])}

If the script needs an item outside the exported components/public media above, label it **CUSTOM ASSET REQUIRED** and offer a version using existing assets. Do not imply it is already modeled.

## Frame-based story beats

| Beat | Frames | Approx. time | Visual action |
|---|---:|---:|---|
{chr(10).join(rows)}

## Factuality and representation

This pitch is a fictional setup, not a historical claim. If the scriptwriter changes it to a real person's biography or historical/scientific story, ask it to provide credible source URLs and separate documented facts from dramatization. Do not invent dates, quotations, discoveries, or personal details.
"""


def _script_prompt(concept, seconds, language, inventory):
    words = round(seconds * (2.7 if language == "tl" else 3.6))
    language_name = "natural, conversational Filipino Tagalog" if language == "tl" else "natural spoken English"
    return f"""# External AI prompt — Pinoy Animated Shorts

Write a script and shot plan for this approved concept. Do not write code.

## Approved concept

- Title: {concept['title']}
- World and location: {concept['world']} — {concept['location']}
- Relationship: {concept['relationship']}
- Lead: {concept['lead_name']} (template `{concept['lead']}`)
- Friend: {concept['friend_name']} (template `{concept['friend']}`)
- Theme: {concept['theme']} — {concept['theme_lesson']}
- Conflict: {concept['conflict']}
- Frame-zero hook: {concept['hook']}
- Reversal: {concept['reversal']}
- Payoff: {concept['payoff']}
- Required environment asset: `{concept['world_id']}` kit component `{concept['motif_key']}` ({concept['motif']})
- World accuracy note: {concept['visual_warning']}

## Discovered studio asset inventory

```json
{json.dumps(inventory, ensure_ascii=False, indent=2)}
```

## Deliverables

1. Write about {words} spoken words for {seconds} seconds in {language_name}. Start with the visible hook; give the characters a specific goal and a clear obstacle; escalate through visible attempts; earn the reversal; finish with a concrete emotional payoff. Keep narration natural and easy to say aloud.
2. Provide a shot table covering frames 0-{seconds * 30 - 1} at 30 fps. For each shot include frame range, narration words, visible action, character template/action/expression, camera framing/move, lighting or time of day, and optional SFX cue. The hook must already be visible at frame 0.
3. Keep the plot original and specific to the stated relationship and world. Avoid generic moral summaries and do not recycle the bundled Fe del Mundo story.
4. If the story is historical, biographical, medical, or scientific, verify its claims against credible sources; list source URLs and identify any dramatized dialogue. If you cannot verify a claim, omit it or flag it for review.

## Asset and representation constraints

- Use only the listed character templates, actions, expressions, environment-kit components, and bundled public media.
- A character template is a visual rig, not a likeness guarantee. Do not claim a real person is depicted accurately from a generic template.
- Respect the world warning above. In particular, do not call the 1930s US downtown or grocery a Filipino location.
- Never invent a prop, location, character, or sound file as if it were already available. If essential, mark **CUSTOM ASSET REQUIRED** and offer an existing-asset alternative.
- Distinguish built-in geometry from optional public audio; do not assume voice, music, or effects are present unless listed.
- Do not write or modify `timeline.ts`; the narration must be timed with the pipeline's alignment/timeline tools after approval.

Return the narration first, then the frame-numbered shot table, then a short list of custom assets and fact-check sources (write “None” if there are none).
"""


def create_plan(topic=None, seconds=60, language="tl", seed=None):
    if not 15 <= seconds <= 180:
        raise ValueError("Planning duration must be between 15 and 180 seconds")
    if language not in {"tl", "en"}:
        raise ValueError("Language must be 'tl' (Tagalog) or 'en' (English)")
    inventory = discover_assets()
    worlds = _available_worlds(inventory)
    plans_dir = PLANNING / "plans"
    used = _saved_fingerprints(plans_dir)
    seed_value = seed if seed is not None else secrets.token_hex(16)
    for attempt in range(1000):
        rng = random.Random(f"{seed_value}:{attempt}")
        concept = _concept(rng, _worlds_for_topic(worlds, topic))
        if topic and topic.strip():
            concept["topic"] = topic.strip()
        fingerprint = _fingerprint(concept)
        if fingerprint not in used:
            break
    else:
        raise RuntimeError("Could not produce a unique plan after 1000 attempts; try another topic or seed")
    concept.update({
        "fingerprint": fingerprint,
        "seed": str(seed_value),
        "uniqueness_attempt": attempt + 1,
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "duration_seconds": seconds,
        "language": language,
        "topic": topic.strip() if topic and topic.strip() else None,
    })
    plans_dir.mkdir(parents=True, exist_ok=True)
    folder = plans_dir / f"{_slug(concept['title'])[:70]}-{secrets.token_hex(3)}"
    folder.mkdir()
    (folder / "story-brief.json").write_text(json.dumps(concept, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (folder / "asset-inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (folder / "story-brief.md").write_text(_brief(concept, seconds, language, inventory), encoding="utf-8")
    (folder / "script-generation-prompt.md").write_text(_script_prompt(concept, seconds, language, inventory), encoding="utf-8")
    return folder


def write_discovery_report():
    inventory = discover_assets()
    PLANNING.mkdir(parents=True, exist_ok=True)
    output = PLANNING / "asset-inventory.json"
    output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output
