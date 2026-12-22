"""Verified capability catalog for the existing Vintage renderer."""

import json
import re
from pathlib import Path


PACKAGE_DIR = Path(__file__).resolve().parent
CATALOG_PATH = PACKAGE_DIR / "assets.json"


def environments(catalog):
    lake = catalog["environment"]
    return {lake["id"]: lake, **catalog.get("sets", {})}


def load_catalog(path=CATALOG_PATH):
    with Path(path).open(encoding="utf-8") as source:
        catalog = json.load(source)
    if catalog.get("catalog_version") != 1:
        raise ValueError(f"Unsupported Vintage capability catalog: {path}")
    return catalog


def discover_catalog(web_root):
    """Rebuild the machine-readable catalog from actual renderer source files."""
    web_root = Path(web_root)
    files = {name: web_root / name for name in ("cast.js", "toonbase.js", "main.js")}
    if (web_root / "sets.js").is_file():
        files["sets.js"] = web_root / "sets.js"
    missing = [path for path in files.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing Vintage renderer source: " + ", ".join(map(str, missing)))
    source = {name: path.read_text(encoding="utf-8") for name, path in files.items()}

    cast, base, main = source["cast.js"], source["toonbase.js"], source["main.js"]
    outfit_block = _object_body(cast, "OUT")
    face_block = _object_body(base, "FACE")
    lights_block = _object_body(main, "LIGHTS")
    modes = sorted(set(re.findall(r'\bmode\s*===?\s*["\']([A-Za-z][A-Za-z0-9_]*)["\']', base)))
    world_state_fields = sorted({
        field for field in ("balloon", "photos", "thread", "mind", "covered", "reflection")
        if re.search(rf"\bw\.{field}\b", main)
    })
    world_prop_names = {
        "balloon": ("balloon", "balloon"),
        "photos": (
            "photo_cards" if "PT.photo" in main else "paper_boats",
            "photo cards" if "PT.photo" in main else "paper boats",
        ),
        "thread": ("connection_thread", "connection thread"),
        "mind": (
            "moon" if re.search(r"\bconst\s+moon\s*=", main) else "brain",
            "moon" if re.search(r"\bconst\s+moon\s*=", main) else "brain",
        ),
        "covered": ("moon_cloud" if re.search(r"\bmoonCloud\b", main) else "cloud_cover", "cloud cover"),
        "reflection": ("moon_reflection" if re.search(r"\bmoonPath\b", main) else "water_reflection", "water reflection"),
    }
    active_world_props = {
        field: world_prop_names[field][0] for field in world_state_fields
        if field in world_prop_names
    }
    environment_objects = [
        ("T\\.grass", "painted grass ground"),
        ("lake", "open lake and water"),
        ("bench", "wooden lakeside bench"),
        ("lampPost", "lampposts and glass lamps"),
        ("bushM", "bushes and flower beds"),
        ("treeM", "trees and distant park foliage"),
        ("pierM", "wooden pier"),
        ("balloon", "heart-shaped balloon"),
        ("photos", "floating photo cards"),
        ("threadM", "glowing connection thread"),
        ("moon", "moon"),
        ("brain", "floating brain"),
        ("moonCloud", "passing moon cloud"),
        ("moonPath", "moon reflection path"),
        ("clouds", "sky clouds"),
        ("sunDisc", "sun disc and halo"),
        ("stars", "night sky stars"),
    ]
    missing_markers = [
        label for name, label in environment_objects[:7]
        if not re.search(rf"\b{name}\b", main)
    ]
    if missing_markers:
        raise ValueError("Renderer environment catalog is stale; missing: " + ", ".join(missing_markers))
    if not outfit_block or not face_block or not lights_block:
        raise ValueError("Could not parse Vintage outfits, expressions, or lighting presets")

    catalog = {
        "catalog_version": 1,
        "pipeline": "Vintage 2D Animation",
        "source_of_truth": ["web/cast.js", "web/toonbase.js", "web/paint.js", "web/main.js"],
        "characters": _keys(outfit_block),
        "outfits": _keys(outfit_block),
        "expressions": _keys(face_block),
        "character_modes": modes,
        "arm_poses": sorted(set(re.findall(r"case\s+['\"]([^'\"]+)['\"]", cast.split("// ---------- held props", 1)[0]))),
        "held_props": sorted(set(re.findall(r"kind\s*===\s*['\"]([^'\"]+)['\"]", cast.split("// ---------- small shared shapes", 1)[0]))),
        "effect_cards": sorted(set(re.findall(r"case\s+['\"]([^'\"]+)['\"]", cast.split("export function drawFx", 1)[1]))),
        "environment": {
            "id": "lakeside_park",
            "label": "Existing lakeside park",
            "components": [
                label for name, label in environment_objects if re.search(rf"\b{name}\b", main)
            ],
            "world_state_fields": world_state_fields,
            "world_state_controlled_objects": [world_prop_names[field][1] for field in world_state_fields],
            "world_state_prop_requirements": active_world_props,
            "world_object_ids": sorted(set(active_world_props.values())),
        },
        "lighting_presets": _keys(lights_block),
        "camera": {
            "fields": ["pos", "look", "fov", "roll"],
            "projection": "perspective",
            "movement": ["hold", "push", "pull", "pan", "tilt", "dolly", "orbit", "crane", "tracking"],
            "note": "The adapter interpolates position, look target, field of view, and roll between shot keys.",
        },
        "audio": {
            "playback": False,
            "note": "Narration, dialogue, music, and sound effects are documented as mix cues; audio is mixed externally.",
        },
        "source_hashes": {name: _sha256(path.read_bytes()) for name, path in files.items()},
        "production_limits": [
            f"Only {', '.join(_keys(outfit_block))} character cards are included; new cast designs require renderer work.",
            "Only the lakeside park environment is built in; other locations require custom environment work.",
            "Audio cues are planning data only; the renderer does not play narration, dialogue, music, or sound effects.",
            "An asset listed in this catalog is a renderer capability, not a separate licensed media file.",
        ],
    }
    if "sets.js" in source:
        match = re.search(r"^export const SETS = (\{[^}]+\});", source["sets.js"], re.MULTILINE)
        if not match:
            raise ValueError("Could not read the Vintage set registry")
        catalog["source_of_truth"].append("web/sets.js")
        catalog["sets"] = {
            ident: {"id": ident, "label": label, "world_state_fields": [],
                    "world_state_prop_requirements": {}, "world_object_ids": []}
            for ident, label in json.loads(match[1]).items()
        }
        catalog["production_limits"][1] = "New sets are built from the reusable Vintage set library."
    return catalog


def verify_catalog_against_source(catalog, web_root):
    live = discover_catalog(web_root)
    errors = []
    for key in ("characters", "outfits", "expressions", "character_modes", "arm_poses",
                "held_props", "effect_cards", "lighting_presets"):
        expected = set(catalog.get(key, []))
        actual = set(live.get(key, []))
        if expected != actual:
            errors.append(f"{key}: catalog={sorted(expected)} renderer={sorted(actual)}")
    if catalog.get("source_hashes") != live.get("source_hashes"):
        errors.append("renderer source hashes differ; run the catalog refresh command and review changes")
    if catalog.get("sets") != live.get("sets"):
        errors.append("set registry differs from the renderer")
    if errors:
        raise ValueError("Vintage capability catalog does not match the renderer:\n- " + "\n- ".join(errors))
    return True


def _object_body(source, name):
    match = re.search(rf"\b{name}\s*=\s*\{{(.*?)^\s*\}};", source, re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def _keys(block):
    return list(dict.fromkeys(re.findall(r"^\s*([A-Za-z_$][\w$]*)\s*:", block, re.MULTILINE)))


def _sha256(data):
    import hashlib

    return hashlib.sha256(data).hexdigest()
