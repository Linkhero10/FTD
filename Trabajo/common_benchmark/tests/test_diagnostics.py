from __future__ import annotations

import pandas as pd

from ftd_hebra_benchmark.diagnostics import (
    coassignment_diagnostics,
    coverage_diagnostics,
    false_fragmentation,
    overaggregation,
)


def _audit(system: str, predictions: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(
        predictions,
        columns=[
            "case_id",
            "label",
            "predicted_same",
            "assigned_a",
            "assigned_b",
        ],
    ).assign(system=system)


def test_coassignment_reports_four_cells_and_jaccard():
    ftd = _audit(
        "FTD",
        [
            ("C1", "mismo_proceso_especifico", True, True, True),
            ("C2", "mismo_proceso_especifico", True, True, True),
            ("C3", "no_relacionado", False, True, True),
            ("C4", "no_relacionado", False, True, True),
        ],
    )
    hebra = _audit(
        "HEBRA",
        [
            ("C1", "mismo_proceso_especifico", True, True, True),
            ("C2", "mismo_proceso_especifico", False, True, True),
            ("C3", "no_relacionado", True, True, True),
            ("C4", "no_relacionado", False, True, True),
        ],
    )

    result = coassignment_diagnostics(ftd, hebra)

    assert result == {
        "both_coassign": 1,
        "ftd_only": 1,
        "hebra_only": 1,
        "neither": 1,
        "observed_agreement": 0.5,
        "coassignment_jaccard": 1 / 3,
        "denominator": 4,
    }


def test_coverage_preserves_distinct_abstention_causes():
    ftd = pd.DataFrame(
        {
            "document_id": ["1", "2", "3"],
            "strict_unit_id": ["T1", None, None],
            "assignment_status": ["assigned", "unassigned", "unassigned"],
            "abstention_reason": [None, "abstain_low_margin", "abstain_low_support"],
        }
    )
    hebra = pd.DataFrame(
        {
            "document_id": ["1", "2", "3"],
            "strict_unit_id": ["S1", "S1", None],
            "assignment_status": ["assigned", "assigned", "unassigned"],
            "abstention_reason": [None, None, "SIN_SUBHILO_ESPECIFICO"],
        }
    )

    result = coverage_diagnostics(ftd, hebra, document_ids={"1", "2", "3"})

    assert result["FTD"]["assigned"] == 1
    assert result["FTD"]["abstention_reasons"] == {
        "abstain_low_margin": 1,
        "abstain_low_support": 1,
    }
    assert result["HEBRA"]["assigned"] == 2
    assert result["HEBRA"]["abstention_reasons"] == {
        "SIN_SUBHILO_ESPECIFICO": 1
    }
    assert result["construct_comparison"] == {
        "raw_rates_directly_comparable": False,
        "FTD": "decision_posterior_por_soporte_y_margen",
        "HEBRA": "ausencia_upstream_de_llm_project_name_propagada_por_asignacion",
        "allowed_use": "descripcion_separada_sin_ranking_ni_delta_de_calidad",
    }


def test_fragmentation_separates_different_units_from_abstention():
    audit = _audit(
        "FTD",
        [
            ("C1", "mismo_proceso_especifico", False, True, True),
            ("C2", "mismo_proceso_especifico", False, True, False),
            ("C3", "mismo_proceso_especifico", False, False, False),
            ("C4", "mismo_macroproceso", False, True, True),
        ],
    )

    result = false_fragmentation(audit)

    assert result == {
        "total": 3,
        "different_strict_units": 1,
        "one_unassigned": 1,
        "both_unassigned": 1,
    }


def test_overaggregation_keeps_non_strict_gold_categories_separate():
    audit = _audit(
        "HEBRA",
        [
            ("C1", "mismo_macroproceso", True, True, True),
            ("C2", "relacionado_tematicamente", True, True, True),
            ("C3", "no_relacionado", True, True, True),
            ("C4", "indeterminado", True, True, True),
            ("C5", "mismo_proceso_especifico", True, True, True),
        ],
    )

    result = overaggregation(audit)

    assert result["primary_total"] == 3
    assert result["by_label"] == {
        "mismo_macroproceso": 1,
        "relacionado_tematicamente": 1,
        "no_relacionado": 1,
    }
    assert result["indeterminate_sensitivity"] == 1
