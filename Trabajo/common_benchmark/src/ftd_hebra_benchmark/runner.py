from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

import pandas as pd

from .bcubed import BcubedBlockedError, bcubed_metrics
from .containment import trajectory_to_macrohilo
from .contracts import (
    load_and_validate_gold,
    load_contract,
    normalize_ftd_assignments,
    normalize_hebra_assignments,
    sha256_file,
    validate_activation,
)
from .diagnostics import (
    coassignment_diagnostics,
    coverage_diagnostics,
    false_fragmentation,
    overaggregation,
    pair_assignment_counts,
)
from .pairwise import build_pair_audit, pairwise_metrics


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def _blocked_bcubed(error: BcubedBlockedError) -> dict[str, str]:
    status = str(error).split(":", maxsplit=1)[0]
    return {"bcubed_status": status, "reason": str(error)}


def _pair_audit_wide(
    gold_pairs: pd.DataFrame,
    ftd_audit: pd.DataFrame,
    hebra_audit: pd.DataFrame,
) -> pd.DataFrame:
    output = gold_pairs[
        ["case_id", "document_id_a", "document_id_b", "label"]
    ].copy()
    for prefix, audit in (("ftd", ftd_audit), ("hebra", hebra_audit)):
        indexed = audit.set_index("case_id")
        case_ids = output["case_id"].astype(str)
        output[f"{prefix}_unit_a"] = case_ids.map(indexed["unit_a"])
        output[f"{prefix}_unit_b"] = case_ids.map(indexed["unit_b"])
        output[f"{prefix}_assigned_a"] = case_ids.map(indexed["assigned_a"])
        output[f"{prefix}_assigned_b"] = case_ids.map(indexed["assigned_b"])
        output[f"{prefix}_predicted_same"] = case_ids.map(indexed["predicted_same"])
        output[f"{prefix}_abstention_reason_a"] = case_ids.map(
            indexed["abstention_reason_a"]
        )
        output[f"{prefix}_abstention_reason_b"] = case_ids.map(
            indexed["abstention_reason_b"]
        )
    return output


def _system_metrics(
    audit: pd.DataFrame,
    assignments: pd.DataFrame,
    gold: dict[str, Any],
    evaluated_document_ids: set[str],
) -> dict[str, Any]:
    evaluated_assignments = assignments[
        assignments["document_id"].astype(str).isin(evaluated_document_ids)
    ].copy()
    try:
        bcubed = bcubed_metrics(evaluated_assignments, gold)
    except BcubedBlockedError as error:
        bcubed = _blocked_bcubed(error)
    return {
        "pairwise": pairwise_metrics(audit),
        "pair_assignment_counts": pair_assignment_counts(audit),
        "false_fragmentation": false_fragmentation(audit),
        "overaggregation": overaggregation(audit),
        "bcubed": bcubed,
    }


def run_benchmark(
    *,
    contract_path: str | Path,
    gold_path: str | Path,
    ftd_assignments_path: str | Path,
    hebra_assignments_path: str | Path,
    output_dir: str | Path,
) -> dict[str, Any]:
    contract_path = Path(contract_path)
    gold_path = Path(gold_path)
    ftd_assignments_path = Path(ftd_assignments_path)
    hebra_assignments_path = Path(hebra_assignments_path)
    output_dir = Path(output_dir)

    contract = load_contract(contract_path)
    validate_activation(contract)
    gold = load_and_validate_gold(gold_path, contract)

    ftd_raw = pd.read_csv(ftd_assignments_path, dtype=str)
    hebra_raw = pd.read_csv(hebra_assignments_path, dtype=str)
    ftd = normalize_ftd_assignments(ftd_raw)
    hebra = normalize_hebra_assignments(
        hebra_raw,
        source_column=str(contract["hebra_subhilo_source_column"]),
    )
    gold_pairs = pd.DataFrame(gold["pairs"])
    gold_pairs["case_id"] = gold_pairs["case_id"].astype(str)
    gold_pairs["document_id_a"] = gold_pairs["document_id_a"].astype(str)
    gold_pairs["document_id_b"] = gold_pairs["document_id_b"].astype(str)

    ftd_audit = build_pair_audit(gold_pairs, ftd, system_name="FTD")
    hebra_audit = build_pair_audit(gold_pairs, hebra, system_name="HEBRA")
    document_ids = set(gold_pairs["document_id_a"]) | set(
        gold_pairs["document_id_b"]
    )
    metrics = {
        "schema_version": 1,
        "sample_id": gold["sample_id"],
        "gold_sha256": sha256_file(gold_path),
        "pair_count": len(gold_pairs),
        "FTD": _system_metrics(ftd_audit, ftd, gold, document_ids),
        "HEBRA": _system_metrics(hebra_audit, hebra, gold, document_ids),
        "coassignment": coassignment_diagnostics(ftd_audit, hebra_audit),
        "coverage_and_abstention": coverage_diagnostics(
            ftd,
            hebra,
            document_ids=document_ids,
        ),
        "trajectory_to_macrohilo_containment": trajectory_to_macrohilo(
            ftd,
            hebra,
        ),
        "claims": {
            "strict_positive": "mismo_proceso_especifico",
            "related_converted_to_identity": False,
            "pairwise_transitive_closure_used": False,
            "abstention_rates_directly_comparable": False,
            "abstention_quality_ranking_allowed": False,
        },
    }
    pair_audit = _pair_audit_wide(gold_pairs, ftd_audit, hebra_audit)

    if output_dir.exists():
        raise FileExistsError(f"output directory already exists: {output_dir}")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    temporary_dir = Path(
        tempfile.mkdtemp(
            prefix=f".{output_dir.name}.tmp-",
            dir=output_dir.parent,
        )
    )
    try:
        audit_path = temporary_dir / "COMMON_BENCHMARK_PAIR_AUDIT.csv"
        metrics_path = temporary_dir / "COMMON_BENCHMARK_METRICS.json"
        manifest_path = temporary_dir / "COMMON_BENCHMARK_MANIFEST.json"
        lock_path = temporary_dir / "COMMON_BENCHMARK_EXECUTION_LOCK.json"
        pair_audit.to_csv(audit_path, index=False)
        _write_json(metrics_path, metrics)
        manifest = {
            "schema_version": 1,
            "inputs": {
                "contract": {
                    "file": contract_path.name,
                    "sha256": sha256_file(contract_path),
                },
                "gold": {
                    "file": gold_path.name,
                    "sha256": sha256_file(gold_path),
                },
                "ftd_assignments": {
                    "file": ftd_assignments_path.name,
                    "sha256": sha256_file(ftd_assignments_path),
                },
                "hebra_assignments": {
                    "file": hebra_assignments_path.name,
                    "sha256": sha256_file(hebra_assignments_path),
                },
            },
            "outputs": {
                audit_path.name: sha256_file(audit_path),
                metrics_path.name: sha256_file(metrics_path),
            },
        }
        _write_json(manifest_path, manifest)
        execution_lock = {
            "schema_version": 1,
            "sample_id": gold["sample_id"],
            "benchmark_executed": True,
            "gold_sha256": sha256_file(gold_path),
            "contract_sha256": sha256_file(contract_path),
            "manifest_sha256": sha256_file(manifest_path),
            "recommended_k": contract.get("recommended_k"),
            "bcubed_status": {
                "FTD": metrics["FTD"]["bcubed"]["bcubed_status"],
                "HEBRA": metrics["HEBRA"]["bcubed"]["bcubed_status"],
            },
            "pairwise_transitive_closure_used": False,
        }
        _write_json(lock_path, execution_lock)
        temporary_dir.replace(output_dir)
    except Exception:
        shutil.rmtree(temporary_dir, ignore_errors=True)
        raise

    return {
        "metrics": metrics,
        "output_dir": str(output_dir),
        "files": sorted(path.name for path in output_dir.iterdir()),
    }
