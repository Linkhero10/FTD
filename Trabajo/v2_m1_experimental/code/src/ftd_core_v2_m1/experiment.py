from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score


def _incident_links(links: list[dict]) -> dict[str, list[tuple[str, float]]]:
    incident: dict[str, list[tuple[str, float]]] = defaultdict(list)
    for link in links:
        left = str(link["source_id"])
        right = str(link["target_id"])
        score = float(link["score"])
        incident[left].append((right, score))
        incident[right].append((left, score))
    return incident


def _best_edge(edges: list[tuple[str, float]]) -> tuple[str, float] | None:
    if not edges:
        return None
    return max(edges, key=lambda item: (item[1], item[0]))


def _edge_text(edge: tuple[str, float] | None) -> str:
    if edge is None:
        return ""
    return f"{edge[0]}|{edge[1]:.12f}"


def _state_change(left: str, right: str) -> str:
    left_assigned = left == "assigned"
    right_assigned = right == "assigned"
    if not left_assigned and right_assigned:
        return "abstinent_to_assigned"
    if left_assigned and not right_assigned:
        return "assigned_to_abstinent"
    if not left_assigned and not right_assigned and left != right:
        return "abstention_cause_changed"
    return "no_change"


def build_document_audit(
    *,
    ids: list[str],
    links: list[dict],
    partition: dict[str, str],
    m0: pd.DataFrame,
    m1: pd.DataFrame,
    minimum_edge_score: float,
) -> pd.DataFrame:
    del ids
    left = m0.copy()
    right = m1.copy()
    left["id"] = left["id"].astype(str)
    right["id"] = right["id"].astype(str)
    merged = left.merge(right, on="id", suffixes=("_m0", "_m1"), validate="one_to_one")
    incident = _incident_links(links)
    rows: list[dict] = []
    for item in merged.itertuples(index=False):
        document_id = str(item.id)
        community = partition[document_id]
        internal_retained: list[tuple[str, float]] = []
        external_all: list[tuple[str, float]] = []
        external_retained: list[tuple[str, float]] = []
        external_removed: list[tuple[str, float]] = []
        for neighbor, score in incident.get(document_id, []):
            if partition.get(neighbor) == community:
                if score >= minimum_edge_score:
                    internal_retained.append((neighbor, score))
            else:
                external_all.append((neighbor, score))
                if score >= minimum_edge_score:
                    external_retained.append((neighbor, score))
                else:
                    external_removed.append((neighbor, score))
        best_removed = _best_edge(external_removed)
        rows.append(
            {
                "document_id": document_id,
                "louvain_community": community,
                "state_m0": item.status_m0,
                "state_m1": item.status_m1,
                "membership_score_m0": float(item.membership_score_m0),
                "membership_score_m1": float(item.membership_score_m1),
                "alternative_score_m0": float(item.alternative_score_m0),
                "alternative_score_m1": float(item.alternative_score_m1),
                "margin_m0": float(item.margin_m0),
                "margin_m1": float(item.margin_m1),
                "abstention_cause_m0": "" if item.status_m0 == "assigned" else item.status_m0,
                "abstention_cause_m1": "" if item.status_m1 == "assigned" else item.status_m1,
                "state_change": _state_change(item.status_m0, item.status_m1),
                "best_internal_edge": _edge_text(_best_edge(internal_retained)),
                "best_external_edge_m0": _edge_text(_best_edge(external_all)),
                "best_external_edge_m1": _edge_text(_best_edge(external_retained)),
                "removed_external_edge_score": (
                    float(best_removed[1]) if best_removed is not None else np.nan
                ),
            }
        )
    return pd.DataFrame(rows).sort_values("document_id").reset_index(drop=True)


def _coassignment_pairs(assignments: pd.DataFrame) -> set[tuple[str, str]]:
    pairs: set[tuple[str, str]] = set()
    assigned = assignments[assignments["status"].eq("assigned")]
    for _, group in assigned.groupby("trajectory_id"):
        ids = sorted(group["id"].astype(str).tolist())
        pairs.update(combinations(ids, 2))
    return pairs


def _community_signature(partition: dict[str, str], shared_ids: set[str]) -> dict[str, frozenset[str]]:
    members: dict[str, set[str]] = defaultdict(set)
    for item in shared_ids:
        members[partition[item]].add(item)
    return {item: frozenset(members[partition[item]]) for item in shared_ids}


def stability_comparison(
    left: pd.DataFrame,
    right: pd.DataFrame,
    *,
    left_partition: dict[str, str],
    right_partition: dict[str, str],
) -> dict[str, float | int]:
    left = left.copy()
    right = right.copy()
    left["id"] = left["id"].astype(str)
    right["id"] = right["id"].astype(str)
    shared = set(left["id"]) & set(right["id"])
    left = left[left["id"].isin(shared)].sort_values("id")
    right = right[right["id"].isin(shared)].sort_values("id")
    merged = left.merge(right, on="id", suffixes=("_left", "_right"), validate="one_to_one")
    changed = merged["status_left"].eq("assigned") != merged["status_right"].eq("assigned")
    assigned_left = set(merged.loc[merged["status_left"].eq("assigned"), "id"])
    assigned_right = set(merged.loc[merged["status_right"].eq("assigned"), "id"])
    union_assigned = assigned_left | assigned_right
    assigned_jaccard = (
        len(assigned_left & assigned_right) / len(union_assigned) if union_assigned else 1.0
    )
    common_assigned = assigned_left & assigned_right
    if common_assigned:
        labels_left = [left_partition[item] for item in sorted(common_assigned)]
        labels_right = [right_partition[item] for item in sorted(common_assigned)]
        partition_ari = float(adjusted_rand_score(labels_left, labels_right))
    else:
        partition_ari = 1.0
    left_pairs = _coassignment_pairs(left)
    right_pairs = _coassignment_pairs(right)
    pair_union = left_pairs | right_pairs
    pair_jaccard = len(left_pairs & right_pairs) / len(pair_union) if pair_union else 1.0
    left_signature = _community_signature(left_partition, shared)
    right_signature = _community_signature(right_partition, shared)
    same_community = np.mean(
        [left_signature[item] == right_signature[item] for item in sorted(shared)]
    ) if shared else 1.0
    return {
        "shared_ids": int(len(shared)),
        "assigned_abstained_change_percent": float(100.0 * changed.mean()) if len(merged) else 0.0,
        "assigned_set_jaccard": float(assigned_jaccard),
        "abstention_cause_stability": float((merged["status_left"] == merged["status_right"]).mean()) if len(merged) else 1.0,
        "assigned_partition_ari": partition_ari,
        "coassignment_pair_jaccard": float(pair_jaccard),
        "same_community_proportion": float(same_community),
    }


def partition_sha256(partition: dict[str, str]) -> str:
    payload = json.dumps(sorted(partition.items()), ensure_ascii=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _margin_distribution(frame: pd.DataFrame) -> dict[str, float]:
    values = frame["margin"].astype(float)
    return {
        "min": float(values.min()),
        "p01": float(values.quantile(0.01)),
        "p05": float(values.quantile(0.05)),
        "p25": float(values.quantile(0.25)),
        "p50": float(values.quantile(0.50)),
        "p75": float(values.quantile(0.75)),
        "p95": float(values.quantile(0.95)),
        "p99": float(values.quantile(0.99)),
        "max": float(values.max()),
        "mean": float(values.mean()),
    }


def _mode_summary(frame: pd.DataFrame) -> dict:
    statuses = frame["status"].value_counts().to_dict()
    documents = int(len(frame))
    assigned = int(statuses.get("assigned", 0))
    return {
        "documents": documents,
        "assigned": assigned,
        "abstained": documents - assigned,
        "coverage": float(assigned / documents) if documents else 0.0,
        "abstain_low_support": int(statuses.get("abstain_low_support", 0)),
        "abstain_low_margin": int(statuses.get("abstain_low_margin", 0)),
        "margin_distribution": _margin_distribution(frame),
    }


def _family_diagnostics(frame: pd.DataFrame, families: pd.DataFrame) -> dict[str, float | int]:
    assigned = frame[frame["status"].eq("assigned")][["id", "trajectory_id"]].copy()
    reference = families[["id", "family_topic"]].copy()
    assigned["id"] = assigned["id"].astype(str)
    reference["id"] = reference["id"].astype(str)
    merged = assigned.merge(reference, on="id")
    if merged.empty:
        return {
            "evaluated_documents": 0,
            "weighted_purity": 0.0,
            "ari": 0.0,
            "nmi": 0.0,
        }
    table = pd.crosstab(merged["trajectory_id"], merged["family_topic"])
    return {
        "evaluated_documents": int(len(merged)),
        "weighted_purity": float(table.max(axis=1).sum() / table.to_numpy().sum()),
        "ari": float(adjusted_rand_score(merged["trajectory_id"], merged["family_topic"])),
        "nmi": float(normalized_mutual_info_score(merged["trajectory_id"], merged["family_topic"])),
    }


def aggregate_metrics(
    *,
    m0: pd.DataFrame,
    m1: pd.DataFrame,
    partition_m0: dict[str, str],
    partition_m1: dict[str, str],
    family_assignments: pd.DataFrame,
) -> dict:
    m0_summary = _mode_summary(m0)
    m1_summary = _mode_summary(m1)
    partition_hash_m0 = partition_sha256(partition_m0)
    partition_hash_m1 = partition_sha256(partition_m1)
    merged = m0[["id", "status"]].merge(
        m1[["id", "status"]], on="id", suffixes=("_m0", "_m1"), validate="one_to_one"
    )
    transitions = merged.groupby(["status_m0", "status_m1"]).size()
    raw_sizes = pd.Series(partition_m0).value_counts().sort_index()
    assigned_m0 = m0[m0["status"].eq("assigned")]["id"].astype(str).map(partition_m0).value_counts()
    assigned_m1 = m1[m1["status"].eq("assigned")]["id"].astype(str).map(partition_m1).value_counts()
    families = family_assignments.copy()
    families["id"] = families["id"].astype(str)
    community_families = pd.DataFrame(
        {"id": list(partition_m0), "community": [partition_m0[item] for item in partition_m0]}
    ).merge(families[["id", "family_topic"]], on="id", how="left")
    community_rows = []
    for community, size in raw_sizes.items():
        counts = community_families.loc[
            community_families["community"].eq(community), "family_topic"
        ].value_counts()
        top_family = None if counts.empty else str(counts.index[0])
        top_share = 0.0 if counts.empty else float(counts.iloc[0] / counts.sum())
        community_rows.append(
            {
                "community": community,
                "raw_size": int(size),
                "assigned_m0": int(assigned_m0.get(community, 0)),
                "assigned_m1": int(assigned_m1.get(community, 0)),
                "top_bertopic_family": top_family,
                "top_bertopic_family_share": top_share,
            }
        )
    return {
        "schema_version": 1,
        "model": "FTD-Core v2-M1 experimental",
        "adjudication_executed": False,
        "empirical_success_classification": "not_evaluable_before_external_adjudication",
        "partition_sha256_m0": partition_hash_m0,
        "partition_sha256_m1": partition_hash_m1,
        "partition_identical_bitwise": partition_hash_m0 == partition_hash_m1,
        "m0": m0_summary,
        "m1": m1_summary,
        "coverage_change_percentage_points": float(
            100.0 * (m1_summary["coverage"] - m0_summary["coverage"])
        ),
        "changed_documents": int((merged["status_m0"] != merged["status_m1"]).sum()),
        "status_transitions": [
            {"state_m0": left, "state_m1": right, "documents": int(count)}
            for (left, right), count in transitions.items()
        ],
        "family_diagnostics_not_process_validation": {
            "m0": _family_diagnostics(m0, families),
            "m1": _family_diagnostics(m1, families),
        },
        "communities": community_rows,
    }


def build_blind_review_package(
    *,
    changes: pd.DataFrame,
    corpus: pd.DataFrame,
    partition: dict[str, str],
    m1: pd.DataFrame,
    max_cases: int,
    representatives: int,
    seed: int,
) -> tuple[dict, dict]:
    changed = changes[changes["state_change"].ne("no_change")].copy()
    changed["document_id"] = changed["document_id"].astype(str)
    changed = changed.sort_values(["state_change", "louvain_community", "document_id"])
    if len(changed) > max_cases:
        changed = changed.sample(n=max_cases, random_state=seed).sort_values("document_id")
    docs = corpus.copy()
    docs["id"] = docs["id"].astype(str)
    docs = docs.set_index("id", drop=False)
    ranking = m1.copy()
    ranking["id"] = ranking["id"].astype(str)
    ranking["community"] = ranking["id"].map(partition)
    ranking = ranking.sort_values(
        ["community", "membership_score", "id"], ascending=[True, False, True]
    )
    blind_cases: list[dict] = []
    key_cases: list[dict] = []

    def payload(document_id: str) -> dict:
        row = docs.loc[document_id]
        return {
            "document_id": document_id,
            "title": str(row.get("titulo") or row.get("Titulo_Extraido") or ""),
            "date": str(row.get("fecha_iso") or row.get("fecha_publicacion") or ""),
            "source": str(row.get("fuente") or ""),
            "full_text": str(row.get("contenido_completo") or ""),
        }

    for row in changed.itertuples(index=False):
        target = str(row.document_id)
        community = partition[target]
        candidates = ranking[
            ranking["community"].eq(community) & ranking["id"].ne(target)
        ]["id"].tolist()[:representatives]
        case_id = "BLINDDOC-" + hashlib.sha256(f"{seed}|{target}".encode()).hexdigest()[:12].upper()
        blind_cases.append(
            {
                "case_id": case_id,
                "target_document": payload(target),
                "candidate_community_documents": [payload(item) for item in candidates],
                "decision": None,
                "confidence": None,
                "justification": None,
            }
        )
        key_cases.append(
            {
                "case_id": case_id,
                "document_id": target,
                "candidate_community": community,
                "representative_document_ids": candidates,
                "state_m0": row.state_m0,
                "state_m1": row.state_m1,
                "state_change": row.state_change,
            }
        )
    blind = {
        "schema_version": 1,
        "evidence_class": "new_blind_document_to_community_review",
        "unit": "target_document_relative_to_candidate_community",
        "categories": [
            "asignacion_correcta",
            "asignacion_incorrecta",
            "debe_abstener",
            "indeterminado",
        ],
        "instructions": "Judge whether the target document belongs to the process or controversy represented by the candidate documents. Use full text; thematic relation alone is insufficient.",
        "cases": blind_cases,
    }
    key = {
        "schema_version": 1,
        "sealed": True,
        "adjudication_executed": False,
        "cases": key_cases,
    }
    return blind, key
