from __future__ import annotations

import pandas as pd

from ftd_core.links import LinkConfig, evaluate_link


CONFIG = LinkConfig(
    max_gap_days=730,
    strict_semantic=0.85,
    moderate_semantic=0.65,
    minimum_score=0.60,
    semantic_weight=0.55,
    named_weight=0.15,
    place_weight=0.15,
    lexical_weight=0.10,
    time_weight=0.05,
)


def _evaluate(**overrides):
    values = {
        "source_id": "a",
        "target_id": "b",
        "source_date": pd.Timestamp("2020-01-01", tz="UTC"),
        "target_date": pd.Timestamp("2020-06-01", tz="UTC"),
        "semantic_similarity": 0.90,
        "source_named": {"empresa uno"},
        "target_named": {"empresa uno"},
        "source_places": {"penco"},
        "target_places": {"penco"},
        "source_lexical": {"proyecto", "rechazo"},
        "target_lexical": {"proyecto", "consulta"},
        "config": CONFIG,
    }
    values.update(overrides)
    return evaluate_link(**values)


def test_evaluate_link_rejects_reverse_time():
    result = _evaluate(
        source_date=pd.Timestamp("2021-01-01", tz="UTC"),
        target_date=pd.Timestamp("2020-01-01", tz="UTC"),
    )

    assert result is None


def test_evaluate_link_rejects_gap_beyond_window():
    result = _evaluate(target_date=pd.Timestamp("2023-01-01", tz="UTC"))

    assert result is None


def test_strict_semantic_gate_accepts_without_literal_overlap():
    result = _evaluate(
        semantic_similarity=0.91,
        source_named=set(),
        target_named=set(),
        source_places=set(),
        target_places=set(),
        source_lexical=set(),
        target_lexical=set(),
    )

    assert result is not None
    assert result["gate_reason"] == "strict_semantic"


def test_moderate_semantic_gate_requires_literal_corroboration():
    rejected = _evaluate(
        semantic_similarity=0.70,
        source_named=set(),
        target_named=set(),
        source_places=set(),
        target_places=set(),
        source_lexical=set(),
        target_lexical=set(),
    )
    accepted = _evaluate(semantic_similarity=0.70)

    assert rejected is None
    assert accepted is not None
    assert accepted["gate_reason"] == "corroborated_semantic"


def test_accepted_link_exposes_all_score_components():
    result = _evaluate()

    assert result is not None
    assert set(result) >= {
        "source_id",
        "target_id",
        "gap_days",
        "semantic_similarity",
        "named_overlap",
        "place_overlap",
        "lexical_overlap",
        "time_decay",
        "score",
        "gate_reason",
    }
    expected = (
        0.55 * result["semantic_similarity"]
        + 0.15 * result["named_overlap"]
        + 0.15 * result["place_overlap"]
        + 0.10 * result["lexical_overlap"]
        + 0.05 * result["time_decay"]
    )
    assert result["score"] == expected
