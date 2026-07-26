from __future__ import annotations

from ftd_core.trajectories import discover_trajectories, finalize_assignments, perturb_links


def _edge(left: str, right: str, score: float):
    return {"source_id": left, "target_id": right, "score": score}


def test_components_prune_weak_bridges_and_abstain_singletons():
    assignments = discover_trajectories(
        ids=["a", "b", "c"],
        links=[_edge("a", "b", 0.90), _edge("b", "c", 0.20)],
        mechanism="components",
        minimum_edge_score=0.50,
        min_support=2,
        min_margin=0.0,
        seed=42,
    ).set_index("id")

    assert assignments.loc["a", "trajectory_id"] == assignments.loc["b", "trajectory_id"]
    assert assignments.loc["c", "status"] == "abstain_low_support"


def test_components_labels_are_canonical_and_deterministic():
    kwargs = {
        "ids": ["d", "c", "b", "a"],
        "links": [_edge("a", "b", 0.9), _edge("c", "d", 0.9)],
        "mechanism": "components",
        "minimum_edge_score": 0.5,
        "min_support": 2,
        "min_margin": 0.0,
        "seed": 42,
    }

    first = discover_trajectories(**kwargs).sort_values("id").reset_index(drop=True)
    second = discover_trajectories(**kwargs).sort_values("id").reset_index(drop=True)

    assert first.equals(second)
    assert first.set_index("id").loc["a", "trajectory_id"] == "T0001"
    assert first.set_index("id").loc["c", "trajectory_id"] == "T0002"


def test_louvain_is_seeded_and_returns_all_ids():
    assignments = discover_trajectories(
        ids=["a", "b", "c", "d"],
        links=[
            _edge("a", "b", 0.9),
            _edge("c", "d", 0.9),
            _edge("b", "c", 0.1),
        ],
        mechanism="louvain",
        minimum_edge_score=0.05,
        min_support=2,
        min_margin=0.0,
        seed=7,
    )

    assert assignments["id"].tolist() == ["a", "b", "c", "d"]
    assert assignments["trajectory_id"].nunique() == 2


def test_finalize_assignments_abstains_low_margin_membership():
    assignments = finalize_assignments(
        ids=["a", "b", "c", "d"],
        communities=[{"a", "b"}, {"c", "d"}],
        links=[
            _edge("a", "b", 0.80),
            _edge("c", "d", 0.80),
            _edge("a", "c", 0.79),
        ],
        min_support=2,
        min_margin=0.05,
    ).set_index("id")

    assert assignments.loc["a", "status"] == "abstain_low_margin"
    assert assignments.loc["b", "status"] == "assigned"
    assert assignments.loc["a", "margin"] < 0.05


def test_perturb_links_drops_a_reproducible_fraction():
    links = [_edge(str(index), str(index + 1), 0.8) for index in range(100)]

    first = perturb_links(links, drop_fraction=0.10, seed=42)
    second = perturb_links(links, drop_fraction=0.10, seed=42)
    third = perturb_links(links, drop_fraction=0.10, seed=123)

    assert len(first) == 90
    assert first == second
    assert first != third
