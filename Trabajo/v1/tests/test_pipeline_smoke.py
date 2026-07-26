from __future__ import annotations

import json

import numpy as np
import pandas as pd

from ftd_core.pipeline import run_pipeline_frames


def test_pipeline_writes_auditable_artifacts(tmp_path):
    corpus = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "titulo": [
                "Vecinos de Penco rechazan Proyecto Aclara",
                "Proyecto Aclara responde a Penco",
                "Comunidad de Huasco cuestiona Guacolda Energia",
                "Guacolda Energia anuncia plan en Huasco",
            ],
            "contenido_completo": ["Penco Aclara", "Aclara Penco", "Huasco Guacolda", "Guacolda Huasco"],
            "fecha_iso": ["2020-01-01", "2020-05-01", "2020-02-01", "2020-06-01"],
            "fuente": ["uno", "dos", "uno", "tres"],
            "geo_comuna": ["Penco", "Penco", "Huasco", "Huasco"],
        }
    )
    embeddings = np.asarray(
        [[1.0, 0.0], [0.99, 0.01], [0.0, 1.0], [0.01, 0.99]], dtype=np.float32
    )
    families = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "benchmark_pos": [0, 1, 2, 3],
            "family_topic": [1, 1, 2, 2],
        }
    )
    config = {
        "max_gap_days": 730,
        "nearest_neighbors": 3,
        "strict_semantic": 0.85,
        "moderate_semantic": 0.60,
        "minimum_score": 0.45,
        "minimum_edge_score": 0.45,
        "weights": {"semantic": 0.55, "named": 0.15, "place": 0.15, "lexical": 0.10, "time": 0.05},
        "mechanism": "components",
        "min_support": 2,
        "min_margin": 0.0,
        "seed": 42,
        "max_features": 100,
        "top_terms": 5,
    }

    result = run_pipeline_frames(corpus, embeddings, families, config, tmp_path)

    expected = {
        "manifest.json",
        "signatures.csv",
        "links.csv",
        "assignments.csv",
        "trajectory_summaries.csv",
        "metrics.json",
    }
    assert expected <= {path.name for path in tmp_path.iterdir()}
    assert result["metrics"]["documents"] == 4
    assert result["metrics"]["trajectories"] == 2
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["input_contract"]["rows"] == 4
    links = pd.read_csv(tmp_path / "links.csv")
    assert set(links.columns) >= {"source_id", "target_id", "score", "gate_reason"}
