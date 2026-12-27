'''qgram.py
Utility functions for q-gram (bigram) analysis.
Provides deterministic bigram scoring used by the lateralus-lang tutorial.
'''\n\nfrom __future__ import annotations\n\nfrom collections import Counter\nfrom typing import Dict, Tuple\n\n\ndef bigrams(s: str) -> Tuple[Tuple[str, str], ...]:\n    """Return a tuple of overlapping bigrams for the given string.
\n    Handles empty strings and strings shorter than two characters gracefully
    by returning an empty tuple.
    """\n    if len(s) < 2:\n        return ()\n    return tuple((s[i], s[i + 1]) for i in range(len(s) - 1))\n\n\ndef bigram_score(a: str, b: str) -> float:\n    """Calculate a similarity score between two strings based on bigram overlap.
\n    The score is the Dice coefficient: 2 * |X ∩ Y| / (|X| + |Y|) where X and Y are
    multisets of bigrams. Returns 0.0 for non‑overlapping strings and 1.0 for
    identical strings. Handles edge cases such as empty inputs.
    """\n    bigrams_a = Counter(bigrams(a))\n    bigrams_b = Counter(bigrams(b))\n\n    if not bigrams_a and not bigrams_b:
        # Both strings are empty or length 1 – treat as perfect match
        return 1.0\n    if not bigrams_a or not bigrams_b:
        return 0.0\n\n    intersection = sum((bigrams_a & bigrams_b).values())\n    total = sum(bigrams_a.values()) + sum(bigrams_b.values())\n    return 2 * intersection / total\n\n\ndef best_match(target: str, candidates: list[str]) -> Tuple[str, float]:\n    """Return the candidate with the highest bigram score against the target.
\n    In case of ties, the first occurring candidate is returned.
    """\n    best = None\n    best_score = -1.0\n    for cand in candidates:\n        score = bigram_score(target, cand)\n        if score > best_score:\n            best = cand\n            best_score = score\n    return best, best_score\n