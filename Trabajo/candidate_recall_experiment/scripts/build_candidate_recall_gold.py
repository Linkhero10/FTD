from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd


EXPERIMENT_ROOT = Path(__file__).resolve().parents[1]
WORK_ROOT = EXPERIMENT_ROOT.parent
sys.path.insert(0, str(WORK_ROOT))

from shared.ftd_paths import FTDPaths  # noqa: E402

PATHS = FTDPaths.from_start(EXPERIMENT_ROOT)
PUBLIC_ROOT = PATHS.work
PROJECT_ROOT = PATHS.project
PACKAGE = PATHS.validation_package
POST = PATHS.m0_m1 / "sealed_review"
ARTIFACTS = EXPERIMENT_ROOT / "artifacts"
sys.path.insert(0, str(EXPERIMENT_ROOT / "src"))

from ftd_candidate_recall.gold import (  # noqa: E402
    build_unlabeled_pair_universe,
    canonical_json_bytes,
    deduplicate_pair_universe,
    merge_hebra_consensus,
    validate_pair_ids,
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def source_metadata() -> dict[str, Path]:
    return {
        "hebra_blind_sheet": PACKAGE / "H0000_08_BLIND_REVIEW_SHEET.json",
        "ftd_blind_sheet": PACKAGE / "16_M0_M1_BLIND_REVIEW_SHEET.json",
        "hebra_gpt": PACKAGE / "RESPUESTA_HEBRA_GPT_5_6_2026_07_22.json",
        "hebra_claude": PACKAGE / "RESPUESTA_HEBRA_CLAUDE_SONNET_5_2026_07_22.json",
        "ftd_pair_labels": EXPERIMENT_ROOT / "config" / "ftd_pair_adjudications.json",
        "ftd_sealed_key_historical_not_used_for_selection":
            POST / "17_M0_M1_BLIND_KEY_DO_NOT_OPEN.json",
    }


def main() -> int:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    paths = source_metadata()
    raw_universe = build_unlabeled_pair_universe(
        paths["hebra_blind_sheet"],
        paths["ftd_blind_sheet"],
    )
    raw_universe_hash = hashlib.sha256(canonical_json_bytes(raw_universe)).hexdigest()
    universe, aliases = deduplicate_pair_universe(raw_universe)
    universe_bytes = canonical_json_bytes(universe)
    universe_hash = hashlib.sha256(universe_bytes).hexdigest()
    universe_path = ARTIFACTS / "CANDIDATE_RECALL_PAIR_UNIVERSE_PRELABEL_2026_07_22.json"
    universe_path.write_bytes(universe_bytes)

    config = read_json(PUBLIC_ROOT / "v1" / "config" / "ftd_core_v1_selected.json")
    corpus = pd.read_csv(
        PROJECT_ROOT / config["inputs"]["corpus"],
        dtype={"id": str},
        usecols=["id"],
    )
    corpus_ids = set(corpus["id"].astype(str))
    validate_pair_ids(universe, corpus_ids)

    merged = merge_hebra_consensus(
        universe,
        read_json(paths["hebra_gpt"]),
        read_json(paths["hebra_claude"]),
    )
    ftd_labels = read_json(paths["ftd_pair_labels"])
    labels_by_case = ftd_labels["labels_by_case"]
    for row in merged:
        if row["source_sample"] != "ftd_m0_m1_blind_sheet":
            continue
        case_id, representative = row["pair_id"].rsplit(":R", 1)
        label = labels_by_case[case_id][int(representative) - 1]
        row.update(
            {
                "evaluation_class": label,
                "adjudicator_agreement": None,
                "evidence_class": ftd_labels["evidence_class"],
            }
        )

    allowed = {
        "positivo_estricto",
        "positivo_macroprocesual",
        "negativo_dificil",
        "relacionado_tematicamente",
        "indeterminado",
    }
    if any(row.get("evaluation_class") not in allowed for row in merged):
        raise AssertionError("Every pair must have a valid evaluation class")
    validate_pair_ids(merged, corpus_ids)
    actual_pairs = [(row["doc_a_id"], row["doc_b_id"]) for row in merged]
    duplicate_document_pairs = len(actual_pairs) - len(set(actual_pairs))

    gold = {
        "schema_version": 1,
        "name": "FTD candidate recall provisional benchmark",
        "created_on": "2026-07-22",
        "evidence_status": "expert_ai_provisional_not_human_gold",
        "selection_used_ftd_knn_rankings": False,
        "pair_universe_locked_before_label_merge": True,
        "primary_denominators": {
            "strict_recall": "evaluation_class == positivo_estricto",
            "macro_recall": "evaluation_class == positivo_macroprocesual",
            "hard_negative_contamination": "evaluation_class == negativo_dificil",
            "excluded": ["indeterminado", "relacionado_tematicamente"],
        },
        "counts": dict(sorted(Counter(row["evaluation_class"] for row in merged).items())),
        "duplicate_document_pairs": duplicate_document_pairs,
        "deduplicated_pair_aliases": aliases,
        "pairs": merged,
    }
    gold_path = ARTIFACTS / "CANDIDATE_RECALL_GOLD.json"
    write_json(gold_path, gold)

    lock = {
        "schema_version": 1,
        "locked_on": "2026-07-22",
        "unlabeled_pair_universe": {
            "path": universe_path.name,
            "pairs": len(universe),
            "sha256": universe_hash,
            "raw_pairs_before_id_deduplication": len(raw_universe),
            "raw_sha256_before_id_deduplication": raw_universe_hash,
            "duplicate_aliases": aliases,
        },
        "candidate_recall_gold": {
            "path": gold_path.name,
            "pairs": len(merged),
            "sha256": sha256_file(gold_path),
        },
        "source_artifacts": {
            name: {
                "path": str(path.resolve()),
                "bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
            for name, path in paths.items()
        },
        "selection_contract": {
            "rankings_executed_before_universe_lock": False,
            "ftd_knn_rankings_used_for_pair_selection": False,
            "all_blind_pairs_included_without_label_filtering": True,
            "duplicate_document_pairs_collapsed_before_label_merge": True,
            "hebra_disagreements_forced_to_consensus": False,
            "m0_m1_cases_used_exclusively": False,
            "human_gold_claimed": False,
        },
        "v1_code_modified": False,
        "m0_m1_artifacts_modified": False,
    }
    lock_path = ARTIFACTS / "CANDIDATE_RECALL_GOLD_LOCK_2026_07_22.json"
    write_json(lock_path, lock)
    print(
        json.dumps(
            {
                "pairs": len(merged),
                "counts": gold["counts"],
                "duplicate_document_pairs": duplicate_document_pairs,
                "universe_sha256": universe_hash,
                "gold_sha256": lock["candidate_recall_gold"]["sha256"],
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
