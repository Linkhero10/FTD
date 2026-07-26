from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
from shared.ftd_paths import FTDPaths


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
PATHS = FTDPaths.from_start(ROOT)


def read_json(name: str) -> dict:
    return json.loads((ARTIFACTS / name).read_text(encoding="utf-8"))


def test_gold_was_locked_before_ranking_without_adjudication_filtering():
    lock = read_json("CANDIDATE_RECALL_GOLD_LOCK_2026_07_22.json")
    contract = lock["selection_contract"]
    assert contract["rankings_executed_before_universe_lock"] is False
    assert contract["ftd_knn_rankings_used_for_pair_selection"] is False
    assert contract["all_blind_pairs_included_without_label_filtering"] is True
    assert contract["hebra_disagreements_forced_to_consensus"] is False


def test_k48_reproduces_frozen_baseline_and_k_is_only_knn_change():
    funnel = read_json("K48_K96_K192_FAILURE_FUNNEL_2026_07_22.json")
    assert funnel["baseline_reproduction"]["links_reproduced"] is True
    assert funnel["baseline_reproduction"]["assignments_reproduced"] is True
    configs = {
        name: funnel["conditions"][name]["configuration"]
        for name in ("K48", "K96", "K192")
    }
    base = configs["K48"]
    for name in ("K96", "K192"):
        differing = {key for key in base if base[key] != configs[name][key]}
        assert differing == {"nearest_neighbors"}


def test_reference_union_is_a_superset_and_does_not_delete_knn_candidates():
    result = read_json("K48_REFERENCE_UNION_RESULTS_2026_07_22.json")
    assert result["knn_candidates_removed"] == 0
    assert result["union_candidates"] >= result["knn_k48_candidates"]
    assert result["reference_only_candidates"] > 0


def test_every_failed_strict_positive_has_one_causal_stage():
    frame = pd.read_csv(
        ARTIFACTS / "K48_K96_K192_RECALL_RESULTS_2026_07_22.csv",
        dtype={"doc_a_id": str, "doc_b_id": str},
    )
    strict = frame[frame["evaluation_class"].eq("positivo_estricto")]
    failed = strict[~strict["end_to_end_success"].astype(bool)]
    assert failed["failure_stage"].notna().all()
    allowed = {
        "missing_knn_candidate",
        "outside_time_window",
        "below_edge_threshold",
        "different_partition",
        "low_support",
        "low_margin",
        "other",
    }
    assert set(failed["failure_stage"]) <= allowed
    assert len(frame) == 159 * 4
    assert frame.groupby("condition")["pair_id"].nunique().eq(159).all()


def test_fixed_seed_core_metrics_have_expected_reproducible_values():
    funnel = read_json("K48_K96_K192_FAILURE_FUNNEL_2026_07_22.json")
    expected = {
        "K48": (137609, 48077, 17017, 2241),
        "K96": (268919, 69251, 21795, 2279),
        "K192": (520873, 82843, 24938, 2320),
        "K48_REFERENCE_UNION": (145338, 49011, 17498, 2273),
    }
    for name, values in expected.items():
        metrics = funnel["conditions"][name]["metrics"]
        assert (
            metrics["candidate_pairs"],
            metrics["generated_links"],
            metrics["retained_edges"],
            metrics["assigned"],
        ) == values


def test_experiment_lock_preserves_original_layers():
    lock = read_json("FTD_CANDIDATE_RECALL_EXPERIMENT_LOCK_2026_07_22.json")
    assert lock["v1_code_modified"] is False
    assert lock["m0_m1_artifacts_modified"] is False
    assert lock["original_artifacts_overwritten"] is False
    assert lock["empirical_superiority_claimed"] is False
    assert lock["production_version_claimed"] is False
    for key in ("manifest", "report", "results_csv", "failure_funnel", "reference_union"):
        path = PATHS.resolve_historical_path(Path(lock[key]["path"]))
        assert hashlib.sha256(path.read_bytes()).hexdigest() == lock[key]["sha256"]
