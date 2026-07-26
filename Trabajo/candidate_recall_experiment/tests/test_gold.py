from __future__ import annotations

import hashlib
import json
from pathlib import Path

from ftd_candidate_recall.gold import (
    build_unlabeled_pair_universe,
    canonical_json_bytes,
    deduplicate_pair_universe,
    merge_hebra_consensus,
    validate_pair_ids,
)
from shared.ftd_paths import FTDPaths


PATHS = FTDPaths.from_start(Path(__file__))
ROOT = PATHS.work
PACKAGE = PATHS.validation_package


def test_unlabeled_pair_universe_is_fixed_before_adjudication():
    universe = build_unlabeled_pair_universe(
        PACKAGE / "H0000_08_BLIND_REVIEW_SHEET.json",
        PACKAGE / "16_M0_M1_BLIND_REVIEW_SHEET.json",
    )

    assert len(universe) == 164
    assert len({row["pair_id"] for row in universe}) == 164
    assert sum(row["source_sample"] == "hebra_blind_sheet" for row in universe) == 104
    assert sum(row["source_sample"] == "ftd_m0_m1_blind_sheet" for row in universe) == 60
    forbidden = {"decision", "label", "confidence", "score", "rank", "adjudication"}
    assert all(not forbidden.intersection(row) for row in universe)


def test_universe_hash_is_order_invariant_and_stable():
    rows = [
        {"pair_id": "B", "doc_a_id": "2", "doc_b_id": "1"},
        {"pair_id": "A", "doc_a_id": "3", "doc_b_id": "4"},
    ]
    left = hashlib.sha256(canonical_json_bytes(rows)).hexdigest()
    right = hashlib.sha256(canonical_json_bytes(list(reversed(rows)))).hexdigest()
    assert left == right


def test_duplicate_document_pairs_are_collapsed_before_locking():
    rows = [
        {"pair_id": "H013", "source_sample": "hebra_blind_sheet", "doc_a_id": "1", "doc_b_id": "2", "source_case_id": "H013"},
        {"pair_id": "H046", "source_sample": "hebra_blind_sheet", "doc_a_id": "1", "doc_b_id": "2", "source_case_id": "H046"},
    ]
    unique, aliases = deduplicate_pair_universe(rows)
    assert len(unique) == 1
    assert unique[0]["pair_id"] == "H013"
    assert aliases == {"H013": ["H046"]}


def test_hebra_consensus_preserves_disagreement_as_indeterminate():
    universe = [
        {"pair_id": "H000", "source_sample": "hebra_blind_sheet"},
        {"pair_id": "H001", "source_sample": "hebra_blind_sheet"},
    ]
    gpt = {
        "cases": [
            {"case_id": "H000", "decision": "mismo_proceso_especifico"},
            {"case_id": "H001", "decision": "mismo_proceso_especifico"},
        ]
    }
    claude = {
        "cases": [
            {"case_id": "H000", "decision": "mismo_proceso_especifico"},
            {"case_id": "H001", "decision": "mismo_macroproceso"},
        ]
    }
    merged = merge_hebra_consensus(universe, gpt, claude)
    assert merged[0]["evaluation_class"] == "positivo_estricto"
    assert merged[1]["evaluation_class"] == "indeterminado"
    assert merged[1]["adjudicator_agreement"] is False


def test_validate_pair_ids_rejects_missing_or_self_pairs():
    rows = [
        {"pair_id": "A", "doc_a_id": "1", "doc_b_id": "2"},
        {"pair_id": "B", "doc_a_id": "1", "doc_b_id": "1"},
    ]
    try:
        validate_pair_ids(rows, {"1", "2"})
    except ValueError as exc:
        assert "self-pair" in str(exc)
    else:
        raise AssertionError("self-pair was accepted")


def test_v1_frozen_files_retain_recorded_hashes():
    expected = {
        ROOT / "v1" / "config" / "ftd_core_v1_selected.json":
            "9c06dfabdc7263bb9e8a3c8e97c068f6a885d7dba8e7821ff10733c071073aca",
        ROOT / "v1" / "outputs" / "selected" / "links.csv":
            "aa851f675d0c1a69e1f09b534989aeb1ebe7688db4a9cca331a5d54d348f49ab",
        ROOT / "v1" / "outputs" / "selected" / "assignments.csv":
            "524f4a05b20f37cb42d942107434341b284c1f30c5b830bc65e417f473a0fef9",
    }
    for path, digest in expected.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
