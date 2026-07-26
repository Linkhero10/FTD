from __future__ import annotations


def classify_failure_stage(
    *,
    candidate: bool,
    outside_window: bool,
    retained_edge: bool = False,
    same_partition: bool = False,
    state_a: str | None = None,
    state_b: str | None = None,
) -> str | None:
    if not candidate:
        return "missing_knn_candidate"
    if outside_window:
        return "outside_time_window"
    if not retained_edge:
        return "below_edge_threshold"
    if not same_partition:
        return "different_partition"
    states = {state_a, state_b}
    if "abstain_low_support" in states:
        return "low_support"
    if "abstain_low_margin" in states:
        return "low_margin"
    if state_a == "assigned" and state_b == "assigned":
        return None
    return "other"

