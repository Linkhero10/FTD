from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _ordered_pair(left: str, right: str) -> tuple[str, str]:
    values = sorted((str(left).strip(), str(right).strip()))
    return values[0], values[1]


def canonical_json_bytes(rows: list[dict]) -> bytes:
    ordered = sorted(rows, key=lambda row: str(row["pair_id"]))
    return (
        json.dumps(ordered, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode("utf-8")


def build_unlabeled_pair_universe(
    hebra_blind_path: Path,
    ftd_blind_path: Path,
) -> list[dict]:
    hebra = _load_json(hebra_blind_path)
    ftd = _load_json(ftd_blind_path)
    rows: list[dict] = []
    for item in hebra["items"]:
        left, right = _ordered_pair(item["doc_a"]["id"], item["doc_b"]["id"])
        rows.append(
            {
                "pair_id": str(item["item_id"]),
                "source_sample": "hebra_blind_sheet",
                "doc_a_id": left,
                "doc_b_id": right,
                "source_case_id": str(item["item_id"]),
            }
        )
    for case in ftd["cases"]:
        target = str(case["target_document"]["document_id"])
        for index, representative in enumerate(case["candidate_community_documents"]):
            left, right = _ordered_pair(target, representative["document_id"])
            rows.append(
                {
                    "pair_id": f"{case['case_id']}:R{index + 1}",
                    "source_sample": "ftd_m0_m1_blind_sheet",
                    "doc_a_id": left,
                    "doc_b_id": right,
                    "source_case_id": str(case["case_id"]),
                }
            )
    return sorted(rows, key=lambda row: row["pair_id"])


def deduplicate_pair_universe(
    rows: list[dict],
) -> tuple[list[dict], dict[str, list[str]]]:
    by_documents: dict[tuple[str, str], dict] = {}
    aliases: dict[str, list[str]] = {}
    for row in sorted(rows, key=lambda item: str(item["pair_id"])):
        key = _ordered_pair(row["doc_a_id"], row["doc_b_id"])
        if key not in by_documents:
            by_documents[key] = dict(row)
            continue
        primary = str(by_documents[key]["pair_id"])
        aliases.setdefault(primary, []).append(str(row["pair_id"]))
    return (
        sorted(by_documents.values(), key=lambda row: str(row["pair_id"])),
        aliases,
    )


def merge_hebra_consensus(
    universe: list[dict],
    gpt: dict,
    claude: dict,
) -> list[dict]:
    gpt_by_id = {str(row["case_id"]): row for row in gpt["cases"]}
    claude_by_id = {str(row["case_id"]): row for row in claude["cases"]}
    label_map = {
        "mismo_proceso_especifico": "positivo_estricto",
        "mismo_macroproceso": "positivo_macroprocesual",
        "relacionado_tematicamente": "relacionado_tematicamente",
        "no_relacionado": "negativo_dificil",
        "indeterminado": "indeterminado",
    }
    merged: list[dict] = []
    for row in universe:
        result = dict(row)
        if row["source_sample"] != "hebra_blind_sheet":
            merged.append(result)
            continue
        case_id = str(row.get("source_case_id", row["pair_id"]))
        left = gpt_by_id[case_id]["decision"]
        right = claude_by_id[case_id]["decision"]
        agreement = left == right
        result.update(
            {
                "gpt_decision": left,
                "claude_decision": right,
                "adjudicator_agreement": agreement,
                "evaluation_class": label_map[left] if agreement else "indeterminado",
                "evidence_class": "independent_multi_ai_consensus_not_human_gold",
            }
        )
        merged.append(result)
    return merged


def validate_pair_ids(rows: list[dict], corpus_ids: set[str]) -> None:
    pair_ids: set[str] = set()
    for row in rows:
        pair_id = str(row["pair_id"])
        if pair_id in pair_ids:
            raise ValueError(f"duplicate pair_id: {pair_id}")
        pair_ids.add(pair_id)
        left = str(row["doc_a_id"])
        right = str(row["doc_b_id"])
        if left == right:
            raise ValueError(f"self-pair: {pair_id}")
        missing = {left, right}.difference(corpus_ids)
        if missing:
            raise ValueError(f"unknown document IDs for {pair_id}: {sorted(missing)}")
