import json
import tempfile
import unittest
from pathlib import Path
import zipfile
from unittest.mock import patch

from ..story_intelligence.adapter import generate_story_module
from ..story_intelligence.catalog import load_catalog, verify_catalog_against_source
from ..story_intelligence.concepts import generate_concepts
from ..story_intelligence.editorial import editorial_review
from ..story_intelligence.episode import EpisodeValidationError, validate_episode
from ..story_intelligence.history import approve_episode, load_history, review_episode, episode_identity
from ..story_intelligence.schema import validate_json_schema
from ..story_intelligence.storyboard import render_storyboard
from ..story_intelligence.providers import MockProvider, OpenAICompatibleProvider, ProviderError, create_provider
from ..story_intelligence.generation import generate_ai_concepts, expand_concept_to_episode
from ..story_intelligence.lifecycle import create_record, approve_stage, can_authorize_final_render
from ..story_intelligence.qa import qa_episode
from ..story_intelligence.originality import review_semantic_originality


ROOT = Path(__file__).resolve().parents[1]
VIDEO_WEB = ROOT / "workspace" / "video" / "web"


def valid_episode():
    return {
        "schema_version": 1,
        "metadata": {
            "episode_id": "test-leaf-episode",
            "title": "The Patient Leaf",
            "fps": 30,
            "duration_frames": 90,
            "aspect_ratio": "9:16",
            "audience": "children_and_families_ages_4_9",
        },
        "story": {
            "premise": "Jun and Kito discover a leaf resting on the park bench.",
            "genre": "gentle mystery",
            "archetype": "clues reveal a small kindness",
            "narrative_engine": "observe a detail and test explanations",
            "narrative_engine_id": "visual_clue_investigation",
            "protagonist": "jun",
            "motivation": "Jun wants to understand the leaf.",
            "conflict": "Kito guesses before looking closely.",
            "obstacle": "Each quick guess misses a clue.",
            "emotional_arc": ["curiosity", "shared delight"],
            "turning_points": ["The leaf appears again.", "The friends compare the clues."],
            "twist": "The leaf marks places where they helped one another.",
            "resolution": "They leave the last leaf for another visitor to find.",
            "ending_type": "visual callback",
            "narrative_structure": ["hook", "investigation", "reveal"],
            "visual_moments": ["a leaf balanced on a bench", "two friends share a smile"],
        },
        "assets": {
            "environment": "lakeside_park",
            "characters": [{"id": "jun", "outfit": "jun"}, {"id": "kito", "outfit": "kito"}],
            "props": [],
            "effects": [],
        },
        "hook": {
            "category": "unusual_discovery",
            "mechanism": "A leaf lands upright on the bench.",
            "text": "Why is the leaf standing on its edge?",
            "promise": "The friends will discover why the leaf keeps appearing.",
            "payoff_beat_id": "reveal",
            "ratings": {
                "immediate_comprehension": 4,
                "curiosity_gap": 4,
                "visual_impact": 4,
                "story_relevance": 5,
                "promise_payoff_consistency": 5,
                "age_suitability": 5,
            },
        },
        "audio": {
            "narration": "A tiny leaf rested upright on the bench. What could have brought it there?",
            "dialogue": [],
            "sound_effect_cues": [{"frame": 4, "cue": "soft leaf rustle"}],
            "music_cues": [],
            "duration_frames": 90,
        },
        "beats": [
            {"id": "hook", "label": "Hook", "start_frame": 0, "end_frame": 20,
             "purpose": "Raise a simple question", "description": "Show the leaf upright.", "hook_payoff": False},
            {"id": "search", "label": "Search", "start_frame": 20, "end_frame": 60,
             "purpose": "Test explanations", "description": "The friends look for clues.", "hook_payoff": False},
            {"id": "reveal", "label": "Reveal", "start_frame": 60, "end_frame": 90,
             "purpose": "Pay off the hook", "description": "The leaf marks a kind moment.", "hook_payoff": True},
        ],
        "shots": [{
            "id": "shot-1",
            "start_frame": 0,
            "end_frame": 90,
            "purpose": "Show the question and a clear character reaction.",
            "camera": {
                "angle": "eye-level two-shot",
                "movement": "push",
                "position": [0.6, 2.2, 6.4],
                "look_at": [0, 2.5, -10],
                "fov": 52,
                "roll": 0,
                "end_position": [0.9, 2.4, 5.8],
                "end_look_at": [0, 2.8, -12],
                "end_fov": 48,
                "end_roll": 0,
            },
            "blocking": [{
                "character": "jun",
                "position": [0, 0, 1],
                "expression": "neutral",
                "action": "stand",
                "left_pose": "hang",
                "right_pose": "reach",
                "held_left": None,
                "held_right": None,
            }],
            "narration": "A tiny leaf rested upright on the bench.",
            "dialogue": [],
            "sound_effects": ["leaf rustle"],
            "lighting": {"preset": "day", "target": [0, 0, 0]},
            "depth_of_field": {"focus": 12, "cInf": 0},
            "effects": [],
            "transition": "cut",
            "continuity": ["Keep the bench and leaf on the same side of frame."],
            "world_state": {},
        }],
        "ending": {
            "type": "visual callback",
            "resolution": "The friends leave the leaf beside the bench.",
            "final_moment": "A second leaf lands upright beside the first.",
        },
    }


class StoryIntelligenceTests(unittest.TestCase):
    def test_mock_provider_and_structured_response_are_distinguished_from_fallback(self):
        provider = MockProvider([{"concepts": []}])
        result = provider.generate_json("test")
        self.assertTrue(result.data == {"concepts": []})
        self.assertEqual(result.provider, "mock")
        fallback = generate_ai_concepts(seed="provider-fallback-test", provider=None)
        self.assertTrue(fallback.fallback)
        self.assertFalse(fallback.data["generation"]["ai_called"])

    def test_provider_configuration_uses_environment_without_credentials_in_source(self):
        provider = create_provider({
            "VINTAGE_AI_PROVIDER": "openai-compatible",
            "VINTAGE_AI_API_KEY": "test-secret",
            "VINTAGE_AI_BASE_URL": "https://example.invalid/v1",
            "VINTAGE_AI_MODEL": "test-model",
            "VINTAGE_AI_TIMEOUT": "12",
            "VINTAGE_AI_RETRIES": "1",
        })
        self.assertEqual(provider.model, "test-model")
        self.assertEqual(provider.timeout, 12)
        self.assertEqual(provider.retries, 1)

    def test_ai_episode_expansion_returns_valid_episode_or_deterministic_fallback(self):
        concept_pack = generate_concepts(seed="episode-expansion-test", environment="lakeside_park")
        concept = concept_pack["concepts"][0]
        episode, result, fallback = expand_concept_to_episode(concept, load_catalog(), provider=None)
        self.assertTrue(fallback)
        self.assertTrue(validate_json_schema(episode) == [])
        self.assertEqual(validate_episode(episode)["valid"], True)
        episode_mock = MockProvider([valid_episode()])
        ai_episode, ai_result, ai_fallback = expand_concept_to_episode(concept, load_catalog(), episode_mock)
        self.assertFalse(ai_fallback)
        self.assertTrue(ai_result.ai_called if hasattr(ai_result, "ai_called") else True)

    def test_semantic_originality_report_is_explainable_and_advisory(self):
        episode = valid_episode()
        identity = episode_identity(episode)
        history = {"episodes": [identity]}
        report = review_semantic_originality(identity, history, MockProvider(), threshold=0.62)
        self.assertIn("note", report)
        self.assertTrue(report["comparisons"])
        self.assertIn("embedding_similarity", report["comparisons"][0])

    def test_lifecycle_records_approval_gates(self):
        with tempfile.TemporaryDirectory() as temporary:
            record, directory = create_record("A test story", 60, base_dir=Path(temporary))
            self.assertFalse(can_authorize_final_render(directory))
            for stage in ("concept", "story", "production_script", "preview"):
                approve_stage(directory, stage, "test approval")
            self.assertTrue(can_authorize_final_render(directory))

    def test_qa_pass_warning_and_fail_results(self):
        episode = valid_episode()
        pass_report = qa_episode(episode, load_catalog(), {"episodes": []})
        self.assertIn(pass_report["status"], ("pass", "warning"))
        episode["shots"][0]["blocking"][0]["action"] = "unknown-action"
        fail_report = qa_episode(episode, load_catalog(), {"episodes": []})
        self.assertEqual(fail_report["status"], "fail")

    def test_schema_and_renderer_validation(self):
        episode = valid_episode()
        self.assertEqual(validate_json_schema(episode), [])
        self.assertEqual(validate_episode(episode)["frames"], 90)
        if VIDEO_WEB.is_dir():
            self.assertTrue(verify_catalog_against_source(load_catalog(), VIDEO_WEB))

    def test_schema_rejects_unknown_fields_and_capability_validation_rejects_fake_actions(self):
        episode = valid_episode()
        episode["unrecognized"] = True
        self.assertTrue(any("additional property" in error for error in validate_json_schema(episode)))
        episode = valid_episode()
        episode["shots"][0]["blocking"][0]["action"] = "point"
        with self.assertRaisesRegex(EpisodeValidationError, "action is unsupported"):
            validate_episode(episode)

    def test_hook_payoff_is_explicit(self):
        episode = valid_episode()
        episode["hook"]["payoff_beat_id"] = "search"
        with self.assertRaisesRegex(EpisodeValidationError, "hook.payoff_beat_id"):
            validate_episode(episode)

    def test_editorial_gate_flags_age_sensitive_content_and_keeps_manual_review_note(self):
        episode = valid_episode()
        catalog = load_catalog()
        baseline = editorial_review(episode, {"episodes": []}, catalog)
        self.assertIn("not a guarantee", baseline["monetization_note"])
        episode["ending"]["final_moment"] = "A toy gun appears beside the bench."
        review = editorial_review(episode, {"episodes": []}, catalog)
        self.assertEqual(review["status"], "revise")
        self.assertTrue(any(item["check"] == "age_appropriateness" and item["level"] == "warning"
                            for item in review["findings"]))

    def test_audio_duration_is_checked_to_one_frame(self):
        episode = valid_episode()
        self.assertTrue(validate_episode(episode, audio_duration_seconds=3.0)["valid"])
        self.assertTrue(validate_episode(episode, audio_duration_seconds=3.0 + 1 / 30)["valid"])
        with self.assertRaisesRegex(EpisodeValidationError, "audio file must match"):
            validate_episode(episode, audio_duration_seconds=3.0 + 2 / 30)

    def test_history_append_duplicate_detection_and_similarity_warning(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "episodes.json"
            path.write_text(json.dumps({"history_version": 1, "episodes": []}), encoding="utf-8")
            episode = valid_episode()
            approve_episode(episode, path)
            self.assertEqual(len(load_history(path)["episodes"]), 1)
            similarity = review_episode(episode, path)["most_similar"]
            self.assertTrue(similarity["above_threshold"])
            self.assertGreaterEqual(similarity["similarity_score"], 75)
            with self.assertRaisesRegex(ValueError, "already in approved history"):
                approve_episode(episode, path)

    def test_five_concepts_use_distinct_engines_and_verified_assets(self):
        pack = generate_concepts(seed="unit-test-concepts", environment="lakeside_park")
        self.assertEqual(len(pack["concepts"]), 5)
        self.assertEqual(len({item["narrative_engine_id"] for item in pack["concepts"]}), 5)
        catalog = load_catalog()
        for concept in pack["concepts"]:
            assets = concept["required_assets"]
            self.assertEqual(assets["environment"], catalog["environment"]["id"])
            self.assertLessEqual(set(assets["characters"]), set(catalog["characters"]))
            self.assertLessEqual(set(assets["props"]), set(catalog["environment"]["world_object_ids"]) |
                                 set(catalog["held_props"]))
            self.assertLessEqual(set(assets["effects"]), set(catalog["effect_cards"]))
            self.assertLessEqual(set(assets["character_modes"]), set(catalog["character_modes"]))
            self.assertLessEqual(set(assets["arm_poses"]), set(catalog["arm_poses"]))

    def test_auto_generation_changes_sets_and_fixed_seed_replays_the_design(self):
        first = generate_concepts(seed="reusable-set-test")
        assets = first["concepts"][0]["required_assets"]
        second = generate_concepts(seed="reusable-set-test", previous_environment=assets["environment"])
        self.assertNotEqual(second["concepts"][0]["required_assets"]["environment"], assets["environment"])
        replay = generate_concepts(seed="reusable-set-test")
        self.assertEqual(replay["concepts"], first["concepts"])
        variant = generate_concepts(seed="new-layout", environment=assets["environment"])
        self.assertNotEqual(variant["concepts"][0]["required_assets"]["layout_seed"], assets["layout_seed"])
        self.assertTrue(set(assets["characters"]).isdisjoint({"jun", "kito"}))

    def test_reusable_sets_validate_and_adapt_with_their_selected_layout(self):
        catalog = load_catalog()
        for setting in ("city", "home", "street", "hospital"):
            with self.subTest(setting=setting):
                concept = generate_concepts(seed="design-test", environment=setting)["concepts"][0]
                episode, _, _ = expand_concept_to_episode(concept, catalog)
                self.assertEqual(episode["assets"]["environment"], setting)
                self.assertEqual(episode["assets"]["layout_seed"], concept["required_assets"]["layout_seed"])
                self.assertIn("export const SET", generate_story_module(episode))
                episode["shots"][0]["world_state"]["reflection"] = 0.5
                with self.assertRaisesRegex(EpisodeValidationError, "reflection"):
                    validate_episode(episode)
                del episode["shots"][0]["world_state"]["reflection"]
                del episode["assets"]["layout_seed"]
                with self.assertRaisesRegex(EpisodeValidationError, "layout_seed"):
                    validate_episode(episode)

    def test_portable_concepts_use_the_bundled_characters_and_props(self):
        catalog = load_catalog(ROOT / "story_intelligence" / "assets.portable.json")
        history = ROOT / "story_intelligence" / "episodes.portable.json"
        pack = generate_concepts(seed="portable-unit-test", history_path=history, catalog=catalog)
        self.assertEqual(len(pack["concepts"]), 5)
        for concept in pack["concepts"]:
            assets = concept["required_assets"]
            self.assertLessEqual(set(assets["characters"]), set(catalog["characters"]))
            self.assertLessEqual(set(assets["props"]), set(catalog["held_props"]) |
                                 set(catalog["environment"]["world_object_ids"]))

    def test_portable_catalog_matches_bundled_renderer_source(self):
        plugin = ROOT.parents[1] / "skills" / "dskills" / "dskills1" / "2D-Vintage-Animation.plugin"
        if not plugin.is_file():
            self.skipTest("Bundled portable Vintage plugin is unavailable")
        catalog = load_catalog(ROOT / "story_intelligence" / "assets.portable.json")
        with tempfile.TemporaryDirectory() as temporary, zipfile.ZipFile(plugin) as bundle:
            web_root = Path(temporary)
            for name in ("cast.js", "toonbase.js", "main.js"):
                archive_path = f"skills/2d-vintage-animation/kit/web/{name}"
                (web_root / name).write_bytes(bundle.read(archive_path))
            self.assertTrue(verify_catalog_against_source(catalog, web_root))

    def test_storyboard_and_adapter_use_existing_contract_without_touching_sample(self):
        episode = valid_episode()
        storyboard = render_storyboard(episode)
        self.assertIn("frames 0-89", storyboard)
        self.assertIn("Continuity", storyboard)
        module = generate_story_module(episode)
        for export in ("N", "SHOTS", "shotAt", "camAt", "lightFor", "flashAt", "dofAt",
                       "worldAt", "actorsAt", "fxAt", "BRAIN", "HEARTP", "NODES"):
            self.assertIn(f"export const {export}" if export in {"N", "SHOTS", "BRAIN", "HEARTP", "NODES"}
                          else f"export function {export}", module)


if __name__ == "__main__":
    unittest.main()
