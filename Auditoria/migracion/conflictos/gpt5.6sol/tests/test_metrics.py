from __future__ import annotations

import numpy as np
import pandas as pd

from ftd_core.metrics import (
    embedding_cluster_metrics,
    external_partition_diagnostics,
    stability_metrics,
    summarize_assignments,
)


def test_summarize_assignments_reports_coverage_with_abstention():
    assignments = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "trajectory_id": ["T1", "T1", None, None],
            "status": ["assigned", "assigned", "abstain_low_margin", "abstain_low_support"],
        }
    )

    summary = summarize_assignments(assignments)

    assert summary["documents"] == 4
    assert summary["assigned"] == 2
    assert summary["abstained"] == 2
    assert summary["coverage"] == 0.5
    assert summary["trajectories"] == 1


def test_embedding_cluster_metrics_measure_cohesion_and_margin():
    assignments = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "trajectory_id": ["T1", "T1", "T2", "T2"],
            "status": ["assigned"] * 4,
        }
    )
    embeddings = np.asarray(
        [[1.0, 0.0], [0.9, 0.1], [0.0, 1.0], [0.1, 0.9]], dtype=np.float32
    )

    metrics = embedding_cluster_metrics(assignments, embeddings, ["a", "b", "c", "d"])

    assert metrics["cohesion"] > 0.99
    assert metrics["margin"] > 0.80


def test_stability_metrics_ignore_label_permutation():
    left = pd.DataFrame(
        {"id": ["a", "b", "c", "d"], "trajectory_id": ["T1", "T1", "T2", "T2"]}
    )
    right = pd.DataFrame(
        {"id": ["a", "b", "c", "d"], "trajectory_id": ["X", "X", "Y", "Y"]}
    )

    metrics = stability_metrics(left, right)

    assert metrics["shared_ids"] == 4
    assert metrics["ari"] == 1.0
    assert metrics["nmi"] == 1.0


def test_stability_metrics_only_compare_shared_ids():
    left = pd.DataFrame({"id": ["a", "b", "c"], "trajectory_id": ["T1", "T1", "T2"]})
    right = pd.DataFrame({"id": ["a", "b"], "trajectory_id": ["X", "X"]})

    metrics = stability_metrics(left, right)

    assert metrics["shared_ids"] == 2
    assert metrics["ari"] == 1.0


def test_external_partition_diagnostics_measure_weighted_purity():
    assignments = pd.DataFrame(
        {
            "id": ["a", "b", "c", "d"],
            "trajectory_id": ["T1", "T1", "T2", "T2"],
            "status": ["assigned"] * 4,
        }
    )
    reference = pd.DataFrame(
        {"id": ["a", "b", "c", "d"], "family_topic": [1, 1, 2, 3]}
    )

    diagnostics = external_partition_diagnostics(assignments, reference)

    assert diagnostics["reference_evaluated"] == 4
    assert diagnostics["reference_weighted_purity"] == 0.75
    assert diagnostics["reference_ari"] > 0.0
