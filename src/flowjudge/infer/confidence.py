from __future__ import annotations


def classify(occurrences: int, total_samples: int) -> str:
    if total_samples == 0 or total_samples < 8:
        return "insufficient"
    presence = occurrences / total_samples
    if presence == 1.0:
        return "high"
    if presence >= 0.9:
        return "low"
    return "optional"
