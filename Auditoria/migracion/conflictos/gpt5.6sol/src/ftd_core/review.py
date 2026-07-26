from __future__ import annotations

import numpy as np
import pandas as pd


def build_blind_pair_review(
    assignments: pd.DataFrame,
    links: pd.DataFrame,
    corpus: pd.DataFrame,
    *,
    per_stratum: int,
    seed: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    assignment_view = assignments[["id", "trajectory_id", "status"]].copy()
    assignment_view["id"] = assignment_view["id"].astype(str)
    pairs = links.copy()
    pairs["source_id"] = pairs["source_id"].astype(str)
    pairs["target_id"] = pairs["target_id"].astype(str)
    pairs = pairs.merge(
        assignment_view.add_suffix("_a"),
        left_on="source_id",
        right_on="id_a",
        how="left",
    ).merge(
        assignment_view.add_suffix("_b"),
        left_on="target_id",
        right_on="id_b",
        how="left",
    )

    assigned_a = pairs["status_a"].eq("assigned")
    assigned_b = pairs["status_b"].eq("assigned")
    same = assigned_a & assigned_b & pairs["trajectory_id_a"].eq(pairs["trajectory_id_b"])
    different = assigned_a & assigned_b & ~pairs["trajectory_id_a"].eq(pairs["trajectory_id_b"])
    pairs["sample_stratum"] = np.select(
        [same, different], ["internal", "boundary"], default="abstention"
    )
    pairs["system_relation"] = np.select(
        [same, different],
        ["same_trajectory", "different_trajectory"],
        default="abstention_boundary",
    )

    sampled = []
    for offset, stratum in enumerate(["internal", "boundary", "abstention"]):
        available = pairs[pairs["sample_stratum"].eq(stratum)].sort_values("score", ascending=False)
        count = min(per_stratum, len(available))
        if count:
            pool = available.head(max(count * 5, count))
            sampled.append(pool.sample(n=count, random_state=seed + offset))
    selected = pd.concat(sampled, ignore_index=True)
    selected = selected.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    selected["review_item_id"] = [f"PAIR-{index + 1:04d}" for index in range(len(selected))]

    corpus_columns = [
        column
        for column in [
            "id",
            "titulo",
            "contenido_completo",
            "fecha_iso",
            "fecha_publicacion",
            "fuente",
        ]
        if column in corpus.columns
    ]
    documents = corpus[corpus_columns].copy()
    documents["id"] = documents["id"].astype(str)
    if "contenido_completo" in documents.columns:
        documents["texto_revision"] = (
            documents["contenido_completo"].fillna("").astype(str).str.slice(0, 1000)
        )
        documents = documents.drop(columns=["contenido_completo"])
    else:
        documents["texto_revision"] = ""
    left = documents.add_suffix("_a")
    right = documents.add_suffix("_b")
    selected = selected.merge(left, left_on="source_id", right_on="id_a", how="left")
    selected = selected.merge(right, left_on="target_id", right_on="id_b", how="left")

    blind_columns = [
        "review_item_id",
        "source_id",
        "titulo_a",
        "texto_revision_a",
        "fecha_iso_a",
        "fecha_publicacion_a",
        "fuente_a",
        "target_id",
        "titulo_b",
        "texto_revision_b",
        "fecha_iso_b",
        "fecha_publicacion_b",
        "fuente_b",
    ]
    blind = selected.reindex(columns=blind_columns)
    blind["reviewer_same_process"] = np.nan
    blind["reviewer_confidence"] = np.nan
    blind["reviewer_notes"] = np.nan
    key = selected[
        [
            "review_item_id",
            "sample_stratum",
            "source_id",
            "target_id",
            "system_relation",
            "trajectory_id_a",
            "trajectory_id_b",
            "score",
        ]
    ].copy()
    return blind, key
