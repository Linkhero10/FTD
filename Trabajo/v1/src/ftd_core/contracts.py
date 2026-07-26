from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


class AlignmentError(ValueError):
    """Raised when inputs cannot be proven to describe the same documents."""


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _normalized_ids(values: pd.Series) -> list[str]:
    if values.isna().any():
        raise AlignmentError("corpus IDs contain missing values")
    return values.astype(str).str.strip().tolist()


def validate_alignment(
    corpus: pd.DataFrame,
    embeddings: np.ndarray,
    families: pd.DataFrame | None = None,
) -> dict[str, int]:
    if "id" not in corpus.columns:
        raise AlignmentError("corpus is missing required id column")
    ids = _normalized_ids(corpus["id"])
    if len(ids) != len(set(ids)):
        raise AlignmentError("duplicate corpus IDs")
    if embeddings.ndim != 2:
        raise AlignmentError("embeddings must be a two-dimensional matrix")
    if len(ids) != embeddings.shape[0]:
        raise AlignmentError(
            f"embedding rows ({embeddings.shape[0]}) do not match corpus rows ({len(ids)})"
        )

    family_rows = 0
    if families is not None:
        required = {"id", "benchmark_pos"}
        missing = required.difference(families.columns)
        if missing:
            raise AlignmentError(f"families missing columns: {sorted(missing)}")
        family_ids = _normalized_ids(families["id"])
        if len(family_ids) != len(set(family_ids)):
            raise AlignmentError("duplicate family IDs")
        expected_positions = list(range(len(families)))
        actual_positions = families["benchmark_pos"].astype(int).tolist()
        if actual_positions != expected_positions:
            raise AlignmentError("benchmark_pos must be contiguous and ordered")
        if family_ids != ids:
            raise AlignmentError("family ID order does not match corpus ID order")
        family_rows = len(families)

    return {
        "rows": len(ids),
        "embedding_dimensions": int(embeddings.shape[1]),
        "unique_ids": len(set(ids)),
        "family_rows": family_rows,
    }


def input_fingerprint(paths: dict[str, Path]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for name, path in paths.items():
        resolved = path.resolve()
        if not resolved.is_file():
            raise FileNotFoundError(resolved)
        result[name] = {
            "path": str(resolved),
            "bytes": resolved.stat().st_size,
            "sha256": sha256_file(resolved),
        }
    return result


def load_frozen_inputs(
    project_root: Path,
    config_path: Path,
) -> tuple[pd.DataFrame, np.ndarray, pd.DataFrame, dict[str, Any], dict[str, Any]]:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    inputs = config["inputs"]
    paths = {
        "corpus": project_root / inputs["corpus"],
        "embeddings": project_root / inputs["embeddings"],
        "embedding_manifest": project_root / inputs["embedding_manifest"],
        "families": project_root / inputs["families"],
    }
    fingerprints = input_fingerprint(paths)
    corpus = pd.read_csv(paths["corpus"], low_memory=False)
    archive = np.load(paths["embeddings"])
    key = "arr_0" if "arr_0" in archive.files else archive.files[0]
    embeddings = np.ascontiguousarray(archive[key], dtype=np.float32)
    families = pd.read_csv(paths["families"]).sort_values("benchmark_pos").reset_index(drop=True)
    audit = validate_alignment(corpus, embeddings, families)
    expected_rows = int(config.get("expected_rows", audit["rows"]))
    if audit["rows"] != expected_rows:
        raise AlignmentError(f"expected {expected_rows} rows, found {audit['rows']}")
    return corpus, embeddings, families, config, {"contract": audit, "files": fingerprints}
