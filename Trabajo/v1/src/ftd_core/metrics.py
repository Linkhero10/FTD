from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score


def summarize_assignments(assignments: pd.DataFrame) -> dict[str, float | int]:
    documents = len(assignments)
    assigned_mask = assignments["status"].eq("assigned")
    assigned = int(assigned_mask.sum())
    return {
        "documents": documents,
        "assigned": assigned,
        "abstained": documents - assigned,
        "coverage": float(assigned / documents) if documents else 0.0,
        "trajectories": int(assignments.loc[assigned_mask, "trajectory_id"].nunique()),
    }


def _normalize_rows(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return matrix / np.maximum(norms, 1e-12)


def embedding_cluster_metrics(
    assignments: pd.DataFrame,
    embeddings: np.ndarray,
    ordered_ids: list[str],
) -> dict[str, float | int | None]:
    positions = {str(item): index for index, item in enumerate(ordered_ids)}
    selected = assignments[
        assignments["trajectory_id"].notna()
        & assignments["id"].astype(str).isin(positions)
    ].copy()
    if selected.empty:
        return {"evaluated_documents": 0, "cohesion": None, "margin": None}

    selected["position"] = selected["id"].astype(str).map(positions)
    vectors = _normalize_rows(embeddings[selected["position"].to_numpy(dtype=int)])
    labels = selected["trajectory_id"].astype(str).to_numpy()
    unique_labels = sorted(set(labels))
    centroids = []
    for label in unique_labels:
        centroid = vectors[labels == label].mean(axis=0, keepdims=True)
        centroids.append(_normalize_rows(centroid)[0])
    centroid_matrix = np.vstack(centroids)
    similarities = vectors @ centroid_matrix.T
    label_positions = {label: index for index, label in enumerate(unique_labels)}
    own_indices = np.asarray([label_positions[label] for label in labels], dtype=int)
    own = similarities[np.arange(len(similarities)), own_indices]

    if len(unique_labels) > 1:
        alternatives = similarities.copy()
        alternatives[np.arange(len(similarities)), own_indices] = -1.0
        margin = own - alternatives.max(axis=1)
        mean_margin: float | None = float(margin.mean())
    else:
        mean_margin = None
    return {
        "evaluated_documents": int(len(selected)),
        "cohesion": float(own.mean()),
        "margin": mean_margin,
    }


def stability_metrics(left: pd.DataFrame, right: pd.DataFrame) -> dict[str, float | int]:
    left_view = left[["id", "trajectory_id"]].copy()
    right_view = right[["id", "trajectory_id"]].copy()
    left_view["id"] = left_view["id"].astype(str)
    right_view["id"] = right_view["id"].astype(str)
    merged = left_view.merge(right_view, on="id", suffixes=("_left", "_right"))
    left_labels = merged["trajectory_id_left"].fillna("__ABSTAIN__").astype(str)
    right_labels = merged["trajectory_id_right"].fillna("__ABSTAIN__").astype(str)
    if merged.empty:
        return {"shared_ids": 0, "ari": 0.0, "nmi": 0.0}
    return {
        "shared_ids": int(len(merged)),
        "ari": float(adjusted_rand_score(left_labels, right_labels)),
        "nmi": float(normalized_mutual_info_score(left_labels, right_labels)),
    }


def external_partition_diagnostics(
    assignments: pd.DataFrame,
    reference: pd.DataFrame,
    reference_column: str = "family_topic",
) -> dict[str, float | int]:
    left = assignments[assignments["status"].eq("assigned")][["id", "trajectory_id"]].copy()
    right = reference[["id", reference_column]].copy()
    left["id"] = left["id"].astype(str)
    right["id"] = right["id"].astype(str)
    merged = left.merge(right, on="id")
    if merged.empty:
        return {
            "reference_evaluated": 0,
            "reference_weighted_purity": 0.0,
            "reference_ari": 0.0,
            "reference_nmi": 0.0,
        }
    table = pd.crosstab(merged["trajectory_id"], merged[reference_column])
    purity = float(table.max(axis=1).sum() / table.to_numpy().sum())
    return {
        "reference_evaluated": int(len(merged)),
        "reference_weighted_purity": purity,
        "reference_ari": float(adjusted_rand_score(merged["trajectory_id"], merged[reference_column])),
        "reference_nmi": float(normalized_mutual_info_score(merged["trajectory_id"], merged[reference_column])),
    }
