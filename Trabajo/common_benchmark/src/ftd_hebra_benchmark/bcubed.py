from __future__ import annotations

from collections import defaultdict
from typing import Any

import pandas as pd


class BcubedBlockedError(ValueError):
    """Raised when exhaustive document-level process gold is unavailable."""


def _scores(
    document_ids: list[str],
    predicted: dict[str, str],
    gold: dict[str, str],
) -> dict[str, float | None]:
    if not document_ids:
        return {"precision": None, "recall": None, "f1": None}
    predicted_members: dict[str, set[str]] = defaultdict(set)
    gold_members: dict[str, set[str]] = defaultdict(set)
    for document_id in document_ids:
        predicted_members[predicted[document_id]].add(document_id)
        gold_members[gold[document_id]].add(document_id)
    precisions: list[float] = []
    recalls: list[float] = []
    for document_id in document_ids:
        predicted_cluster = predicted_members[predicted[document_id]]
        gold_cluster = gold_members[gold[document_id]]
        overlap = len(predicted_cluster & gold_cluster)
        precisions.append(overlap / len(predicted_cluster))
        recalls.append(overlap / len(gold_cluster))
    precision = sum(precisions) / len(precisions)
    recall = sum(recalls) / len(recalls)
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else None
    return {"precision": precision, "recall": recall, "f1": f1}


def bcubed_metrics(
    assignments: pd.DataFrame,
    gold_payload: dict[str, Any],
) -> dict[str, Any]:
    if gold_payload.get("scope") != "exhaustive_documents":
        raise BcubedBlockedError(
            "blocked_missing_exhaustive_gold_process_id: pairwise gold cannot "
            "be converted by transitive closure"
        )
    documents = gold_payload.get("documents")
    if not isinstance(documents, list):
        raise BcubedBlockedError("exhaustive document gold must be a list")
    gold_by_id: dict[str, str] = {}
    for row in documents:
        document_id = str(row.get("document_id", "")).strip()
        process_id = str(row.get("gold_process_id", "")).strip()
        if not document_id or not process_id or document_id in gold_by_id:
            raise BcubedBlockedError(
                "exhaustive gold requires one gold_process_id per document"
            )
        gold_by_id[document_id] = process_id

    evaluated_ids = assignments["document_id"].astype(str).tolist()
    if set(evaluated_ids) != set(gold_by_id) or len(evaluated_ids) != len(
        set(evaluated_ids)
    ):
        raise BcubedBlockedError(
            "exhaustive gold must cover every evaluated document exactly once"
        )

    predicted: dict[str, str] = {}
    assigned_ids: list[str] = []
    for _, row in assignments.iterrows():
        document_id = str(row["document_id"])
        assigned = (
            row["assignment_status"] == "assigned"
            and pd.notna(row["strict_unit_id"])
        )
        if assigned:
            predicted[document_id] = str(row["strict_unit_id"])
            assigned_ids.append(document_id)
        else:
            predicted[document_id] = f"__UNASSIGNED_SINGLETON__::{document_id}"

    return {
        "bcubed_status": "available",
        "documents": len(evaluated_ids),
        "end_to_end": _scores(evaluated_ids, predicted, gold_by_id),
        "conditional_assigned": _scores(assigned_ids, predicted, gold_by_id),
    }

