from pathlib import Path

import pandas as pd
import pytest

from ftd_core_v2_m1.trajectories import (
    M0_ALL_GENERATED,
    M1_RETAINED,
    discover_partition,
    discover_trajectories,
)
from shared.ftd_paths import FTDPaths


def _synthetic_links() -> list[dict]:
    return [
        {"source_id": "a", "target_id": "b", "score": 0.80},
        {"source_id": "b", "target_id": "c", "score": 0.79},
        {"source_id": "x", "target_id": "y", "score": 0.81},
        {"source_id": "a", "target_id": "x", "score": 0.59},
    ]


def test_m1_subthreshold_external_edge_does_not_deflate_margin():
    links = _synthetic_links()
    kwargs = {
        "ids": ["a", "b", "c", "x", "y"],
        "links": links,
        "mechanism": "louvain",
        "minimum_edge_score": 0.60,
        "min_support": 2,
        "min_margin": 0.30,
        "seed": 7,
    }
    m0 = discover_trajectories(**kwargs, margin_mode=M0_ALL_GENERATED).set_index("id")
    m1 = discover_trajectories(**kwargs, margin_mode=M1_RETAINED).set_index("id")

    assert m0.loc["a", "alternative_score"] == pytest.approx(0.59)
    assert m1.loc["a", "alternative_score"] == pytest.approx(0.0)
    assert m1.loc["a", "membership_score"] == pytest.approx(0.80)
    assert m1.loc["a", "margin"] == pytest.approx(0.80)
    assert m0.loc["a", "status"] == "abstain_low_margin"
    assert m1.loc["a", "status"] == "assigned"


def test_m1_excludes_subthreshold_internal_edge_from_membership():
    links = [
        {"source_id": "a", "target_id": "b", "score": 0.80},
        {"source_id": "a", "target_id": "c", "score": 0.59},
        {"source_id": "b", "target_id": "c", "score": 0.75},
    ]
    result = discover_trajectories(
        ids=["a", "b", "c"],
        links=links,
        mechanism="louvain",
        minimum_edge_score=0.60,
        min_support=2,
        min_margin=0.0,
        seed=7,
        margin_mode=M1_RETAINED,
    ).set_index("id")

    assert result.loc["c", "membership_score"] == pytest.approx(0.75)
    assert result.loc["c", "alternative_score"] == pytest.approx(0.0)
    assert result.loc["c", "margin"] == pytest.approx(0.75)


def test_louvain_partition_is_identical_between_modes_and_only_status_fields_change():
    kwargs = {
        "ids": ["a", "b", "c", "x", "y"],
        "links": _synthetic_links(),
        "mechanism": "louvain",
        "minimum_edge_score": 0.60,
        "seed": 7,
    }
    p0 = discover_partition(**kwargs, margin_mode=M0_ALL_GENERATED)
    p1 = discover_partition(**kwargs, margin_mode=M1_RETAINED)
    assert p0 == p1

    assignment_kwargs = {**kwargs, "min_support": 2, "min_margin": 0.30}
    m0 = discover_trajectories(**assignment_kwargs, margin_mode=M0_ALL_GENERATED)
    m1 = discover_trajectories(**assignment_kwargs, margin_mode=M1_RETAINED)
    merged = m0.merge(m1, on="id", suffixes=("_m0", "_m1"))
    assert (merged["support_m0"] == merged["support_m1"]).all()
    for row in merged.itertuples():
        if row.trajectory_id_m0 and row.trajectory_id_m1:
            assert row.trajectory_id_m0 == row.trajectory_id_m1


def test_components_behavior_is_independent_of_margin_mode():
    kwargs = {
        "ids": ["a", "b", "c", "x", "y"],
        "links": _synthetic_links(),
        "mechanism": "components",
        "minimum_edge_score": 0.60,
        "min_support": 2,
        "min_margin": 0.0,
        "seed": 7,
    }
    m0 = discover_trajectories(**kwargs, margin_mode=M0_ALL_GENERATED)
    m1 = discover_trajectories(**kwargs, margin_mode=M1_RETAINED)
    pd.testing.assert_frame_equal(m0, m1)


def test_m0_reproduces_frozen_v1_assignments():
    paths = FTDPaths.from_start(Path(__file__))
    v1 = paths.v1
    project = paths.project
    frozen = pd.read_csv(
        v1 / "outputs" / "selected" / "assignments.csv",
        dtype={"id": str, "trajectory_id": str},
    )
    corpus = pd.read_csv(
        project
        / "01_bases_de_datos"
        / "03_refiltro_api_qwen_y_base_actual"
        / "06_base_actual_fusionada_3742_incluidas.csv",
        dtype={"id": str},
        usecols=["id"],
    )
    links = pd.read_csv(
        v1 / "outputs" / "selected" / "links.csv",
        dtype={"source_id": str, "target_id": str},
    ).to_dict("records")
    actual = discover_trajectories(
        ids=corpus["id"].astype(str).tolist(),
        links=links,
        mechanism="louvain",
        minimum_edge_score=0.58,
        min_support=5,
        min_margin=0.02,
        seed=123,
        margin_mode=M0_ALL_GENERATED,
    )
    frozen = frozen.sort_values("id").reset_index(drop=True)
    actual = actual.sort_values("id").reset_index(drop=True)
    pd.testing.assert_frame_equal(actual, frozen, check_exact=False, rtol=1e-13, atol=1e-13)
