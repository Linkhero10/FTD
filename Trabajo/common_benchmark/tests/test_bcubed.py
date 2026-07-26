from __future__ import annotations

import pandas as pd
import pytest

from ftd_hebra_benchmark.bcubed import BcubedBlockedError, bcubed_metrics


def pairwise_only_gold() -> dict:
    return {
        "scope": "pairwise_only",
        "pairs": [
            {
                "case_id": "C1",
                "document_id_a": "1",
                "document_id_b": "2",
                "label": "mismo_proceso_especifico",
            }
        ],
        "documents": [],
    }


def test_bcubed_is_blocked_for_pairwise_only_gold_without_transitive_closure():
    assignments = pd.DataFrame(
        {
            "document_id": ["1", "2"],
            "strict_unit_id": ["T1", "T1"],
            "assignment_status": ["assigned", "assigned"],
        }
    )

    with pytest.raises(
        BcubedBlockedError,
        match="blocked_missing_exhaustive_gold_process_id",
    ):
        bcubed_metrics(assignments, pairwise_only_gold())


def test_bcubed_uses_exhaustive_document_process_labels():
    assignments = pd.DataFrame(
        {
            "document_id": ["1", "2", "3", "4"],
            "strict_unit_id": ["A", "A", "B", "B"],
            "assignment_status": ["assigned"] * 4,
        }
    )
    gold = {
        "scope": "exhaustive_documents",
        "pairs": [],
        "documents": [
            {"document_id": "1", "gold_process_id": "G1"},
            {"document_id": "2", "gold_process_id": "G1"},
            {"document_id": "3", "gold_process_id": "G2"},
            {"document_id": "4", "gold_process_id": "G2"},
        ],
    }

    result = bcubed_metrics(assignments, gold)

    assert result["bcubed_status"] == "available"
    assert result["end_to_end"] == {"precision": 1.0, "recall": 1.0, "f1": 1.0}


def test_bcubed_rejects_incomplete_document_gold():
    assignments = pd.DataFrame(
        {
            "document_id": ["1", "2"],
            "strict_unit_id": ["A", "A"],
            "assignment_status": ["assigned", "assigned"],
        }
    )
    gold = {
        "scope": "exhaustive_documents",
        "pairs": [],
        "documents": [{"document_id": "1", "gold_process_id": "G1"}],
    }

    with pytest.raises(BcubedBlockedError, match="exhaustive"):
        bcubed_metrics(assignments, gold)

