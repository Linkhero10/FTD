from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

import networkx as nx
import numpy as np
import pandas as pd

M0_ALL_GENERATED = "m0_all_generated"
M1_RETAINED = "m1_retained"
MARGIN_MODES = {M0_ALL_GENERATED, M1_RETAINED}


def _canonical_communities(communities: Iterable[set[str]]) -> list[set[str]]:
    cleaned = [set(map(str, community)) for community in communities if community]
    return sorted(cleaned, key=lambda group: (min(group), len(group), sorted(group)))


def perturb_links(
    links: list[dict],
    *,
    drop_fraction: float,
    seed: int,
) -> list[dict]:
    if not 0.0 <= drop_fraction < 1.0:
        raise ValueError("drop_fraction must be in [0, 1)")
    keep_count = int(round(len(links) * (1.0 - drop_fraction)))
    if keep_count == len(links):
        return list(links)
    generator = np.random.default_rng(seed)
    keep = set(generator.choice(len(links), size=keep_count, replace=False).tolist())
    return [link for index, link in enumerate(links) if index in keep]


def finalize_assignments(
    *,
    ids: list[str],
    communities: list[set[str]],
    links: list[dict],
    min_support: int,
    min_margin: float,
) -> pd.DataFrame:
    canonical = _canonical_communities(communities)
    community_by_id: dict[str, int] = {}
    for community_index, community in enumerate(canonical):
        for item in community:
            community_by_id[item] = community_index

    incident: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for link in links:
        left = str(link["source_id"])
        right = str(link["target_id"])
        score = float(link["score"])
        incident[left].append((right, score))
        incident[right].append((left, score))

    rows: list[dict] = []
    for item in sorted(map(str, ids)):
        community_index = community_by_id.get(item)
        community = canonical[community_index] if community_index is not None else {item}
        support = len(community)
        own_scores: list[float] = []
        alternative_scores: list[float] = []
        for neighbor, score in incident.get(item, []):
            if neighbor in community:
                own_scores.append(score)
            else:
                alternative_scores.append(score)
        membership_score = max(own_scores, default=0.0)
        alternative_score = max(alternative_scores, default=0.0)
        margin = membership_score - alternative_score

        if support < min_support:
            status = "abstain_low_support"
            trajectory_id = None
        elif margin < min_margin:
            status = "abstain_low_margin"
            trajectory_id = None
        else:
            status = "assigned"
            trajectory_id = f"T{community_index + 1:04d}"
        rows.append(
            {
                "id": item,
                "trajectory_id": trajectory_id,
                "status": status,
                "support": support,
                "membership_score": membership_score,
                "alternative_score": alternative_score,
                "margin": margin,
            }
        )
    return pd.DataFrame(rows)


def _graph_and_communities(
    *,
    ids: list[str],
    links: list[dict],
    mechanism: str,
    minimum_edge_score: float,
    seed: int,
) -> tuple[list[set[str]], list[dict]]:
    graph = nx.Graph()
    graph.add_nodes_from(map(str, ids))
    retained_links: list[dict] = []
    for link in links:
        if float(link["score"]) < minimum_edge_score:
            continue
        left = str(link["source_id"])
        right = str(link["target_id"])
        score = float(link["score"])
        if graph.has_edge(left, right):
            if score <= float(graph[left][right]["weight"]):
                continue
        graph.add_edge(left, right, weight=score)
        retained_links.append({"source_id": left, "target_id": right, "score": score})

    if mechanism == "components":
        communities = [set(group) for group in nx.connected_components(graph)]
    elif mechanism == "louvain":
        communities = [
            set(group)
            for group in nx.community.louvain_communities(
                graph,
                weight="weight",
                seed=seed,
            )
        ]
    else:
        raise ValueError(f"unknown trajectory mechanism: {mechanism}")
    return communities, retained_links


def discover_partition(
    *,
    ids: list[str],
    links: list[dict],
    mechanism: str,
    minimum_edge_score: float,
    seed: int,
    margin_mode: str,
) -> dict[str, str]:
    if margin_mode not in MARGIN_MODES:
        raise ValueError(f"unknown margin mode: {margin_mode}")
    communities, _ = _graph_and_communities(
        ids=ids,
        links=links,
        mechanism=mechanism,
        minimum_edge_score=minimum_edge_score,
        seed=seed,
    )
    return {
        item: f"T{index + 1:04d}"
        for index, community in enumerate(_canonical_communities(communities))
        for item in community
    }


def discover_trajectories(
    *,
    ids: list[str],
    links: list[dict],
    mechanism: str,
    minimum_edge_score: float,
    min_support: int,
    min_margin: float,
    seed: int,
    margin_mode: str,
) -> pd.DataFrame:
    if margin_mode not in MARGIN_MODES:
        raise ValueError(f"unknown margin mode: {margin_mode}")
    communities, retained_links = _graph_and_communities(
        ids=ids,
        links=links,
        mechanism=mechanism,
        minimum_edge_score=minimum_edge_score,
        seed=seed,
    )
    if mechanism == "components" or margin_mode == M1_RETAINED:
        assignment_links = retained_links
    else:
        assignment_links = links
    return finalize_assignments(
        ids=list(map(str, ids)),
        communities=communities,
        links=assignment_links,
        min_support=min_support,
        min_margin=min_margin,
    )
