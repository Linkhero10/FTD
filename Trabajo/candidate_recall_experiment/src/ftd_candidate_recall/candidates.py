from __future__ import annotations

from copy import deepcopy

import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors


def compute_knn_rank_table(
    embeddings: np.ndarray,
    *,
    max_k: int,
) -> pd.DataFrame:
    neighbors_count = min(int(max_k) + 1, len(embeddings))
    model = NearestNeighbors(
        n_neighbors=neighbors_count,
        metric="cosine",
        algorithm="brute",
    )
    model.fit(embeddings)
    distances, neighbors = model.kneighbors(embeddings)
    pairs: dict[tuple[int, int], dict] = {}
    for source in range(len(embeddings)):
        rank = 0
        for distance, target_value in zip(distances[source], neighbors[source]):
            target = int(target_value)
            if target == source:
                continue
            rank += 1
            left, right = sorted((source, target))
            row = pairs.setdefault(
                (left, right),
                {
                    "left_pos": left,
                    "right_pos": right,
                    "rank_left_to_right": None,
                    "rank_right_to_left": None,
                    "semantic_similarity": 1.0 - float(distance),
                },
            )
            direction = (
                "rank_left_to_right" if source == left else "rank_right_to_left"
            )
            row[direction] = rank
            row["semantic_similarity"] = max(
                float(row["semantic_similarity"]),
                1.0 - float(distance),
            )
    frame = pd.DataFrame(pairs.values())
    frame["min_rank"] = frame[
        ["rank_left_to_right", "rank_right_to_left"]
    ].min(axis=1, skipna=True)
    return frame.sort_values(
        ["left_pos", "right_pos"], kind="stable"
    ).reset_index(drop=True)


def candidate_pairs_at_k(ranks: pd.DataFrame, k: int) -> set[tuple[int, int]]:
    selected = ranks[ranks["min_rank"].le(int(k))]
    return {
        tuple(sorted((int(row.left_pos), int(row.right_pos))))
        for row in selected.itertuples()
    }


def condition_config(base: dict, k: int) -> dict:
    result = deepcopy(base)
    result["nearest_neighbors"] = int(k)
    return result


def union_candidate_pairs(
    knn: set[tuple[int, int]],
    reference: set[tuple[int, int]],
) -> set[tuple[int, int]]:
    return set(knn) | set(reference)
