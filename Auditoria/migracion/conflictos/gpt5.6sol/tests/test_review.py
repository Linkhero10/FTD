from __future__ import annotations

import pandas as pd

from ftd_core.review import build_blind_pair_review


def test_blind_review_hides_system_assignments_and_separates_answer_key():
    assignments = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "trajectory_id": ["T1", "T1", "T2", None],
            "status": ["assigned", "assigned", "assigned", "abstain_low_margin"],
        }
    )
    links = pd.DataFrame(
        {
            "source_id": ["a", "a", "c"],
            "target_id": ["b", "c", "d"],
            "score": [0.9, 0.8, 0.7],
        }
    )
    corpus = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "titulo": ["A", "B", "C", "D"],
            "fecha_iso": ["2020-01-01"] * 4,
            "fuente": ["x"] * 4,
        }
    )

    blind, key = build_blind_pair_review(assignments, links, corpus, per_stratum=1, seed=42)

    assert "trajectory_id" not in blind.columns
    assert "system_relation" not in blind.columns
    assert "sample_stratum" not in blind.columns
    assert blind["reviewer_same_process"].isna().all()
    assert set(key["sample_stratum"]) == {"internal", "boundary", "abstention"}
    assert set(key["system_relation"]) == {"same_trajectory", "different_trajectory", "abstention_boundary"}
