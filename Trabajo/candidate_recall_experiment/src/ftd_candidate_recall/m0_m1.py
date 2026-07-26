from __future__ import annotations

import math
from collections import Counter

import pandas as pd


def wilson_interval(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if total <= 0:
        return float("nan"), float("nan")
    proportion = successes / total
    denominator = 1.0 + z * z / total
    center = (proportion + z * z / (2.0 * total)) / denominator
    spread = (
        z
        * math.sqrt(
            proportion * (1.0 - proportion) / total
            + z * z / (4.0 * total * total)
        )
        / denominator
    )
    return center - spread, center + spread


def agreement_metrics(gpt: dict, claude: dict) -> dict[str, float | int]:
    left = {str(row["case_id"]): str(row["decision"]) for row in gpt["cases"]}
    right = {str(row["case_id"]): str(row["decision"]) for row in claude["cases"]}
    if set(left) != set(right):
        raise ValueError("adjudicator case IDs do not align")
    ids = sorted(left)
    observed = sum(left[item] == right[item] for item in ids) / len(ids)
    left_counts = Counter(left.values())
    right_counts = Counter(right.values())
    expected = sum(
        (left_counts[label] / len(ids)) * (right_counts[label] / len(ids))
        for label in set(left_counts) | set(right_counts)
    )
    kappa = 1.0 if expected == 1.0 and observed == 1.0 else (observed - expected) / (1.0 - expected)
    return {
        "cases": len(ids),
        "agreements": int(observed * len(ids)),
        "agreement": observed,
        "cohen_kappa": kappa,
    }


def integrate_cases(
    key: dict,
    decisions: dict,
    audit: pd.DataFrame,
    assignments: pd.DataFrame,
) -> tuple[pd.DataFrame, dict]:
    key_frame = pd.DataFrame(key["cases"]).astype({"case_id": str, "document_id": str})
    decisions_frame = pd.DataFrame(decisions["cases"])[["case_id", "decision"]].astype(
        {"case_id": str}
    )
    audit_frame = audit.copy()
    audit_frame["document_id"] = audit_frame["document_id"].astype(str)
    assignment_frame = assignments[["id", "support"]].copy()
    assignment_frame["id"] = assignment_frame["id"].astype(str)
    assignment_frame = assignment_frame.rename(
        columns={"id": "document_id", "support": "community_size"}
    )
    frame = (
        key_frame.merge(decisions_frame, on="case_id", validate="one_to_one")
        .merge(audit_frame, on="document_id", validate="one_to_one")
        .merge(assignment_frame, on="document_id", validate="one_to_one")
    )
    if not frame["candidate_community"].eq(frame["louvain_community"]).all():
        raise ValueError("sealed key and audit community mismatch")
    frame["m1_correct"] = frame["decision"].eq("asignacion_correcta")
    correct = int(frame["m1_correct"].sum())
    total = len(frame)
    errors = total - correct
    low, high = wilson_interval(correct, total)
    summary = {
        "changed_documents": total,
        "correct_assignments": correct,
        "errors_introduced": errors,
        "incremental_precision": correct / total,
        "incremental_precision_wilson_95": [low, high],
        "coverage_gained_documents": total,
        "net_correct_decision_change": correct - errors,
    }
    return frame, summary


def summarize_stratum(frame: pd.DataFrame, column: str) -> list[dict]:
    rows: list[dict] = []
    for value, group in frame.groupby(column, dropna=False, observed=True):
        correct = int(group["m1_correct"].sum())
        total = len(group)
        low, high = wilson_interval(correct, total)
        rows.append(
            {
                "stratum": None if pd.isna(value) else str(value),
                "documents": total,
                "correct": correct,
                "incorrect": total - correct,
                "incremental_precision": correct / total,
                "wilson_95": [low, high],
            }
        )
    return rows

