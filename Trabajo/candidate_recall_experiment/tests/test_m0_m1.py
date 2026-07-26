from __future__ import annotations

import pandas as pd

from ftd_candidate_recall.m0_m1 import (
    agreement_metrics,
    integrate_cases,
    wilson_interval,
)


def test_wilson_interval_for_three_of_fifteen():
    low, high = wilson_interval(3, 15)
    assert round(low, 4) == 0.0705
    assert round(high, 4) == 0.4519


def test_agreement_metrics_require_exact_case_alignment():
    gpt = {
        "cases": [
            {"case_id": "A", "decision": "asignacion_correcta"},
            {"case_id": "B", "decision": "asignacion_incorrecta"},
        ]
    }
    claude = {
        "cases": [
            {"case_id": "A", "decision": "asignacion_correcta"},
            {"case_id": "B", "decision": "asignacion_incorrecta"},
        ]
    }
    result = agreement_metrics(gpt, claude)
    assert result["agreement"] == 1.0
    assert result["cohen_kappa"] == 1.0


def test_integrated_m1_validation_counts_errors_and_net_change():
    key = {
        "cases": [
            {"case_id": "A", "document_id": "1", "candidate_community": "T1"},
            {"case_id": "B", "document_id": "2", "candidate_community": "T2"},
        ]
    }
    decisions = {
        "cases": [
            {"case_id": "A", "decision": "asignacion_correcta"},
            {"case_id": "B", "decision": "asignacion_incorrecta"},
        ]
    }
    audit = pd.DataFrame(
        [
            {"document_id": "1", "louvain_community": "T1", "margin_m0": 0.01, "margin_m1": 0.6},
            {"document_id": "2", "louvain_community": "T2", "margin_m0": 0.01, "margin_m1": 0.5},
        ]
    )
    assignments = pd.DataFrame(
        [
            {"id": "1", "support": 10},
            {"id": "2", "support": 20},
        ]
    )
    frame, summary = integrate_cases(key, decisions, audit, assignments)
    assert len(frame) == 2
    assert summary["incremental_precision"] == 0.5
    assert summary["errors_introduced"] == 1
    assert summary["net_correct_decision_change"] == 0
