"""Command-line entry points for the Vintage story intelligence system."""

import argparse
import json
import subprocess
from pathlib import Path

from .adapter import write_adapter
from .catalog import CATALOG_PATH, discover_catalog, load_catalog, verify_catalog_against_source
from .concepts import PACKS_DIR, generate_concepts, write_concept_pack
from .editorial import editorial_review
from .episode import load_episode, validate_episode
from .history import HISTORY_PATH, approve_episode, load_history, review_episode
from .hooks import HOOK_LIBRARY
from .storyboard import write_storyboard


PACKAGE_DIR = Path(__file__).resolve().parent
WORKSPACE = PACKAGE_DIR.parent / "workspace"
DEFAULT_CATALOG_REPORT = WORKSPACE / "planning" / "story-intelligence" / "capability-catalog.json"


def main(argv=None, renderer_root=None, history_path=HISTORY_PATH, catalog_path=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    concepts = commands.add_parser("concepts", help="Generate five distinct, asset-aware concepts and scriptwriter prompts")
    concepts.add_argument("--topic", help="Optional topic lens; unsupported assets are never assumed")
    concepts.add_argument("--seconds", type=int, default=60)
    concepts.add_argument("--seed", help="Repeatable concept selection seed")
    concepts.add_argument("--output-root", type=Path, default=PACKS_DIR)

    discover = commands.add_parser("discover", help="Refresh a machine-readable catalog from renderer source")
    discover.add_argument("--output", type=Path, default=DEFAULT_CATALOG_REPORT)
    discover.add_argument("--update-catalog", action="store_true",
                          help="Replace the tracked catalog after inspecting the discovered capabilities")

    validate = commands.add_parser("validate", help="Validate an episode specification and asset compatibility")
    validate.add_argument("episode", type=Path)
    validate.add_argument("--audio", type=Path, help="Optional final audio mix; duration is checked with ffprobe")
    validate.add_argument("--skip-source-check", action="store_true",
                          help="Use the packaged catalog without checking live renderer source")

    review = commands.add_parser("review", help="Run originality and editorial quality reviews")
    review.add_argument("episode", type=Path)

    approve = commands.add_parser("approve", help="Append an explicitly approved episode to history")
    approve.add_argument("episode", type=Path)
    approve.add_argument("--confirm", action="store_true", help="Confirm human editorial review before recording history")
    approve.add_argument("--accept-similarity", action="store_true",
                         help="Explicitly accept a high advisory similarity score")

    storyboard = commands.add_parser("storyboard", help="Export a director's storyboard from an episode spec")
    storyboard.add_argument("episode", type=Path)
    storyboard.add_argument("--output", type=Path)

    adapt = commands.add_parser("adapt", help="Generate an isolated renderer-compatible story.js module")
    adapt.add_argument("episode", type=Path)
    adapt.add_argument("--output", type=Path, help="New empty output directory; never overwrites the live sample")

    history = commands.add_parser("history", help="List approved episode history")
    commands.add_parser("hooks", help="List hook mechanisms and the evaluation rubric")
    args = parser.parse_args(argv)

    if args.command == "hooks":
        print(json.dumps({"hooks": HOOK_LIBRARY}, ensure_ascii=False, indent=2))
        return 0
    if args.command == "concepts":
        catalog = load_catalog(catalog_path) if catalog_path else load_catalog()
        _verify_if_available(catalog, renderer_root)
        pack = generate_concepts(args.topic, args.seconds, args.seed, history_path, catalog)
        destination = write_concept_pack(pack, args.output_root)
        print(f"Generated five concepts: {destination / 'concept-pack.md'}")
        print(f"Structured concept pack: {destination / 'concept-pack.json'}")
        return 0
    elif args.command == "discover":
        live = discover_catalog(_renderer_web_root(renderer_root))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(live, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.update_catalog:
            destination = Path(catalog_path) if catalog_path else CATALOG_PATH
            destination.write_text(json.dumps(live, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Updated capability catalog: {destination}")
        print(f"Discovered renderer capabilities: {args.output}")
        return 0

    catalog = load_catalog(catalog_path) if catalog_path else load_catalog()
    if args.command == "validate":
        episode = load_episode(args.episode)
        if not args.skip_source_check:
            _verify_if_available(catalog, renderer_root)
        audio_seconds = _probe_audio(args.audio) if args.audio else None
        result = validate_episode(episode, catalog, audio_seconds)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "review":
        episode = load_episode(args.episode)
        _verify_if_available(catalog, renderer_root)
        validate_episode(episode, catalog)
        result = editorial_review(episode, load_history(history_path), catalog)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "approve":
        if not args.confirm:
            raise ValueError("Approval writes the tracked episode history; review first and pass --confirm")
        episode = load_episode(args.episode)
        _verify_if_available(catalog, renderer_root)
        validate_episode(episode, catalog)
        originality = review_episode(episode, history_path)
        top = originality["most_similar"]
        if top and top["above_threshold"] and not args.accept_similarity:
            raise ValueError(
                f"Similarity review is {top['similarity_score']}% vs. {top['title']}; "
                "revise or explicitly pass --accept-similarity after human review"
            )
        quality = editorial_review(episode, load_history(history_path), catalog)
        if quality["status"] == "revise":
            blockers = [item for item in quality["findings"] if item["level"] == "blocker"]
            warnings = [item for item in quality["findings"] if item["level"] == "warning"]
            if blockers or any(item["check"] != "originality" for item in warnings) or not args.accept_similarity:
                raise ValueError("Editorial gate requests revision; only a reviewed similarity warning may be explicitly accepted")
        record = approve_episode(episode, history_path, catalog)
        print(f"Approved episode recorded: {record['episode_id']}")
    elif args.command == "storyboard":
        episode = load_episode(args.episode)
        validate_episode(episode, catalog)
        output = args.output or WORKSPACE / "planning" / "story-intelligence" / "storyboards" / (
            f"{episode['metadata']['episode_id']}.md"
        )
        print(f"Storyboard: {write_storyboard(episode, output, catalog)}")
    elif args.command == "adapt":
        episode = load_episode(args.episode)
        _verify_if_available(catalog, renderer_root)
        validate_episode(episode, catalog)
        output = args.output or WORKSPACE / "planning" / "story-intelligence" / "adapted" / episode["metadata"]["episode_id"]
        print(f"Isolated renderer adapter: {write_adapter(episode, output, catalog)}")
    else:
        print(json.dumps(load_history(history_path), ensure_ascii=False, indent=2))
    return 0


def _renderer_web_root(renderer_root):
    if renderer_root is None:
        return None
    root = Path(renderer_root)
    return root / "web" if (root / "web").is_dir() else root


def _verify_if_available(catalog, renderer_root):
    web_root = _renderer_web_root(renderer_root)
    if web_root and (web_root / "cast.js").is_file():
        verify_catalog_against_source(catalog, web_root)


def _probe_audio(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path.resolve())],
        check=True, capture_output=True, text=True,
    )
    try:
        duration = float(result.stdout.strip())
    except ValueError as error:
        raise ValueError(f"ffprobe returned an invalid duration for {path}") from error
    return duration
