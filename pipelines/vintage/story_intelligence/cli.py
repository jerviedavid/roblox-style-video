"""Command-line entry points for the Vintage story intelligence system."""

import argparse
import json
import os
import subprocess
from pathlib import Path

from .adapter import write_adapter
from .catalog import CATALOG_PATH, discover_catalog, load_catalog, verify_catalog_against_source
from .concepts import PACKS_DIR, generate_concepts, write_concept_pack
from .editorial import editorial_review
from .episode import load_episode, validate_episode
from .history import HISTORY_PATH, approve_episode, load_history, review_episode, episode_identity
from .hooks import HOOK_LIBRARY
from .storyboard import write_storyboard
from .providers import create_provider, ProviderError
from .generation import generate_ai_concepts, expand_concept_to_episode
from .lifecycle import create_record, save_record, update_record, approve_stage, reject_stage, can_authorize_final_render, LIFECYCLE_DIR
from .qa import qa_episode
from .rendering import render_preview, encode_preview_mp4
from .originality import review_semantic_originality


PACKAGE_DIR = Path(__file__).resolve().parent
WORKSPACE = PACKAGE_DIR.parent / "workspace"
DEFAULT_CATALOG_REPORT = WORKSPACE / "planning" / "story-intelligence" / "capability-catalog.json"


def _last_generated_environment(root):
    latest = max(root.glob("*/episode.json"), key=lambda path: path.stat().st_mtime_ns, default=None)
    return load_episode(latest)["assets"]["environment"] if latest else None


def main(argv=None, renderer_root=None, history_path=HISTORY_PATH, catalog_path=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    concepts = commands.add_parser("concepts", help="Generate five distinct, asset-aware concepts and scriptwriter prompts")
    concepts.add_argument("--topic", help="Optional topic lens; unsupported assets are never assumed")
    concepts.add_argument("--seconds", type=int, default=60)
    concepts.add_argument("--seed", help="Repeatable concept selection seed")
    concepts.add_argument("--environment", help="Choose a built-in set instead of selecting automatically")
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

    semantic = commands.add_parser("semantic-review", help="Run embedding or dependency-free semantic originality review")
    semantic.add_argument("episode", type=Path)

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

    generate = commands.add_parser("generate", help="AI-generate concepts and create a deterministic or AI complete episode")
    generate.add_argument("--topic", help="Creative brief or story topic")
    generate.add_argument("--seconds", type=int, default=60)
    generate.add_argument("--seed")
    generate.add_argument("--environment", help="Choose a built-in set instead of varying it automatically")
    generate.add_argument("--provider", choices=["openai-compatible", "none"], default=None)
    generate.add_argument("--concept-index", type=int, default=0)
    generate.add_argument("--output-root", type=Path)

    qa = commands.add_parser("qa", help="Run structured automated quality assurance")
    qa.add_argument("episode", type=Path)
    qa.add_argument("--preview", type=Path)

    preview = commands.add_parser("preview", help="Generate and render an isolated preview without overwriting the sample")
    preview.add_argument("episode", type=Path)
    preview.add_argument("--frames", type=int, default=12)
    preview.add_argument("--project-root", type=Path)
    preview.add_argument("--encode", action="store_true")

    stage = commands.add_parser("approve-stage", help="Explicitly approve or reject a lifecycle stage")
    stage.add_argument("directory", type=Path)
    stage.add_argument("stage", choices=["concept", "story", "production_script", "preview", "final_render_authorization"])
    stage.add_argument("--reject", action="store_true")
    stage.add_argument("--note", default="")
    args = parser.parse_args(argv)

    if args.command == "hooks":
        print(json.dumps({"hooks": HOOK_LIBRARY}, ensure_ascii=False, indent=2))
        return 0
    if args.command == "generate":
        catalog = load_catalog(catalog_path) if catalog_path else load_catalog()
        _verify_if_available(catalog, renderer_root)
        provider = None
        if args.provider != "none":
            try:
                provider = create_provider()
            except ProviderError as error:
                provider = None
                provider_error = str(error)
        else:
            provider_error = "AI provider disabled with --provider none"
        previous = None
        if catalog.get("sets") and args.environment is None:
            previous = _last_generated_environment(args.output_root or LIFECYCLE_DIR)
        pack_result = generate_ai_concepts(args.topic, args.seconds, args.seed, history_path, catalog,
                                           provider, environment=args.environment, previous_environment=previous)
        pack = pack_result.data
        if args.output_root:
            destination = write_concept_pack(pack, args.output_root)
        else:
            record, directory = create_record(args.topic, args.seconds, args.seed,
                                              LIFECYCLE_DIR)
            record["concepts"] = pack["concepts"]
            record["ai"] = pack["generation"]
            save_record(record, directory)
            destination = directory

        index = max(0, min(args.concept_index, len(pack["concepts"])-1))
        selected = pack["concepts"][index]
        episode, ai_result, fallback = expand_concept_to_episode(selected, catalog, provider)
        if isinstance(destination, Path) and destination.is_dir():
            episode_path = destination / "episode.json"
        else:
            episode_path = destination / "episode.json"
        episode_path.parent.mkdir(parents=True, exist_ok=True)
        episode_path.write_text(json.dumps(episode, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if isinstance(destination, Path) and (destination / "lifecycle.json").is_file():
            record = update_record(destination, {
                "selected_concept": selected,
                "story_versions": [{"version": 1, "episode_id": episode["metadata"]["episode_id"], "path": str(episode_path)}],
                "script_versions": [{"version": 1, "episode_id": episode["metadata"]["episode_id"], "path": str(episode_path)}],
                "ai": pack["generation"],
                "lifecycle": "story_and_script_generated",
                "status": "generated",
            })
        print(json.dumps({
            "generated": True,
            "ai_called": bool(provider is not None and not fallback),
            "used_fallback": fallback,
            "episode_id": episode["metadata"]["episode_id"],
            "episode": str(episode_path),
            "concept_index": index,
            "selected_title": selected["title"],
            "environment": episode["assets"]["environment"],
            "layout_seed": episode["assets"].get("layout_seed"),
            "generation": pack["generation"],
        }, ensure_ascii=False, indent=2))
        return 0
    if args.command == "concepts":
        catalog = load_catalog(catalog_path) if catalog_path else load_catalog()
        _verify_if_available(catalog, renderer_root)
        pack = generate_concepts(args.topic, args.seconds, args.seed, history_path, catalog,
                                 environment=args.environment)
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
    elif args.command == "semantic-review":
        episode = load_episode(args.episode)
        validate_episode(episode, catalog)
        provider = None
        if os.getenv("VINTAGE_EMBEDDING_PROVIDER") not in (None, "none", "off"):
            try:
                provider = create_provider()
            except ProviderError:
                provider = None
        report = review_semantic_originality(episode_identity(episode), load_history(history_path), provider)
        print(json.dumps(report, ensure_ascii=False, indent=2))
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
    elif args.command == "qa":
        episode = load_episode(args.episode)
        _verify_if_available(catalog, renderer_root)
        preview = args.preview
        report = qa_episode(episode, catalog, load_history(history_path), preview_output=preview)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.command == "preview":
        episode = load_episode(args.episode)
        _verify_if_available(catalog, renderer_root)
        validate_episode(episode, catalog)
        project_root = args.project_root
        if project_root is None:
            project_root = renderer_root.parent if renderer_root and Path(renderer_root).name == "web" else (WORKSPACE / "video")
        work_dir, frames, error = render_preview(episode, project_root, count=args.frames, catalog=catalog)
        output = None
        if not error and args.encode:
            output = encode_preview_mp4(work_dir, args.frames)
        report = qa_episode(episode, catalog, load_history(history_path), preview_output=output,
                            render_error=error)
        lifecycle_dir = args.episode.parent
        if (lifecycle_dir / "lifecycle.json").is_file():
            update_record(lifecycle_dir, {
                "preview": {"status": "rendered" if not error else "failed",
                            "location": str(output if output else work_dir), "qa": report},
                "qa_results": [{"stage": "preview", "report": report}],
                "lifecycle": "preview_complete",
            })
        print(json.dumps({"work_dir": str(work_dir), "frames": [str(item) for item in frames] if frames else [],
                          "mp4": str(output) if output else None, "qa": report}, ensure_ascii=False, indent=2))
    elif args.command == "approve-stage":
        record = reject_stage(args.directory, args.stage, args.note) if args.reject else approve_stage(args.directory, args.stage, args.note)
        print(json.dumps({"episode_id": record["episode_id"], "stage": args.stage,
                          "status": record["approvals"][args.stage]["status"],
                          "final_render_authorized": can_authorize_final_render(args.directory)},
                         ensure_ascii=False, indent=2))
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
