from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors

from .contracts import validate_alignment
from .links import LinkConfig, evaluate_link
from .metrics import (
    embedding_cluster_metrics,
    external_partition_diagnostics,
    summarize_assignments,
)
from .signatures import (
    build_place_gazetteer,
    extract_literal_places,
    extract_named_phrases,
    extract_salient_terms,
    normalize_text,
)
from .trajectories import discover_trajectories


DATE_COLUMNS = ("fecha_iso", "fecha_publicacion", "fecha_agregado", "fecha_scraping")
PLACE_COLUMNS = (
    "geo_localidad",
    "geo_comuna",
    "geo_provincia",
    "geo_region",
    "localidad",
    "comuna",
    "provincia",
    "region",
)


def _json_default(value: Any):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    raise TypeError(f"not JSON serializable: {type(value).__name__}")


def resolve_dates(corpus: pd.DataFrame) -> pd.Series:
    dates = pd.Series(pd.NaT, index=corpus.index, dtype="datetime64[ns, UTC]")
    for column in DATE_COLUMNS:
        if column not in corpus.columns:
            continue
        parsed = pd.to_datetime(corpus[column], errors="coerce", utc=True, format="mixed")
        dates = dates.fillna(parsed)
    return dates


def _document_text(corpus: pd.DataFrame) -> list[str]:
    titles = corpus.get("titulo", pd.Series("", index=corpus.index)).fillna("").astype(str)
    bodies = corpus.get("contenido_completo", pd.Series("", index=corpus.index)).fillna("").astype(str)
    return (titles + ". " + bodies.str.slice(0, 5000)).tolist()


def build_signatures(corpus: pd.DataFrame, config: dict) -> pd.DataFrame:
    texts = _document_text(corpus)
    gazetteer = build_place_gazetteer(corpus, PLACE_COLUMNS)
    salient = extract_salient_terms(
        texts,
        max_features=int(config.get("max_features", 6000)),
        top_terms=int(config.get("top_terms", 12)),
    )
    rows: list[dict] = []
    sources = corpus.get("fuente", pd.Series("", index=corpus.index)).fillna("").astype(str)
    for index, text in enumerate(texts):
        named = extract_named_phrases(text)
        places = extract_literal_places(text, gazetteer)
        rows.append(
            {
                "id": str(corpus.iloc[index]["id"]),
                "named_phrases": [item["normalized"] for item in named],
                "named_evidence": [item["evidence"] for item in named],
                "places": [item["normalized"] for item in places],
                "place_evidence": [item["evidence"] for item in places],
                "salient_terms": salient[index],
                "source": normalize_text(sources.iloc[index]),
            }
        )
    return pd.DataFrame(rows)


def _link_config(config: dict) -> LinkConfig:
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


def generate_links(
    corpus: pd.DataFrame,
    embeddings: np.ndarray,
    signatures: pd.DataFrame,
    dates: pd.Series,
    config: dict,
    families: pd.DataFrame | None = None,
) -> pd.DataFrame:
    n_neighbors = min(int(config["nearest_neighbors"]) + 1, len(corpus))
    model = NearestNeighbors(n_neighbors=n_neighbors, metric="cosine", algorithm="brute")
    model.fit(embeddings)
    distances, neighbors = model.kneighbors(embeddings)
    link_config = _link_config(config)
    ids = corpus["id"].astype(str).tolist()
    named = [set(value) for value in signatures["named_phrases"]]
    places = [set(value) for value in signatures["places"]]
    lexical = [set(value) for value in signatures["salient_terms"]]
    enabled_channels = set(config.get("channels", ["named", "places", "lexical"]))
    family_values = None
    if families is not None and bool(config.get("family_gate", False)):
        family_values = families["family_topic"].astype(str).tolist()
    candidates: dict[tuple[int, int], float] = {}
    for index in range(len(corpus)):
        for distance, neighbor in zip(distances[index], neighbors[index]):
            neighbor = int(neighbor)
            if neighbor == index:
                continue
            if family_values is not None and family_values[index] != family_values[neighbor]:
                continue
            left, right = sorted((index, neighbor))
            candidates[(left, right)] = max(candidates.get((left, right), -1.0), 1.0 - float(distance))

    links: list[dict] = []
    for (left, right), similarity in candidates.items():
        if pd.isna(dates.iloc[left]) or pd.isna(dates.iloc[right]):
            continue
        if dates.iloc[left] <= dates.iloc[right]:
            source, target = left, right
        else:
            source, target = right, left
        link = evaluate_link(
            source_id=ids[source],
            target_id=ids[target],
            source_date=dates.iloc[source],
            target_date=dates.iloc[target],
            semantic_similarity=similarity,
            source_named=named[source] if "named" in enabled_channels else set(),
            target_named=named[target] if "named" in enabled_channels else set(),
            source_places=places[source] if "places" in enabled_channels else set(),
            target_places=places[target] if "places" in enabled_channels else set(),
            source_lexical=lexical[source] if "lexical" in enabled_channels else set(),
            target_lexical=lexical[target] if "lexical" in enabled_channels else set(),
            config=link_config,
        )
        if link is not None:
            links.append(link)
    columns = [
        "source_id",
        "target_id",
        "gap_days",
        "semantic_similarity",
        "named_overlap",
        "place_overlap",
        "lexical_overlap",
        "time_decay",
        "score",
        "gate_reason",
    ]
    return pd.DataFrame(links, columns=columns).sort_values(
        ["score", "source_id", "target_id"], ascending=[False, True, True]
    ).reset_index(drop=True)


def summarize_trajectories(
    assignments: pd.DataFrame,
    signatures: pd.DataFrame,
    dates: pd.Series,
) -> pd.DataFrame:
    merged = assignments.merge(signatures, on="id", how="left")
    date_map = dict(zip(signatures["id"], dates))
    merged["date"] = merged["id"].map(date_map)
    rows: list[dict] = []
    for trajectory_id, group in merged[merged["status"].eq("assigned")].groupby("trajectory_id"):
        def top_values(column: str, limit: int = 10) -> list[str]:
            counter: Counter[str] = Counter()
            for values in group[column]:
                counter.update(values if isinstance(values, list) else [])
            return [value for value, _ in counter.most_common(limit)]

        valid_dates = group["date"].dropna()
        rows.append(
            {
                "trajectory_id": trajectory_id,
                "documents": int(len(group)),
                "start_date": valid_dates.min().isoformat() if not valid_dates.empty else None,
                "end_date": valid_dates.max().isoformat() if not valid_dates.empty else None,
                "sources": int(group["source"].replace("", np.nan).nunique()),
                "top_named_phrases": top_values("named_phrases"),
                "top_places": top_values("places"),
                "top_terms": top_values("salient_terms"),
            }
        )
    return pd.DataFrame(rows).sort_values("documents", ascending=False).reset_index(drop=True)


def _write_frame(frame: pd.DataFrame, path: Path) -> None:
    export = frame.copy()
    for column in export.columns:
        if export[column].map(lambda value: isinstance(value, (list, dict))).any():
            export[column] = export[column].map(
                lambda value: json.dumps(value, ensure_ascii=False)
                if isinstance(value, (list, dict))
                else value
            )
    export.to_csv(path, index=False)


def run_pipeline_frames(
    corpus: pd.DataFrame,
    embeddings: np.ndarray,
    families: pd.DataFrame,
    config: dict,
    output_dir: Path,
    precomputed_signatures: pd.DataFrame | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    corpus = corpus.reset_index(drop=True).copy()
    embeddings = np.ascontiguousarray(embeddings, dtype=np.float32)
    families = families.sort_values("benchmark_pos").reset_index(drop=True).copy()
    input_contract = validate_alignment(corpus, embeddings, families)
    dates = resolve_dates(corpus)
    signatures = (
        precomputed_signatures.copy()
        if precomputed_signatures is not None
        else build_signatures(corpus, config)
    )
    links = generate_links(corpus, embeddings, signatures, dates, config, families)
    assignments = discover_trajectories(
        ids=corpus["id"].astype(str).tolist(),
        links=links.to_dict("records"),
        mechanism=str(config["mechanism"]),
        minimum_edge_score=float(config["minimum_edge_score"]),
        min_support=int(config["min_support"]),
        min_margin=float(config["min_margin"]),
        seed=int(config["seed"]),
    )
    summaries = summarize_trajectories(assignments, signatures, dates)
    metrics = summarize_assignments(assignments)
    metrics.update(embedding_cluster_metrics(assignments, embeddings, corpus["id"].astype(str).tolist()))
    metrics.update(external_partition_diagnostics(assignments, families))
    metrics.update(
        {
            "valid_dates": int(dates.notna().sum()),
            "accepted_links": int(len(links)),
            "named_signature_coverage": float(signatures["named_phrases"].map(bool).mean()),
            "place_signature_coverage": float(signatures["places"].map(bool).mean()),
        }
    )
    manifest = {
        "schema_version": 1,
        "model": "FTD-Core",
        "input_contract": input_contract,
        "config": config,
        "evidence_status": "exploratory_ai_generated",
    }
    _write_frame(signatures, output_dir / "signatures.csv")
    _write_frame(links, output_dir / "links.csv")
    _write_frame(assignments, output_dir / "assignments.csv")
    _write_frame(summaries, output_dir / "trajectory_summaries.csv")
    (output_dir / "metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False, default=_json_default), encoding="utf-8"
    )
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=_json_default), encoding="utf-8"
    )
    return {
        "metrics": metrics,
        "manifest": manifest,
        "assignments": assignments,
        "links": links,
        "summaries": summaries,
        "signatures": signatures,
    }
