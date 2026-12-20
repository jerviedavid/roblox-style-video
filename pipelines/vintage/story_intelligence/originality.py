"""Structured, advisory originality comparison against approved episode history."""

import re

from .embeddings import EmbeddingSimilarity


FIELD_WEIGHTS = {
    "narrative_engine_id": 0.14,
    "archetype": 0.12,
    "central_conflict": 0.11,
    "hook_category": 0.11,
    "twist": 0.10,
    "emotional_arc": 0.08,
    "ending_type": 0.07,
    "narrative_structure": 0.06,
    "narration_structure": 0.05,
    "dialogue_signature": 0.03,
    "character_motivations": 0.03,
    "important_props": 0.02,
    "environment": 0.01,
    "distinctive_visual_moments": 0.01,
    "narration_fingerprint": 0.03,
    "dialogue_fingerprint": 0.03,
}
TEXT_FIELDS = ("premise", "central_conflict", "twist", "resolution")
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "because", "by", "for", "from",
    "has", "have", "he", "her", "his", "in", "into", "is", "it", "its", "of",
    "on", "or", "that", "the", "their", "them", "they", "this", "to", "was",
    "were", "when", "where", "while", "with", "would",
}


def review_originality(candidate, history, threshold=0.62):
    """Compare story mechanics and narrative language; never make a platform verdict."""
    episodes = history.get("episodes", [])
    comparisons = []
    for previous in episodes:
        field_scores = {
            field: _field_similarity(candidate, previous, field)
            for field in FIELD_WEIGHTS
        }
        semantic_language = _language_similarity(candidate, previous)
        structured_score = sum(field_scores[key] * weight for key, weight in FIELD_WEIGHTS.items())
        score = round((0.72 * structured_score + 0.28 * semantic_language) * 100)
        exact_narration = _same_fingerprint(candidate, previous, "narration_fingerprint")
        exact_dialogue = _same_fingerprint(candidate, previous, "dialogue_fingerprint")
        if exact_narration or exact_dialogue:
            score = max(score, 75)
        reasons = [
            f"{field.replace('_', ' ')} matches ({round(value * 100)}%)"
            for field, value in field_scores.items()
            if value >= 0.75
        ]
        if semantic_language >= 0.55:
            reasons.append(f"premise/conflict/twist language overlaps ({round(semantic_language * 100)}%)")
        if exact_narration:
            reasons.append("identical narration text fingerprint")
        if exact_dialogue:
            reasons.append("identical dialogue text fingerprint")
        comparisons.append({
            "episode_id": previous.get("episode_id", "unknown"),
            "title": previous.get("title", "Untitled"),
            "similarity_score": score,
            "advisory_threshold": round(threshold * 100),
            "above_threshold": score >= round(threshold * 100),
            "field_scores": {key: round(value * 100) for key, value in field_scores.items()},
            "language_overlap": round(semantic_language * 100),
            "reasons": reasons or ["No strong overlap in the tracked narrative dimensions"],
        })
    comparisons.sort(key=lambda result: result["similarity_score"], reverse=True)
    top = comparisons[0] if comparisons else None
    return {
        "status": "review_required" if top and top["above_threshold"] else "no_high_similarity_match",
        "most_similar": top,
        "comparisons": comparisons,
        "note": "Advisory originality signal only; it is not an automatic copyright, policy, or monetization verdict.",
    }


def review_semantic_originality(candidate, history, embedding_provider=None, threshold=0.62):
    """Explainable originality report combining structure, language, and optional embeddings."""
    lexical = review_originality(candidate, history, threshold)
    embedding = EmbeddingSimilarity(embedding_provider)
    candidate_text = _candidate_text(candidate)
    detailed = []
    for comparison, previous in zip(lexical["comparisons"], history.get("episodes", [])):
        previous_text = _history_text(previous)
        vector_score = embedding.score(candidate_text, previous_text)
        hook_score = _jaccard(
            _semantic_tokens(str(candidate.get("hook_text", candidate.get("hook_category", "")))),
            _semantic_tokens(str(previous.get("hook_text", previous.get("hook_category", "")))),
        )
        structure_score = sum(comparison["field_scores"].get(field, 0)
                              for field in ("narrative_engine_id", "narrative_structure", "ending_type")) / 300
        character_setting_score = max(
            comparison["field_scores"].get("main_character", 0),
            comparison["field_scores"].get("environment", 0),
        ) / 100
        combined = round((0.45 * vector_score + 0.30 * comparison["similarity_score"] / 100
                          + 0.15 * structure_score + 0.10 * hook_score) * 100)
        reasons = list(comparison["reasons"])
        if vector_score >= 0.72:
            reasons.append(f"semantic embedding or term-vector overlap is high ({round(vector_score * 100)}%)")
        if hook_score >= 0.75:
            reasons.append("opening-hook language overlaps strongly")
        detailed.append({
            **comparison,
            "similarity_score": combined,
            "above_threshold": combined >= round(threshold * 100),
            "embedding_similarity": round(vector_score * 100),
            "plot_structure_similarity": round(structure_score * 100),
            "character_setting_similarity": round(character_setting_score * 100),
            "hook_similarity": round(hook_score * 100),
            "reasons": reasons,
        })
    detailed.sort(key=lambda item: item["similarity_score"], reverse=True)
    top = detailed[0] if detailed else None
    return {
        "status": "review_required" if top and top["above_threshold"] else "no_high_similarity_match",
        "most_similar": top,
        "comparisons": detailed,
        "method": "structural_jaccard_plus_optional_embedding_and_hook_analysis",
        "embedding_provider": embedding_provider.name if embedding_provider else "dependency-free term vector",
        "note": "Advisory originality signal only; it is not copyright, policy, or monetization clearance.",
    }


def _candidate_text(candidate):
    return " ".join(str(candidate.get(field, "")) for field in
                     ("premise", "central_conflict", "twist", "resolution",
                      "narrative_engine", "archetype", "hook_text", "hook_category"))


def _history_text(record):
    return " ".join(str(record.get(field, "")) for field in
                    ("premise", "central_conflict", "twist", "resolution",
                     "narrative_engine", "archetype", "hook_text", "hook_category"))


def normalize_episode(episode):
    """Return the history record fields without reducing story identity to its title."""
    story = episode["story"]
    assets = episode["assets"]
    hook = episode["hook"]
    ending = episode["ending"]
    narration = episode["audio"].get("narration", "")
    dialogue = episode["audio"].get("dialogue", [])
    shots = episode["shots"]
    beats = episode["beats"]
    arc = story.get("emotional_arc", [])
    return {
        "episode_id": episode["metadata"]["episode_id"],
        "title": episode["metadata"]["title"],
        "premise": story["premise"],
        "genre": story["genre"],
        "archetype": story["archetype"],
        "narrative_engine": story["narrative_engine"],
        "narrative_engine_id": story["narrative_engine_id"],
        "hook_category": hook["category"],
        "main_character": story["protagonist"],
        "character_motivations": [story["motivation"]],
        "central_conflict": story["conflict"],
        "antagonist_or_obstacle": story.get("antagonist_or_obstacle", story["obstacle"]),
        "environment": assets["environment"],
        "important_props": list(assets.get("props", [])),
        "emotional_arc": list(arc),
        "major_turning_points": list(story["turning_points"]),
        "twist": story["twist"],
        "resolution": story["resolution"],
        "ending_type": ending["type"],
        "narrative_structure": list(story["narrative_structure"]),
        "narration_structure": story.get("narration_structure", _narration_shape(narration)),
        "dialogue_signature": story.get("dialogue_signature") or _dialogue_shape(dialogue),
        "distinctive_visual_moments": list(story.get("distinctive_visual_moments", story["visual_moments"])),
        "narration_fingerprint": _text_fingerprint(narration),
        "dialogue_fingerprint": _text_fingerprint("\n".join(line.get("line", "") for line in dialogue)),
        "hook_text": hook["text"],
        "approved": True,
    }


def _field_similarity(candidate, previous, field):
    left = candidate.get(field)
    right = previous.get(field)
    if left is None or right is None:
        return 0.0
    if field.endswith("_fingerprint"):
        return 1.0 if left and left == right else 0.0
    if isinstance(left, list) and isinstance(right, list):
        if not left or not right:
            return 0.0
        return _jaccard(_semantic_tokens(" ".join(map(str, left))),
                        _semantic_tokens(" ".join(map(str, right))))
    left_text, right_text = str(left), str(right)
    left_tokens, right_tokens = _semantic_tokens(left_text), _semantic_tokens(right_text)
    if not left_tokens or not right_tokens:
        return 0.0
    token_score = _jaccard(left_tokens, right_tokens)
    bigram_score = _jaccard(_bigrams(_semantic_sequence(left_text)), _bigrams(_semantic_sequence(right_text)))
    return 0.65 * token_score + 0.35 * bigram_score


def _language_similarity(candidate, previous):
    parts = []
    for field in TEXT_FIELDS:
        left, right = candidate.get(field), previous.get(field)
        if left and right:
            parts.append(_jaccard(_semantic_tokens(str(left)), _semantic_tokens(str(right))))
    return sum(parts) / len(parts) if parts else 0.0


def _semantic_tokens(text):
    return set(_semantic_sequence(text))


def _semantic_sequence(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOP_WORDS and len(word) > 2]


def _bigrams(tokens):
    return set(zip(tokens, tokens[1:]))


def _jaccard(left, right):
    return len(left & right) / len(left | right) if left | right else 0.0


def _narration_shape(text):
    words = re.findall(r"[a-z0-9']+", text.lower())
    if not words:
        return ""
    transitions = []
    for marker, label in (
        (r"\bbut\b|\bhowever\b", "contrast"),
        (r"\bbecause\b|\bso\b", "cause_effect"),
        (r"\bthen\b|\bnext\b", "sequence"),
        (r"\bfinally\b|\bat last\b", "closing"),
    ):
        if re.search(marker, text, re.IGNORECASE):
            transitions.append(label)
    return " ".join(transitions) or f"{len(words) // 20} narration blocks"


def _dialogue_shape(lines):
    if not lines:
        return "wordless character reactions"
    return " ".join(
        "question" if "?" in line.get("line", "") else
        "exclamation" if "!" in line.get("line", "") else "statement"
        for line in lines
    )


def _same_fingerprint(left, right, field):
    value = left.get(field)
    return bool(value and value == right.get(field))


def _text_fingerprint(text):
    import hashlib

    normalized = " ".join(text.lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest() if normalized else ""
