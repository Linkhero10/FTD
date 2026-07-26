from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class LinkConfig:
    max_gap_days: int
    strict_semantic: float
    moderate_semantic: float
    minimum_score: float
    semantic_weight: float
    named_weight: float
    place_weight: float
    lexical_weight: float
    time_weight: float


def jaccard(left: set[str], right: set[str]) -> float:
    union = left | right
    return float(len(left & right) / len(union)) if union else 0.0


def evaluate_link(
    *,
    source_id: str,
    target_id: str,
    source_date: pd.Timestamp,
    target_date: pd.Timestamp,
    semantic_similarity: float,
    source_named: set[str],
    target_named: set[str],
    source_places: set[str],
    target_places: set[str],
    source_lexical: set[str],
    target_lexical: set[str],
    config: LinkConfig,
) -> dict[str, float | int | str] | None:
    gap_days = int((target_date - source_date).total_seconds() // 86400)
    if gap_days < 0 or gap_days > config.max_gap_days:
        return None

    named_overlap = jaccard(source_named, target_named)
    place_overlap = jaccard(source_places, target_places)
    lexical_overlap = jaccard(source_lexical, target_lexical)
    corroboration = max(named_overlap, place_overlap, lexical_overlap)

    if semantic_similarity >= config.strict_semantic:
        gate_reason = "strict_semantic"
    elif semantic_similarity >= config.moderate_semantic and corroboration > 0.0:
        gate_reason = "corroborated_semantic"
    else:
        return None

    time_decay = max(0.0, 1.0 - gap_days / config.max_gap_days)
    score = (
        config.semantic_weight * semantic_similarity
        + config.named_weight * named_overlap
        + config.place_weight * place_overlap
        + config.lexical_weight * lexical_overlap
        + config.time_weight * time_decay
    )
    if gate_reason == "corroborated_semantic" and score < config.minimum_score:
        return None

    return {
        "source_id": str(source_id),
        "target_id": str(target_id),
        "gap_days": gap_days,
        "semantic_similarity": float(semantic_similarity),
        "named_overlap": named_overlap,
        "place_overlap": place_overlap,
        "lexical_overlap": lexical_overlap,
        "time_decay": time_decay,
        "score": score,
        "gate_reason": gate_reason,
    }
