from __future__ import annotations

import pandas as pd

from ftd_candidate_recall.candidates import (
    compute_knn_rank_table,
    candidate_pairs_at_k,
    condition_config,
    union_candidate_pairs,
)
from ftd_candidate_recall.metrics import classify_failure_stage
from ftd_candidate_recall.referents import (
    build_reference_candidate_pairs,
    extract_strong_referents,
)
from ftd_candidate_recall.runner import partition_from_links


def test_k_conditions_are_nested():
    ranks = pd.DataFrame(
        [
            {"left_pos": 0, "right_pos": 1, "min_rank": 20},
            {"left_pos": 0, "right_pos": 2, "min_rank": 70},
            {"left_pos": 0, "right_pos": 3, "min_rank": 150},
        ]
    )
    k48 = candidate_pairs_at_k(ranks, 48)
    k96 = candidate_pairs_at_k(ranks, 96)
    k192 = candidate_pairs_at_k(ranks, 192)
    assert k48 < k96 < k192


def test_knn_rank_table_records_directional_recovery():
    embeddings = pd.DataFrame(
        [[1.0, 0.0], [0.9, 0.1], [0.0, 1.0]]
    ).to_numpy()
    ranks = compute_knn_rank_table(embeddings, max_k=2)
    pair = ranks[(ranks["left_pos"] == 0) & (ranks["right_pos"] == 1)].iloc[0]
    assert pair["rank_left_to_right"] == 1
    assert pair["rank_right_to_left"] == 1
    assert pair["min_rank"] == 1


def test_only_k_changes_between_knn_conditions():
    base = {
        "nearest_neighbors": 48,
        "minimum_edge_score": 0.58,
        "min_support": 5,
        "min_margin": 0.02,
        "seed": 123,
    }
    c48 = condition_config(base, 48)
    c96 = condition_config(base, 96)
    differing = {key for key in c48 if c48[key] != c96[key]}
    assert differing == {"nearest_neighbors"}


def test_reference_union_never_removes_knn_candidates():
    knn = {(0, 1), (2, 3)}
    reference = {(1, 2), (2, 3)}
    union = union_candidate_pairs(knn, reference)
    assert knn <= union
    assert union == {(0, 1), (1, 2), (2, 3)}


def test_failure_stage_uses_first_causal_loss():
    assert classify_failure_stage(candidate=False, outside_window=True) == "missing_knn_candidate"
    assert classify_failure_stage(candidate=True, outside_window=True) == "outside_time_window"
    assert classify_failure_stage(candidate=True, outside_window=False, retained_edge=False) == "below_edge_threshold"
    assert classify_failure_stage(
        candidate=True,
        outside_window=False,
        retained_edge=True,
        same_partition=False,
    ) == "different_partition"
    assert classify_failure_stage(
        candidate=True,
        outside_window=False,
        retained_edge=True,
        same_partition=True,
        state_a="abstain_low_support",
        state_b="assigned",
    ) == "low_support"
    assert classify_failure_stage(
        candidate=True,
        outside_window=False,
        retained_edge=True,
        same_partition=True,
        state_a="assigned",
        state_b="abstain_low_margin",
    ) == "low_margin"


def test_referent_extraction_keeps_specific_objects_and_rejects_generic_terms():
    text = (
        "El proyecto minero Dominga en La Higuera fue revisado. "
        "La consulta indígena del Salar de Agua Amarga continuó. "
        "También se habló de litio, minería, SMA y agua."
    )
    refs = extract_strong_referents(text)
    values = {item["value"] for item in refs}
    assert "proyecto minero dominga" in values
    assert "salar de agua amarga" in values
    assert not {"litio", "mineria", "sma", "agua"}.intersection(values)


def test_reference_candidates_require_same_typed_specific_referent():
    texts = [
        "El proyecto minero Dominga fue revisado.",
        "Nueva reclamación contra el proyecto minero Dominga.",
        "La minería y el agua generan debate.",
    ]
    pairs, audit = build_reference_candidate_pairs(texts, max_group_size=20)
    assert pairs == {(0, 1)}
    assert audit["accepted_referents"] == 1


def test_partition_uses_only_retained_edges():
    ids = ["1", "2", "3"]
    links = [
        {"source_id": "1", "target_id": "2", "score": 0.60},
        {"source_id": "2", "target_id": "3", "score": 0.57},
    ]
    partition = partition_from_links(
        ids,
        links,
        minimum_edge_score=0.58,
        seed=123,
    )
    assert partition["1"] == partition["2"]
    assert partition["3"] != partition["2"]
