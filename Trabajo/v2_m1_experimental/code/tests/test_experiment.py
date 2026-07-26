import pandas as pd

from ftd_core_v2_m1.experiment import (
    aggregate_metrics,
    build_blind_review_package,
    build_document_audit,
    stability_comparison,
)


def _assignments(status_a: str, status_b: str) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "id": "a",
                "trajectory_id": "T0001" if status_a == "assigned" else None,
                "status": status_a,
                "support": 3,
                "membership_score": 0.8,
                "alternative_score": 0.59 if status_a != "assigned" else 0.0,
                "margin": 0.21 if status_a != "assigned" else 0.8,
            },
            {
                "id": "b",
                "trajectory_id": "T0001" if status_b == "assigned" else None,
                "status": status_b,
                "support": 3,
                "membership_score": 0.8,
                "alternative_score": 0.0,
                "margin": 0.8,
            },
            {
                "id": "c",
                "trajectory_id": "T0001",
                "status": "assigned",
                "support": 3,
                "membership_score": 0.75,
                "alternative_score": 0.0,
                "margin": 0.75,
            },
        ]
    )


def test_document_audit_records_removed_external_edge_and_state_change():
    m0 = _assignments("abstain_low_margin", "assigned")
    m1 = _assignments("assigned", "assigned")
    m1.loc[m1["id"].eq("a"), ["alternative_score", "margin"]] = [0.0, 0.8]
    links = [
        {"source_id": "a", "target_id": "b", "score": 0.80},
        {"source_id": "a", "target_id": "x", "score": 0.59},
    ]
    audit = build_document_audit(
        ids=["a", "b", "c", "x"],
        links=links,
        partition={"a": "T0001", "b": "T0001", "c": "T0001", "x": "T0002"},
        m0=m0,
        m1=m1,
        minimum_edge_score=0.60,
    ).set_index("document_id")

    assert audit.loc["a", "state_change"] == "abstinent_to_assigned"
    assert audit.loc["a", "best_internal_edge"] == "b|0.800000000000"
    assert audit.loc["a", "best_external_edge_m0"] == "x|0.590000000000"
    assert audit.loc["a", "best_external_edge_m1"] == ""
    assert audit.loc["a", "removed_external_edge_score"] == 0.59


def test_stability_comparison_uses_shared_ids_and_reports_full_panel():
    left = _assignments("abstain_low_margin", "assigned")
    right = _assignments("assigned", "assigned").query("id != 'c'").copy()
    metrics = stability_comparison(
        left,
        right,
        left_partition={"a": "T0001", "b": "T0001", "c": "T0001"},
        right_partition={"a": "T0001", "b": "T0001"},
    )

    assert metrics["shared_ids"] == 2
    assert metrics["assigned_abstained_change_percent"] == 50.0
    assert metrics["assigned_set_jaccard"] == 0.5
    assert metrics["abstention_cause_stability"] == 0.5
    assert metrics["same_community_proportion"] == 1.0
    assert "assigned_partition_ari" in metrics
    assert "coassignment_pair_jaccard" in metrics


def test_blind_package_hides_modes_scores_statuses_and_selection_reason():
    changes = build_document_audit(
        ids=["a", "b", "c"],
        links=[{"source_id": "a", "target_id": "b", "score": 0.8}],
        partition={"a": "T0001", "b": "T0001", "c": "T0001"},
        m0=_assignments("abstain_low_margin", "assigned"),
        m1=_assignments("assigned", "assigned"),
        minimum_edge_score=0.60,
    )
    corpus = pd.DataFrame(
        [
            {"id": "a", "titulo": "A", "contenido_completo": "Texto A", "fecha_iso": "2020-01-01", "fuente": "f1"},
            {"id": "b", "titulo": "B", "contenido_completo": "Texto B", "fecha_iso": "2020-01-02", "fuente": "f2"},
            {"id": "c", "titulo": "C", "contenido_completo": "Texto C", "fecha_iso": "2020-01-03", "fuente": "f3"},
        ]
    )
    blind, key = build_blind_review_package(
        changes=changes,
        corpus=corpus,
        partition={"a": "T0001", "b": "T0001", "c": "T0001"},
        m1=_assignments("assigned", "assigned"),
        max_cases=10,
        representatives=2,
        seed=42,
    )
    serialized = str(blind).lower()
    assert "m0" not in serialized
    assert "m1" not in serialized
    assert "score" not in serialized
    assert "abstain" not in serialized
    assert "selection_reason" not in serialized
    assert blind["cases"][0]["decision"] is None
    assert key["cases"][0]["state_m0"] == "abstain_low_margin"
    assert key["cases"][0]["state_m1"] == "assigned"


def test_aggregate_metrics_separates_structural_effect_from_validation():
    m0 = _assignments("abstain_low_margin", "assigned")
    m1 = _assignments("assigned", "assigned")
    partition = {"a": "T0001", "b": "T0001", "c": "T0001"}
    result = aggregate_metrics(
        m0=m0,
        m1=m1,
        partition_m0=partition,
        partition_m1=partition,
        family_assignments=pd.DataFrame(
            {"id": ["a", "b", "c"], "family_topic": [1, 1, 2]}
        ),
    )

    assert result["partition_identical_bitwise"] is True
    assert result["m0"]["assigned"] == 2
    assert result["m1"]["assigned"] == 3
    assert result["coverage_change_percentage_points"] > 0
    assert result["adjudication_executed"] is False
    assert result["empirical_success_classification"] == "not_evaluable_before_external_adjudication"
