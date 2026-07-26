from __future__ import annotations

from typing import Any

import pandas as pd


STRICT_POSITIVE = "mismo_proceso_especifico"
INDETERMINATE = "indeterminado"


def _assignment_lookup(assignments: pd.DataFrame) -> dict[str, dict[str, Any]]:
    required = {
        "document_id",
        "strict_unit_id",
        "assignment_status",
        "abstention_reason",
    }
    missing = sorted(required - set(assignments.columns))
    if missing:
        raise ValueError("assignment table missing columns: " + ", ".join(missing))
    if assignments["document_id"].astype(str).duplicated().any():
        raise ValueError("assignment table contains duplicate document_id values")
    return {
        str(row["document_id"]): row.to_dict()
        for _, row in assignments.iterrows()
    }


def build_pair_audit(
    gold_pairs: pd.DataFrame,
    assignments: pd.DataFrame,
    *,
    system_name: str,
) -> pd.DataFrame:
    required = {"case_id", "document_id_a", "document_id_b", "label"}
    missing = sorted(required - set(gold_pairs.columns))
    if missing:
        raise ValueError("gold pair table missing columns: " + ", ".join(missing))
    lookup = _assignment_lookup(assignments)
    rows: list[dict[str, Any]] = []
    for _, pair in gold_pairs.iterrows():
        left_id = str(pair["document_id_a"])
        right_id = str(pair["document_id_b"])
        missing_ids = [item for item in (left_id, right_id) if item not in lookup]
        if missing_ids:
            raise ValueError(
                f"{system_name} assignments missing gold document IDs: {missing_ids}"
            )
        left = lookup[left_id]
        right = lookup[right_id]
        assigned_a = (
            left["assignment_status"] == "assigned"
            and pd.notna(left["strict_unit_id"])
        )
        assigned_b = (
            right["assignment_status"] == "assigned"
            and pd.notna(right["strict_unit_id"])
        )
        predicted_same = bool(
            assigned_a
            and assigned_b
            and str(left["strict_unit_id"]) == str(right["strict_unit_id"])
        )
        rows.append(
            {
                "case_id": str(pair["case_id"]),
                "document_id_a": left_id,
                "document_id_b": right_id,
                "label": str(pair["label"]),
                "system": system_name,
                "unit_a": left["strict_unit_id"],
                "unit_b": right["strict_unit_id"],
                "assigned_a": bool(assigned_a),
                "assigned_b": bool(assigned_b),
                "abstention_reason_a": left["abstention_reason"],
                "abstention_reason_b": right["abstention_reason"],
                "predicted_same": predicted_same,
            }
        )
    return pd.DataFrame(rows)


def _safe_ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def _confusion(frame: pd.DataFrame) -> dict[str, Any]:
    positive = frame["label"].eq(STRICT_POSITIVE)
    predicted = frame["predicted_same"].astype(bool)
    tp = int((positive & predicted).sum())
    fp = int((~positive & predicted).sum())
    fn = int((positive & ~predicted).sum())
    tn = int((~positive & ~predicted).sum())
    precision = _safe_ratio(tp, tp + fp)
    if precision is None and tp + fn:
        precision = 0.0
    recall = _safe_ratio(tp, tp + fn)
    if precision is None or recall is None:
        f1 = None
    elif precision + recall:
        f1 = 2 * precision * recall / (precision + recall)
    else:
        f1 = 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "denominator": int(len(frame)),
    }


def pairwise_metrics(audit: pd.DataFrame) -> dict[str, Any]:
    determinate = audit[audit["label"].ne(INDETERMINATE)].copy()
    indeterminate_count = int(audit["label"].eq(INDETERMINATE).sum())
    primary = _confusion(determinate)
    primary["excluded_indeterminate"] = indeterminate_count

    jointly_assigned = determinate[
        determinate["assigned_a"].astype(bool)
        & determinate["assigned_b"].astype(bool)
    ]
    conditional = _confusion(jointly_assigned)
    conditional["excluded_not_jointly_assigned"] = int(
        len(determinate) - len(jointly_assigned)
    )

    sensitivity_denominator = len(determinate) + indeterminate_count
    correct = primary["tp"] + primary["tn"]
    errors = primary["fp"] + primary["fn"] + indeterminate_count
    sensitivity = {
        "correct": correct,
        "errors": errors,
        "denominator": sensitivity_denominator,
        "accuracy": _safe_ratio(correct, sensitivity_denominator),
        "indeterminate_counted_as_error": indeterminate_count,
    }
    return {
        "primary": primary,
        "conditional_joint_assignment": conditional,
        "sensitivity_indeterminate_as_error": sensitivity,
    }
