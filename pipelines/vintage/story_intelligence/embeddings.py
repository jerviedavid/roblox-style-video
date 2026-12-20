"""Embedding-based semantic originality support with a dependency-free fallback."""

import math
import re


class EmbeddingSimilarity:
    def __init__(self, provider=None):
        self.provider = provider

    def score(self, candidate_text, previous_text):
        if self.provider is not None:
            try:
                vectors = self.provider.embed([candidate_text, previous_text])
                if len(vectors) == 2:
                    return cosine(vectors[0], vectors[1])
            except Exception:
                pass
        return cosine(term_vector(candidate_text), term_vector(previous_text))


def term_vector(text):
    terms = re.findall(r"[a-z0-9]+", text.lower())
    return _normalized_frequency(terms)


def _normalized_frequency(terms):
    vector = {}
    for term in terms:
        vector[term] = vector.get(term, 0) + 1
    norm = math.sqrt(sum(value * value for value in vector.values())) or 1.0
    return {key: value / norm for key, value in vector.items()}


def cosine(left, right):
    if not left or not right:
        return 0.0
    if isinstance(left, dict):
        terms = set(left) & set(right)
        dot = sum(left[key] * right[key] for key in terms)
        left_norm = math.sqrt(sum(value * value for value in left.values())) or 1.0
        right_norm = math.sqrt(sum(value * value for value in right.values())) or 1.0
        return dot / (left_norm * right_norm)
    dimension = min(len(left), len(right))
    if dimension == 0:
        return 0.0
    dot = sum(left[index] * right[index] for index in range(dimension))
    left_norm = math.sqrt(sum(value * value for value in left)) or 1.0
    right_norm = math.sqrt(sum(value * value for value in right)) or 1.0
    return dot / (left_norm * right_norm)
