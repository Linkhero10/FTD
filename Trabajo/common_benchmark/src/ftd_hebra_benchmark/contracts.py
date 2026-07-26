from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import pandas as pd


ALLOWED_GOLD_LABELS = {
    "mismo_proceso_especifico",
    "mismo_macroproceso",
    "relacionado_tematicamente",
    "no_relacionado",
    "indeterminado",
}
REQUIRED_ADJUDICATORS = {"GPT-5.6", "Claude Sonnet 5"}
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
HEBRA_NO_SUBTHREAD = "SIN_SUBHILO_ESPECIFICO"


class BenchmarkContractError(ValueError):
    """Base error for benchmark input contracts."""


class ActivationBlockedError(BenchmarkContractError):
    """Raised when the benchmark contract has not been activated."""


class GoldValidationError(BenchmarkContractError):
    """Raised when the shared gold violates its schema or provenance."""


class AssignmentValidationError(BenchmarkContractError):
    """Raised when a system assignment table violates its schema."""


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_contract(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        contract = json.load(handle)
    if not isinstance(contract, dict):
        raise BenchmarkContractError("contract must be a JSON object")
    return contract


def _is_sha256(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256_PATTERN.fullmatch(value.lower()))


def validate_activation(contract: dict[str, Any]) -> None:
    status = contract.get("activation_status")
    if status != "ready":
        raise ActivationBlockedError(
            f"benchmark activation is blocked: {status or 'missing activation_status'}"
        )
    expected_hash = contract.get("expected_gold_sha256")
    if not _is_sha256(expected_hash):
        raise ActivationBlockedError("ready contract requires expected_gold_sha256")
    if contract.get("benchmark_executed") is not False:
        raise ActivationBlockedError("activation contract must set benchmark_executed=false")


def _validate_gold_provenance(payload: dict[str, Any]) -> None:
    if payload.get("status") != "final_consensus":
        raise GoldValidationError("gold status must be final_consensus")
    provenance = payload.get("provenance")
    if not isinstance(provenance, dict):
        raise GoldValidationError("gold provenance must be an object")
    adjudicators = provenance.get("adjudicators")
    if not isinstance(adjudicators, list):
        raise GoldValidationError("gold provenance adjudicators must be a list")
    by_name: dict[str, dict[str, Any]] = {}
    for record in adjudicators:
        if not isinstance(record, dict) or not isinstance(record.get("name"), str):
            raise GoldValidationError("each adjudicator record requires a name")
        by_name[record["name"]] = record
    missing = sorted(REQUIRED_ADJUDICATORS - set(by_name))
    if missing:
        raise GoldValidationError(
            "gold provenance missing adjudicator: " + ", ".join(missing)
        )
    for name in sorted(REQUIRED_ADJUDICATORS):
        if not _is_sha256(by_name[name].get("sha256")):
            raise GoldValidationError(f"{name} adjudication requires a SHA-256")
    if provenance.get("disagreements_resolved") is not True:
        raise GoldValidationError("gold provenance requires disagreements_resolved=true")
    if not _is_sha256(provenance.get("disagreement_resolution_sha256")):
        raise GoldValidationError("disagreement resolution requires a SHA-256")


def validate_gold_payload(
    payload: dict[str, Any],
    *,
    expected_pair_count: int,
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise GoldValidationError("gold must be a JSON object")
    _validate_gold_provenance(payload)
    if payload.get("scope") not in {"pairwise_only", "exhaustive_documents"}:
        raise GoldValidationError("gold scope is invalid")
    pairs = payload.get("pairs")
    if not isinstance(pairs, list) or len(pairs) != expected_pair_count:
        raise GoldValidationError(
            f"gold must contain exactly {expected_pair_count} pairs"
        )
    case_ids: set[str] = set()
    document_pairs: set[tuple[str, str]] = set()
    for row in pairs:
        if not isinstance(row, dict):
            raise GoldValidationError("each gold pair must be an object")
        case_id = str(row.get("case_id", "")).strip()
        left = str(row.get("document_id_a", "")).strip()
        right = str(row.get("document_id_b", "")).strip()
        label = row.get("label")
        if not case_id or not left or not right:
            raise GoldValidationError("gold pair IDs cannot be empty")
        if case_id in case_ids:
            raise GoldValidationError(f"duplicate case_id: {case_id}")
        case_ids.add(case_id)
        if left == right:
            raise GoldValidationError(f"self pair is not allowed: {case_id}")
        canonical_pair = tuple(sorted((left, right)))
        if canonical_pair in document_pairs:
            raise GoldValidationError(
                f"duplicate document pair (including reversed order): {canonical_pair}"
            )
        document_pairs.add(canonical_pair)
        if label not in ALLOWED_GOLD_LABELS:
            raise GoldValidationError(f"unknown gold label: {label}")
    return payload


def load_and_validate_gold(
    path: str | Path,
    contract: dict[str, Any],
) -> dict[str, Any]:
    validate_activation(contract)
    actual_hash = sha256_file(path)
    if actual_hash != str(contract["expected_gold_sha256"]).lower():
        raise GoldValidationError(
            f"gold SHA-256 mismatch: expected {contract['expected_gold_sha256']}, "
            f"got {actual_hash}"
        )
    with Path(path).open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return validate_gold_payload(
        payload,
        expected_pair_count=int(contract["expected_pair_count"]),
    )


def _require_unique_ids(frame: pd.DataFrame, column: str, source: str) -> pd.Series:
    if column not in frame.columns:
        raise AssignmentValidationError(f"{source} missing required column: {column}")
    ids = frame[column].astype(str).str.strip()
    if ids.eq("").any():
        raise AssignmentValidationError(f"{source} contains empty IDs")
    duplicates = ids[ids.duplicated()].unique().tolist()
    if duplicates:
        raise AssignmentValidationError(
            f"{source} contains duplicate IDs: {duplicates[:5]}"
        )
    return ids


def normalize_ftd_assignments(frame: pd.DataFrame) -> pd.DataFrame:
    ids = _require_unique_ids(frame, "id", "FTD assignments")
    required = {"trajectory_id", "status"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise AssignmentValidationError(
            "FTD assignments missing required columns: " + ", ".join(missing)
        )
    rows: list[dict[str, Any]] = []
    for index, document_id in enumerate(ids):
        status = str(frame.iloc[index]["status"]).strip()
        raw_unit = frame.iloc[index]["trajectory_id"]
        unit = None if pd.isna(raw_unit) or str(raw_unit).strip() == "" else str(raw_unit)
        if status == "assigned" and unit is None:
            raise AssignmentValidationError(
                f"FTD assigned document lacks trajectory_id: {document_id}"
            )
        assigned = status == "assigned"
        rows.append(
            {
                "document_id": document_id,
                "strict_unit_id": unit if assigned else None,
                "macrohilo_id": None,
                "assignment_status": "assigned" if assigned else "unassigned",
                "abstention_reason": None if assigned else status,
            }
        )
    return pd.DataFrame(rows)


def normalize_hebra_assignments(
    frame: pd.DataFrame,
    *,
    source_column: str,
) -> pd.DataFrame:
    ids = _require_unique_ids(frame, "doc_id", "HEBRA assignments")
    required = {"macrohilo_id", source_column}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise AssignmentValidationError(
            "HEBRA assignments missing explicitly declared column(s): "
            + ", ".join(missing)
        )
    rows: list[dict[str, Any]] = []
    for index, document_id in enumerate(ids):
        raw_unit = frame.iloc[index][source_column]
        unit = None if pd.isna(raw_unit) or str(raw_unit).strip() == "" else str(raw_unit)
        assigned = unit is not None and unit != HEBRA_NO_SUBTHREAD
        raw_macro = frame.iloc[index]["macrohilo_id"]
        macro = None if pd.isna(raw_macro) or str(raw_macro).strip() == "" else str(raw_macro)
        rows.append(
            {
                "document_id": document_id,
                "strict_unit_id": unit if assigned else None,
                "macrohilo_id": macro,
                "assignment_status": "assigned" if assigned else "unassigned",
                "abstention_reason": None if assigned else HEBRA_NO_SUBTHREAD,
            }
        )
    return pd.DataFrame(rows)

