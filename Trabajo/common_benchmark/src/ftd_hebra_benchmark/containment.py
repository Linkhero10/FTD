from __future__ import annotations

from typing import Any

import pandas as pd


def trajectory_to_macrohilo(
    ftd_assignments: pd.DataFrame,
    hebra_assignments: pd.DataFrame,
) -> dict[str, Any]:
    ftd = ftd_assignments[
        ftd_assignments["assignment_status"].eq("assigned")
        & ftd_assignments["strict_unit_id"].notna()
    ][["document_id", "strict_unit_id"]].copy()
    ftd["document_id"] = ftd["document_id"].astype(str)
    hebra = hebra_assignments[["document_id", "macrohilo_id"]].copy()
    hebra["document_id"] = hebra["document_id"].astype(str)
    merged = ftd.merge(hebra, on="document_id", how="left", validate="one_to_one")
    excluded_missing_macro = int(merged["macrohilo_id"].isna().sum())
    eligible = merged[merged["macrohilo_id"].notna()].copy()

    trajectory_rows: dict[str, dict[str, Any]] = {}
    dominant_total = 0
    purity_values: list[float] = []
    spanning = 0
    minority_documents = 0
    for trajectory_id, group in eligible.groupby("strict_unit_id", sort=True):
        counts = group["macrohilo_id"].astype(str).value_counts()
        dominant_count = int(counts.max())
        dominant_candidates = sorted(counts[counts.eq(dominant_count)].index.tolist())
        dominant = dominant_candidates[0]
        documents = int(len(group))
        purity = dominant_count / documents
        represented = int(len(counts))
        minority = documents - dominant_count
        dominant_total += dominant_count
        purity_values.append(purity)
        minority_documents += minority
        if represented > 1:
            spanning += 1
        trajectory_rows[str(trajectory_id)] = {
            "documents": documents,
            "represented_macrohilos": represented,
            "dominant_macrohilo": dominant,
            "dominant_documents": dominant_count,
            "dominant_share": purity,
            "minority_documents": minority,
        }

    eligible_count = int(len(eligible))
    return {
        "eligible_documents": eligible_count,
        "excluded_missing_macrohilo": excluded_missing_macro,
        "trajectories_evaluated": len(trajectory_rows),
        "weighted_purity": (
            dominant_total / eligible_count if eligible_count else None
        ),
        "unweighted_mean_purity": (
            sum(purity_values) / len(purity_values) if purity_values else None
        ),
        "trajectories_spanning_multiple_macrohilos": spanning,
        "minority_documents": minority_documents,
        "trajectories": trajectory_rows,
    }

