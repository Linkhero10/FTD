from __future__ import annotations

import pandas as pd
import pytest

from ftd_hebra_benchmark.pairwise import build_pair_audit, pairwise_metrics


def test_pairwise_metrics_match_hand_calculation_and_exclude_indeterminate():
    gold = pd.DataFrame(
        [
            ("C1", "1", "2", "mismo_proceso_especifico"),
            ("C2", "3", "4", "mismo_proceso_especifico"),
            ("C3", "1", "3", "mismo_macroproceso"),
            ("C4", "2", "4", "no_relacionado"),
            ("C5", "2", "3", "relacionado_tematicamente"),
            ("C6", "1", "4", "indeterminado"),
        ],
        columns=["case_id", "document_id_a", "document_id_b", "label"],
    )
    assignments = pd.DataFrame(
        {
            "document_id": ["1", "2", "3", "4"],
            "strict_unit_id": ["A", "A", "A", "B"],
            "assignment_status": ["assigned"] * 4,
            "abstention_reason": [None] * 4,
        }
    )

    audit = build_pair_audit(gold, assignments, system_name="FTD")
    result = pairwise_metrics(audit)

    assert result["primary"]["tp"] == 1
    assert result["primary"]["fp"] == 2
    assert result["primary"]["fn"] == 1
    assert result["primary"]["tn"] == 1
    assert result["primary"]["precision"] == pytest.approx(1 / 3)
    assert result["primary"]["recall"] == pytest.approx(1 / 2)
    assert result["primary"]["f1"] == pytest.approx(0.4)
    assert result["primary"]["excluded_indeterminate"] == 1
    assert result["sensitivity_indeterminate_as_error"]["errors"] == 4
    assert result["sensitivity_indeterminate_as_error"]["accuracy"] == pytest.approx(
        2 / 6
    )


def test_conditional_pairwise_panel_excludes_pairs_with_unassigned_documents():
    gold = pd.DataFrame(
        [("C1", "1", "2", "mismo_proceso_especifico")],
        columns=["case_id", "document_id_a", "document_id_b", "label"],
    )
    assignments = pd.DataFrame(
        {
            "document_id": ["1", "2"],
            "strict_unit_id": ["A", None],
            "assignment_status": ["assigned", "unassigned"],
            "abstention_reason": [None, "abstain_low_margin"],
        }
    )

    result = pairwise_metrics(build_pair_audit(gold, assignments, system_name="FTD"))

    assert result["primary"]["fn"] == 1
    assert result["conditional_joint_assignment"]["denominator"] == 0


def test_pairwise_f1_is_zero_when_positive_exists_but_none_is_recovered():
    gold = pd.DataFrame(
        [("C1", "1", "2", "mismo_proceso_especifico")],
        columns=["case_id", "document_id_a", "document_id_b", "label"],
    )
    assignments = pd.DataFrame(
        {
            "document_id": ["1", "2"],
            "strict_unit_id": ["A", "B"],
            "assignment_status": ["assigned", "assigned"],
            "abstention_reason": [None, None],
        }
    )

    result = pairwise_metrics(build_pair_audit(gold, assignments, system_name="FTD"))

    assert result["primary"]["precision"] == 0.0
    assert result["primary"]["recall"] == 0.0
    assert result["primary"]["f1"] == 0.0
