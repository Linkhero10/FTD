from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from ftd_hebra_benchmark.contracts import (
    ActivationBlockedError,
    AssignmentValidationError,
    GoldValidationError,
    load_and_validate_gold,
    normalize_ftd_assignments,
    normalize_hebra_assignments,
    validate_activation,
    validate_gold_payload,
)


def _hash(char: str) -> str:
    return char * 64


def final_gold() -> dict:
    return {
        "schema_version": 1,
        "sample_id": "hebra_v3_blind_52",
        "status": "final_consensus",
        "scope": "pairwise_only",
        "provenance": {
            "adjudicators": [
                {"name": "GPT-5.6", "sha256": _hash("a")},
                {"name": "Claude Sonnet 5", "sha256": _hash("b")},
            ],
            "disagreements_resolved": True,
            "disagreement_resolution_sha256": _hash("c"),
        },
        "pairs": [
            {
                "case_id": "C001",
                "document_id_a": "1",
                "document_id_b": "2",
                "label": "mismo_proceso_especifico",
            },
            {
                "case_id": "C002",
                "document_id_a": "2",
                "document_id_b": "3",
                "label": "mismo_macroproceso",
            },
        ],
        "documents": [],
    }


def ready_contract(expected_hash: str) -> dict:
    return {
        "activation_status": "ready",
        "expected_gold_sha256": expected_hash,
        "expected_pair_count": 2,
        "gold_provenance": {
            "required_status": "final_consensus",
            "required_adjudicators": ["GPT-5.6", "Claude Sonnet 5"],
            "require_disagreements_resolved": True,
        },
        "hebra_subhilo_source_column": "subhilo_primario",
        "benchmark_executed": False,
    }


def test_blocked_contract_cannot_activate_without_final_gold_hash():
    contract = {
        "activation_status": "awaiting_hebra_v3_blind_gold",
        "expected_gold_sha256": None,
        "benchmark_executed": False,
    }

    with pytest.raises(ActivationBlockedError, match="awaiting_hebra_v3_blind_gold"):
        validate_activation(contract)


def test_gold_requires_final_consensus_from_both_adjudicators():
    gold = final_gold()
    gold["provenance"]["adjudicators"] = [
        {"name": "GPT-5.6", "sha256": _hash("a")}
    ]

    with pytest.raises(GoldValidationError, match="Claude Sonnet 5"):
        validate_gold_payload(gold, expected_pair_count=2)


def test_gold_requires_resolved_disagreements():
    gold = final_gold()
    gold["provenance"]["disagreements_resolved"] = False

    with pytest.raises(GoldValidationError, match="disagreements"):
        validate_gold_payload(gold, expected_pair_count=2)


def test_reversed_duplicate_pair_is_rejected():
    gold = final_gold()
    gold["pairs"][1] = {
        "case_id": "C002",
        "document_id_a": "2",
        "document_id_b": "1",
        "label": "mismo_proceso_especifico",
    }

    with pytest.raises(GoldValidationError, match="duplicate document pair"):
        validate_gold_payload(gold, expected_pair_count=2)


def test_activation_hash_must_match_final_integrated_gold(tmp_path):
    gold_path = tmp_path / "gold.json"
    gold_path.write_text(json.dumps(final_gold()), encoding="utf-8")
    individual_response_hash = hashlib.sha256(b"individual GPT response").hexdigest()

    with pytest.raises(GoldValidationError, match="SHA-256"):
        load_and_validate_gold(
            gold_path,
            ready_contract(individual_response_hash),
        )


def test_hebra_column_conversion_is_explicit_and_has_no_silent_fallback():
    assignments = pd.DataFrame(
        {
            "doc_id": ["1", "2"],
            "macrohilo_id": ["H1", "H1"],
            "subhilo_primario": ["S1", "SIN_SUBHILO_ESPECIFICO"],
        }
    )

    normalized = normalize_hebra_assignments(
        assignments,
        source_column="subhilo_primario",
    )
    assert normalized["strict_unit_id"].tolist() == ["S1", None]
    assert normalized["assignment_status"].tolist() == ["assigned", "unassigned"]

    with pytest.raises(AssignmentValidationError, match="subhilo_id"):
        normalize_hebra_assignments(assignments, source_column="subhilo_id")


def test_ftd_normalization_preserves_abstention_cause():
    assignments = pd.DataFrame(
        {
            "id": ["1", "2"],
            "trajectory_id": ["T1", None],
            "status": ["assigned", "abstain_low_margin"],
        }
    )

    normalized = normalize_ftd_assignments(assignments)

    assert normalized["strict_unit_id"].tolist() == ["T1", None]
    assert normalized["assignment_status"].tolist() == ["assigned", "unassigned"]
    assert normalized["abstention_reason"].tolist() == [None, "abstain_low_margin"]


def test_production_contract_remains_blocked_for_final_52_pair_gold():
    contract_path = (
        Path(__file__).resolve().parents[1]
        / "config"
        / "common_benchmark_contract.json"
    )
    contract = json.loads(contract_path.read_text(encoding="utf-8"))

    assert contract["expected_pair_count"] == 52
    assert contract["activation_status"] == "awaiting_hebra_v3_blind_gold"
    assert contract["expected_gold_sha256"] is None
    assert contract["benchmark_executed"] is False
    assert contract["hebra_subhilo_source_column"] == "subhilo_primario"
