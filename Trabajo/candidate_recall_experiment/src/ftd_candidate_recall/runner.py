from __future__ import annotations

import json
import time
import tracemalloc
from collections import defaultdict
from dataclasses import dataclass

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

from ftd_core.links import LinkConfig, evaluate_link
from ftd_core.metrics import (
    external_partition_diagnostics,
    stability_metrics,
    summarize_assignments,
)
from ftd_core.trajectories import discover_trajectories

from .metrics import classify_failure_stage


def _canonical_communities(groups: list[set[str]]) -> list[set[str]]:
    return sorted(groups, key=lambda group: (min(group), len(group), sorted(group)))


def partition_from_links(
    ids: list[str],
    links: list[dict],
    *,
    minimum_edge_score: float,
    seed: int,
) -> dict[str, str]:
    graph = nx.Graph()
    graph.add_nodes_from(map(str, ids))
    for link in links:
        score = float(link["score"])
        if score < minimum_edge_score:
            continue
        left = str(link["source_id"])
        right = str(link["target_id"])
        if graph.has_edge(left, right) and score <= float(graph[left][right]["weight"]):
            continue
        graph.add_edge(left, right, weight=score)
    groups = _canonical_communities(
        [set(group) for group in nx.community.louvain_communities(
            graph, weight="weight", seed=seed
        )]
    )
    return {
        item: f"T{index + 1:04d}"
        for index, group in enumerate(groups)
        for item in group
    }


def parse_signature_sets(signatures: pd.DataFrame) -> tuple[list[set[str]], ...]:
    columns = ("named_phrases", "places", "salient_terms")
    parsed: list[list[set[str]]] = []
    for column in columns:
        parsed.append(
            [
                set(json.loads(value)) if isinstance(value, str) and value else set()
                for value in signatures[column]
            ]
        )
    return tuple(parsed)


def link_config(config: dict) -> LinkConfig:
    weights = config["weights"]
    return LinkConfig(
        max_gap_days=int(config["max_gap_days"]),
        strict_semantic=float(config["strict_semantic"]),
        moderate_semantic=float(config["moderate_semantic"]),
        minimum_score=float(config["minimum_score"]),
        semantic_weight=float(weights["semantic"]),
        named_weight=float(weights["named"]),
        place_weight=float(weights["place"]),
        lexical_weight=float(weights["lexical"]),
        time_weight=float(weights["time"]),
    )


def normalize_embeddings(embeddings: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    return embeddings / np.maximum(norms, 1e-12)


def evaluate_candidate_pairs(
    *,
    pairs: set[tuple[int, int]],
    ids: list[str],
    dates: pd.Series,
    embeddings_normalized: np.ndarray,
    signatures: pd.DataFrame,
    config: dict,
    similarity_overrides: dict[tuple[int, int], float] | None = None,
) -> list[dict]:
    named, places, lexical = parse_signature_sets(signatures)
    enabled = set(config.get("channels", ["named", "places", "lexical"]))
    link_parameters = link_config(config)
    links: list[dict] = []
    for left, right in sorted(pairs):
        if pd.isna(dates.iloc[left]) or pd.isna(dates.iloc[right]):
            continue
        if dates.iloc[left] <= dates.iloc[right]:
            source, target = left, right
        else:
            source, target = right, left
        similarity = (
            float(similarity_overrides[(left, right)])
            if similarity_overrides is not None
            and (left, right) in similarity_overrides
            else float(embeddings_normalized[left] @ embeddings_normalized[right])
        )
        link = evaluate_link(
            source_id=ids[source],
            target_id=ids[target],
            source_date=dates.iloc[source],
            target_date=dates.iloc[target],
            semantic_similarity=similarity,
            source_named=named[source] if "named" in enabled else set(),
            target_named=named[target] if "named" in enabled else set(),
            source_places=places[source] if "places" in enabled else set(),
            target_places=places[target] if "places" in enabled else set(),
            source_lexical=lexical[source] if "lexical" in enabled else set(),
            target_lexical=lexical[target] if "lexical" in enabled else set(),
            config=link_parameters,
        )
        if link is not None:
            links.append(link)
    return sorted(
        links,
        key=lambda row: (-float(row["score"]), str(row["source_id"]), str(row["target_id"])),
    )


def exact_gold_pair_ranks(
    gold_pairs: list[dict],
    *,
    ids: list[str],
    embeddings_normalized: np.ndarray,
) -> dict[str, dict]:
    positions = {item: index for index, item in enumerate(ids)}
    needed = sorted(
        {
            positions[str(row[column])]
            for row in gold_pairs
            for column in ("doc_a_id", "doc_b_id")
        }
    )
    similarity_rows = embeddings_normalized[needed] @ embeddings_normalized.T
    by_source = {position: similarity_rows[index] for index, position in enumerate(needed)}
    result: dict[str, dict] = {}
    for row in gold_pairs:
        left = positions[str(row["doc_a_id"])]
        right = positions[str(row["doc_b_id"])]
        similarity = float(embeddings_normalized[left] @ embeddings_normalized[right])
        rank_left = 1 + int(np.count_nonzero(by_source[left] > similarity + 1e-8)) - 1
        rank_right = 1 + int(np.count_nonzero(by_source[right] > similarity + 1e-8)) - 1
        result[str(row["pair_id"])] = {
            "left_pos": left,
            "right_pos": right,
            "rank_a_to_b": max(1, rank_left),
            "rank_b_to_a": max(1, rank_right),
            "min_rank": max(1, min(rank_left, rank_right)),
            "semantic_similarity": similarity,
        }
    return result


def _unordered_link_lookup(links: list[dict]) -> dict[frozenset[str], dict]:
    result: dict[frozenset[str], dict] = {}
    for link in links:
        key = frozenset((str(link["source_id"]), str(link["target_id"])))
        if key not in result or float(link["score"]) > float(result[key]["score"]):
            result[key] = link
    return result


def gold_results_for_condition(
    *,
    condition: str,
    gold_pairs: list[dict],
    exact_ranks: dict[str, dict],
    candidate_pairs: set[tuple[int, int]],
    reference_pairs: set[tuple[int, int]],
    links: list[dict],
    assignments: pd.DataFrame,
    partition: dict[str, str],
    dates: pd.Series,
    config: dict,
) -> list[dict]:
    links_by_pair = _unordered_link_lookup(links)
    assignment_by_id = assignments.set_index("id").to_dict("index")
    minimum_edge_score = float(config["minimum_edge_score"])
    rows: list[dict] = []
    for gold in gold_pairs:
        pair_id = str(gold["pair_id"])
        rank = exact_ranks[pair_id]
        position_pair = tuple(sorted((rank["left_pos"], rank["right_pos"])))
        candidate = position_pair in candidate_pairs
        via_reference = position_pair in reference_pairs
        left_id = str(gold["doc_a_id"])
        right_id = str(gold["doc_b_id"])
        left_date = dates.iloc[rank["left_pos"]]
        right_date = dates.iloc[rank["right_pos"]]
        if pd.isna(left_date) or pd.isna(right_date):
            gap_days = None
            outside_window = True
        else:
            gap_days = abs(int((right_date - left_date).total_seconds() // 86400))
            outside_window = gap_days > int(config["max_gap_days"])
        link = links_by_pair.get(frozenset((left_id, right_id)))
        retained = link is not None and float(link["score"]) >= minimum_edge_score
        same_partition = partition.get(left_id) == partition.get(right_id)
        state_a = assignment_by_id[left_id]["status"]
        state_b = assignment_by_id[right_id]["status"]
        failure = classify_failure_stage(
            candidate=candidate,
            outside_window=outside_window,
            retained_edge=retained,
            same_partition=same_partition,
            state_a=state_a,
            state_b=state_b,
        )
        if rank["rank_a_to_b"] <= int(config["nearest_neighbors"]) and rank[
            "rank_b_to_a"
        ] <= int(config["nearest_neighbors"]):
            direction = "both"
        elif rank["rank_a_to_b"] <= int(config["nearest_neighbors"]):
            direction = "a_to_b"
        elif rank["rank_b_to_a"] <= int(config["nearest_neighbors"]):
            direction = "b_to_a"
        elif via_reference:
            direction = "referent_only"
        else:
            direction = "none"
        rows.append(
            {
                "condition": condition,
                "pair_id": pair_id,
                "source_sample": gold["source_sample"],
                "evaluation_class": gold["evaluation_class"],
                "doc_a_id": left_id,
                "doc_b_id": right_id,
                "candidate": candidate,
                "rank_a_to_b": rank["rank_a_to_b"],
                "rank_b_to_a": rank["rank_b_to_a"],
                "minimum_k_needed": rank["min_rank"],
                "semantic_similarity": rank["semantic_similarity"],
                "gap_days": gap_days,
                "recovery_direction": direction,
                "via_reference": via_reference,
                "outside_time_window": outside_window,
                "post_scoring_link": link is not None,
                "link_score": None if link is None else float(link["score"]),
                "retained_edge": retained,
                "same_community": same_partition,
                "state_a": state_a,
                "state_b": state_b,
                "both_assigned": state_a == "assigned" and state_b == "assigned",
                "end_to_end_success": failure is None,
                "failure_stage": failure,
            }
        )
    return rows


def condition_quality_metrics(
    *,
    gold_rows: list[dict],
    assignments: pd.DataFrame,
    partition: dict[str, str],
    links: list[dict],
    candidates: set[tuple[int, int]],
    reference: pd.DataFrame,
    documents: int,
) -> dict:
    frame = pd.DataFrame(gold_rows)
    result = summarize_assignments(assignments)
    result.update(
        {
            "candidate_pairs": len(candidates),
            "candidates_per_document": 2.0 * len(candidates) / documents,
            "generated_links": len(links),
            "retained_edges": sum(float(link["score"]) >= 0.58 for link in links),
            "communities": len(set(partition.values())),
        }
    )
    for label, prefix in (
        ("positivo_estricto", "strict"),
        ("positivo_macroprocesual", "macro"),
        ("negativo_dificil", "hard_negative"),
    ):
        subset = frame[frame["evaluation_class"].eq(label)]
        denominator = len(subset)
        result[f"{prefix}_pairs"] = denominator
        for column in (
            "candidate",
            "post_scoring_link",
            "retained_edge",
            "same_community",
            "end_to_end_success",
        ):
            result[f"{prefix}_{column}_rate"] = (
                float(subset[column].mean()) if denominator else None
            )
    result.update(external_partition_diagnostics(assignments, reference))
    return result


def partition_stability(
    baseline: dict[str, str],
    alternative: dict[str, str],
) -> dict[str, float | int]:
    ids = sorted(set(baseline) & set(alternative))
    left = [baseline[item] for item in ids]
    right = [alternative[item] for item in ids]
    return {
        "shared_ids": len(ids),
        "partition_ari": float(adjusted_rand_score(left, right)),
        "same_label_proportion_not_permutation_invariant": float(
            np.mean(np.asarray(left) == np.asarray(right))
        ),
    }


@dataclass
class ConditionRun:
    name: str
    config: dict
    candidates: set[tuple[int, int]]
    links: list[dict]
    assignments: pd.DataFrame
    partition: dict[str, str]
    gold_rows: list[dict]
    metrics: dict


def run_condition(
    *,
    name: str,
    config: dict,
    candidates: set[tuple[int, int]],
    reference_pairs: set[tuple[int, int]],
    ids: list[str],
    dates: pd.Series,
    embeddings_normalized: np.ndarray,
    signatures: pd.DataFrame,
    gold_pairs: list[dict],
    exact_ranks: dict[str, dict],
    families: pd.DataFrame,
    similarity_overrides: dict[tuple[int, int], float] | None = None,
) -> ConditionRun:
    tracemalloc.start()
    started = time.perf_counter()
    links = evaluate_candidate_pairs(
        pairs=candidates,
        ids=ids,
        dates=dates,
        embeddings_normalized=embeddings_normalized,
        signatures=signatures,
        config=config,
        similarity_overrides=similarity_overrides,
    )
    partition = partition_from_links(
        ids,
        links,
        minimum_edge_score=float(config["minimum_edge_score"]),
        seed=int(config["seed"]),
    )
    assignments = discover_trajectories(
        ids=ids,
        links=links,
        mechanism=str(config["mechanism"]),
        minimum_edge_score=float(config["minimum_edge_score"]),
        min_support=int(config["min_support"]),
        min_margin=float(config["min_margin"]),
        seed=int(config["seed"]),
    )
    gold_rows = gold_results_for_condition(
        condition=name,
        gold_pairs=gold_pairs,
        exact_ranks=exact_ranks,
        candidate_pairs=candidates,
        reference_pairs=reference_pairs,
        links=links,
        assignments=assignments,
        partition=partition,
        dates=dates,
        config=config,
    )
    elapsed = time.perf_counter() - started
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    metrics = condition_quality_metrics(
        gold_rows=gold_rows,
        assignments=assignments,
        partition=partition,
        links=links,
        candidates=candidates,
        reference=families,
        documents=len(ids),
    )
    metrics["runtime_seconds"] = elapsed
    metrics["python_peak_memory_bytes"] = int(peak)
    return ConditionRun(
        name=name,
        config=config,
        candidates=candidates,
        links=links,
        assignments=assignments,
        partition=partition,
        gold_rows=gold_rows,
        metrics=metrics,
    )


def seed_stability(
    run: ConditionRun,
    *,
    ids: list[str],
    seeds: tuple[int, ...] = (42, 123, 2024),
) -> list[dict]:
    rows: list[dict] = []
    baseline_assignments = run.assignments
    baseline_partition = run.partition
    for seed in seeds:
        partition = partition_from_links(
            ids,
            run.links,
            minimum_edge_score=float(run.config["minimum_edge_score"]),
            seed=seed,
        )
        assignments = discover_trajectories(
            ids=ids,
            links=run.links,
            mechanism=str(run.config["mechanism"]),
            minimum_edge_score=float(run.config["minimum_edge_score"]),
            min_support=int(run.config["min_support"]),
            min_margin=float(run.config["min_margin"]),
            seed=seed,
        )
        rows.append(
            {
                "seed": seed,
                **partition_stability(baseline_partition, partition),
                **stability_metrics(baseline_assignments, assignments),
            }
        )
    return rows
