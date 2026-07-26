from __future__ import annotations

from collections import Counter
from typing import Any

import pandas as pd


STRICT_POSITIVE = "mismo_proceso_especifico"
INDETERMINATE = "indeterminado"
STRICT_NEGATIVE_LABELS = (
    "mismo_macroproceso",
    "relacionado_tematicamente",
    "no_relacionado",
)


def coassignment_diagnostics(
    ftd_audit: pd.DataFrame,
    hebra_audit: pd.DataFrame,
) -> dict[str, Any]:
    left = ftd_audit[["case_id", "predicted_same"]].rename(
        columns={"predicted_same": "ftd_same"}
    )
    right = hebra_audit[["case_id", "predicted_same"]].rename(
        columns={"predicted_same": "hebra_same"}
    )
    merged = left.merge(right, on="case_id", how="outer", validate="one_to_one")
    if merged[["ftd_same", "hebra_same"]].isna().any().any():
        raise ValueError("FTD and HEBRA audits must contain identical case_ids")
    ftd_same = merged["ftd_same"].astype(bool)
    hebra_same = merged["hebra_same"].astype(bool)
    both = int((ftd_same & hebra_same).sum())
    ftd_only = int((ftd_same & ~hebra_same).sum())
    hebra_only = int((~ftd_same & hebra_same).sum())
    neither = int((~ftd_same & ~hebra_same).sum())
    denominator = len(merged)
    union = both + ftd_only + hebra_only
    return {
        "both_coassign": both,
        "ftd_only": ftd_only,
        "hebra_only": hebra_only,
        "neither": neither,
        "observed_agreement": (both + neither) / denominator if denominator else None,
        "coassignment_jaccard": both / union if union else None,
        "denominator": denominator,
    }


def _system_coverage(
    assignments: pd.DataFrame,
    document_ids: set[str],
) -> dict[str, Any]:
    indexed = assignments.copy()
    indexed["document_id"] = indexed["document_id"].astype(str)
    indexed = indexed[indexed["document_id"].isin(document_ids)]
    found = set(indexed["document_id"])
    missing = sorted(document_ids - found)
    if missing:
        raise ValueError(f"assignment table missing evaluated IDs: {missing}")
    assigned_mask = indexed["assignment_status"].eq("assigned")
    assigned = int(assigned_mask.sum())
    unassigned = len(indexed) - assigned
    reasons = Counter(
        str(value)
        for value in indexed.loc[~assigned_mask, "abstention_reason"]
        if pd.notna(value)
    )
    return {
        "documents": len(indexed),
        "assigned": assigned,
        "unassigned": unassigned,
        "coverage": assigned / len(indexed) if len(indexed) else None,
        "abstention_rate": unassigned / len(indexed) if len(indexed) else None,
        "abstention_reasons": dict(sorted(reasons.items())),
    }


def coverage_diagnostics(
    ftd_assignments: pd.DataFrame,
    hebra_assignments: pd.DataFrame,
    *,
    document_ids: set[str],
) -> dict[str, Any]:
    normalized_ids = {str(item) for item in document_ids}
    return {
        "FTD": _system_coverage(ftd_assignments, normalized_ids),
        "HEBRA": _system_coverage(hebra_assignments, normalized_ids),
        "construct_comparison": {
            "raw_rates_directly_comparable": False,
            "FTD": "decision_posterior_por_soporte_y_margen",
            "HEBRA": "ausencia_upstream_de_llm_project_name_propagada_por_asignacion",
            "allowed_use": "descripcion_separada_sin_ranking_ni_delta_de_calidad",
        },
    }


def false_fragmentation(audit: pd.DataFrame) -> dict[str, int]:
    fragmented = audit[
        audit["label"].eq(STRICT_POSITIVE)
        & ~audit["predicted_same"].astype(bool)
    ]
    result = {
        "total": int(len(fragmented)),
        "different_strict_units": 0,
        "one_unassigned": 0,
        "both_unassigned": 0,
    }
    for _, row in fragmented.iterrows():
        assigned_count = int(bool(row["assigned_a"])) + int(bool(row["assigned_b"]))
        if assigned_count == 2:
            result["different_strict_units"] += 1
        elif assigned_count == 1:
            result["one_unassigned"] += 1
        else:
            result["both_unassigned"] += 1
    return result


def overaggregation(audit: pd.DataFrame) -> dict[str, Any]:
    predicted_same = audit[audit["predicted_same"].astype(bool)]
    by_label = {
        label: int(predicted_same["label"].eq(label).sum())
        for label in STRICT_NEGATIVE_LABELS
    }
    return {
        "primary_total": sum(by_label.values()),
        "by_label": by_label,
        "indeterminate_sensitivity": int(
            predicted_same["label"].eq(INDETERMINATE).sum()
        ),
    }


def pair_assignment_counts(audit: pd.DataFrame) -> dict[str, int]:
    counts = {"zero_assigned": 0, "one_assigned": 0, "two_assigned": 0}
    for _, row in audit.iterrows():
        assigned = int(bool(row["assigned_a"])) + int(bool(row["assigned_b"]))
        counts[("zero_assigned", "one_assigned", "two_assigned")[assigned]] += 1
    return counts
