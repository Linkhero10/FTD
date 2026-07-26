from __future__ import annotations

import hashlib
import inspect
import json
from pathlib import Path

import pandas as pd
import pytest

from ftd_hebra_benchmark.contracts import ActivationBlockedError
from ftd_hebra_benchmark.runner import run_benchmark


def _hash(char: str) -> str:
    return char * 64


def _gold() -> dict:
    return {
        "schema_version": 1,
        "sample_id": "synthetic_2",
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
                "case_id": "C1",
                "document_id_a": "1",
                "document_id_b": "2",
                "label": "mismo_proceso_especifico",
            },
            {
                "case_id": "C2",
                "document_id_a": "1",
                "document_id_b": "3",
                "label": "no_relacionado",
            },
        ],
        "documents": [],
    }


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def test_runner_has_exactly_one_shared_gold_argument():
    parameters = inspect.signature(run_benchmark).parameters
    assert "gold_path" in parameters
    assert [name for name in parameters if "gold" in name] == ["gold_path"]


def test_blocked_runner_checks_activation_before_reading_assignments(tmp_path):
    contract_path = tmp_path / "contract.json"
    _write_json(
        contract_path,
        {
            "activation_status": "awaiting_hebra_v3_blind_gold",
            "expected_gold_sha256": None,
            "benchmark_executed": False,
        },
    )
    output_dir = tmp_path / "outputs"

    with pytest.raises(ActivationBlockedError):
        run_benchmark(
            contract_path=contract_path,
            gold_path=tmp_path / "missing_gold.json",
            ftd_assignments_path=tmp_path / "missing_ftd.csv",
            hebra_assignments_path=tmp_path / "missing_hebra.csv",
            output_dir=output_dir,
        )

    assert not output_dir.exists()


def test_synthetic_pairwise_gold_runs_valid_metrics_and_blocks_bcubed(tmp_path):
    gold_path = tmp_path / "gold.json"
    _write_json(gold_path, _gold())
    gold_hash = hashlib.sha256(gold_path.read_bytes()).hexdigest()
    contract_path = tmp_path / "contract.json"
    _write_json(
        contract_path,
        {
            "schema_version": 1,
            "activation_status": "ready",
            "expected_gold_sha256": gold_hash,
            "expected_pair_count": 2,
            "gold_provenance": {
                "required_status": "final_consensus",
                "required_adjudicators": ["GPT-5.6", "Claude Sonnet 5"],
                "require_disagreements_resolved": True,
            },
            "hebra_subhilo_source_column": "subhilo_primario",
            "benchmark_executed": False,
            "recommended_k": 48,
        },
    )
    ftd_path = tmp_path / "ftd.csv"
    pd.DataFrame(
        {
            "id": ["1", "2", "3"],
            "trajectory_id": ["T1", "T1", "T2"],
            "status": ["assigned", "assigned", "assigned"],
        }
    ).to_csv(ftd_path, index=False)
    hebra_path = tmp_path / "hebra.csv"
    pd.DataFrame(
        {
            "doc_id": ["1", "2", "3"],
            "macrohilo_id": ["H1", "H1", "H2"],
            "subhilo_primario": ["S1", "S1", "S2"],
        }
    ).to_csv(hebra_path, index=False)
    output_dir = tmp_path / "outputs"

    result = run_benchmark(
        contract_path=contract_path,
        gold_path=gold_path,
        ftd_assignments_path=ftd_path,
        hebra_assignments_path=hebra_path,
        output_dir=output_dir,
    )

    assert result["metrics"]["FTD"]["pairwise"]["primary"]["f1"] == 1.0
    assert result["metrics"]["HEBRA"]["pairwise"]["primary"]["f1"] == 1.0
    assert result["metrics"]["FTD"]["bcubed"]["bcubed_status"] == (
        "blocked_missing_exhaustive_gold_process_id"
    )
    assert result["metrics"]["HEBRA"]["bcubed"]["bcubed_status"] == (
        "blocked_missing_exhaustive_gold_process_id"
    )
    assert (output_dir / "COMMON_BENCHMARK_PAIR_AUDIT.csv").exists()
    assert (output_dir / "COMMON_BENCHMARK_METRICS.json").exists()
    assert (output_dir / "COMMON_BENCHMARK_MANIFEST.json").exists()
    assert (output_dir / "COMMON_BENCHMARK_EXECUTION_LOCK.json").exists()


def test_cli_declares_all_real_paths_required():
    script = (
        Path(__file__).resolve().parents[1] / "scripts" / "run_common_benchmark.py"
    )
    text = script.read_text(encoding="utf-8")
    for argument in (
        "--contract",
        "--gold",
        "--ftd-assignments",
        "--hebra-assignments",
        "--output-dir",
    ):
        assert argument in text
    assert "required=True" in text
    assert "default=" not in text


def test_package_contains_no_default_paths_to_real_artifacts():
    root = Path(__file__).resolve().parents[1]
    text = "\n".join(
        path.read_text(encoding="utf-8")
        for folder in ("config", "src", "scripts")
        for path in (root / folder).rglob("*")
        if path.is_file() and path.suffix in {".json", ".py"}
    )

    assert "D:\\Analisis conflictos" not in text
    assert "outputs/selected/assignments.csv" not in text
    assert "f2b_idf_v2_L2_threads.csv" not in text


def test_runner_restricts_bcubed_to_exhaustively_annotated_documents(tmp_path):
    gold = _gold()
    gold["scope"] = "exhaustive_documents"
    gold["documents"] = [
        {"document_id": "1", "gold_process_id": "G1"},
        {"document_id": "2", "gold_process_id": "G1"},
        {"document_id": "3", "gold_process_id": "G2"},
    ]
    gold_path = tmp_path / "gold.json"
    _write_json(gold_path, gold)
    contract_path = tmp_path / "contract.json"
    _write_json(
        contract_path,
        {
            "activation_status": "ready",
            "expected_gold_sha256": hashlib.sha256(gold_path.read_bytes()).hexdigest(),
            "expected_pair_count": 2,
            "hebra_subhilo_source_column": "subhilo_primario",
            "benchmark_executed": False,
            "recommended_k": 48,
        },
    )
    ftd_path = tmp_path / "ftd.csv"
    pd.DataFrame(
        {
            "id": ["1", "2", "3", "outside"],
            "trajectory_id": ["T1", "T1", "T2", "T9"],
            "status": ["assigned"] * 4,
        }
    ).to_csv(ftd_path, index=False)
    hebra_path = tmp_path / "hebra.csv"
    pd.DataFrame(
        {
            "doc_id": ["1", "2", "3", "outside"],
            "macrohilo_id": ["H1", "H1", "H2", "H9"],
            "subhilo_primario": ["S1", "S1", "S2", "S9"],
        }
    ).to_csv(hebra_path, index=False)

    result = run_benchmark(
        contract_path=contract_path,
        gold_path=gold_path,
        ftd_assignments_path=ftd_path,
        hebra_assignments_path=hebra_path,
        output_dir=tmp_path / "outputs",
    )

    assert result["metrics"]["FTD"]["bcubed"]["bcubed_status"] == "available"
    assert result["metrics"]["FTD"]["bcubed"]["documents"] == 3
    assert result["metrics"]["HEBRA"]["bcubed"]["documents"] == 3
