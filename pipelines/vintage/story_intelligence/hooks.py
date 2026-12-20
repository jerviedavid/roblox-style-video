"""Hook mechanisms and an explicit, age-aware hook scoring rubric."""


HOOK_LIBRARY = [
    {"category": "mystery", "mechanism": "A clue appears where it should not",
     "guidance": "Show the clue immediately and make its later explanation part of the plot."},
    {"category": "visual_anomaly", "mechanism": "A familiar object behaves in an unexpected way",
     "guidance": "Use a renderer-supported object and pay off its unusual behavior."},
    {"category": "unexpected_event", "mechanism": "A quiet scene is interrupted by a small, meaningful event",
     "guidance": "Keep the event safe, comprehensible, and causally connected to the resolution."},
    {"category": "countdown", "mechanism": "A visible change creates a gentle time limit",
     "guidance": "State what changes and what the characters can still choose to do."},
    {"category": "emotional_curiosity", "mechanism": "A character reacts to a familiar place or object in a surprising way",
     "guidance": "Resolve the emotion through behavior, not an unexplained speech."},
    {"category": "comedy", "mechanism": "A simple goal produces an escalating physical misunderstanding",
     "guidance": "Let each gag grow from the previous action and end with a kind payoff."},
    {"category": "impossible_situation", "mechanism": "Two visible facts seem unable to be true at once",
     "guidance": "The reveal must explain both facts without supernatural danger or deception."},
    {"category": "unusual_discovery", "mechanism": "The characters notice a tiny detail that changes their plan",
     "guidance": "Plant the detail in the opening image and make it matter later."},
    {"category": "character_dilemma", "mechanism": "A character must choose between two understandable actions",
     "guidance": "Make the decision visible and let it change the relationship or goal."},
    {"category": "contradiction", "mechanism": "The narration's claim is playfully contradicted by the image",
     "guidance": "Keep the contradiction honest, brief, and resolved by the story."},
]

HOOK_RATING_FIELDS = (
    "immediate_comprehension",
    "curiosity_gap",
    "visual_impact",
    "story_relevance",
    "promise_payoff_consistency",
    "age_suitability",
)


def score_hook(ratings):
    """Return a normalized 0-100 advisory score and field-level feedback."""
    missing = [key for key in HOOK_RATING_FIELDS if key not in ratings]
    if missing:
        raise ValueError("Hook ratings missing: " + ", ".join(missing))
    invalid = [key for key in HOOK_RATING_FIELDS
               if isinstance(ratings[key], bool) or not isinstance(ratings[key], (int, float))
               or not 1 <= ratings[key] <= 5]
    if invalid:
        raise ValueError("Hook ratings must be numbers from 1 to 5: " + ", ".join(invalid))
    score = round(sum(ratings[key] for key in HOOK_RATING_FIELDS) / (5 * len(HOOK_RATING_FIELDS)) * 100)
    return {"score": score, "ratings": {key: ratings[key] for key in HOOK_RATING_FIELDS}}
