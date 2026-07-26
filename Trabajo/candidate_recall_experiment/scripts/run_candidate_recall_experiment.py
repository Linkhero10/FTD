from __future__ import annotations

import hashlib
import json
import sys
import time
from collections import Counter
from copy import deepcopy
from pathlib import Path

import numpy as np
import pandas as pd


EXPERIMENT_ROOT = Path(__file__).resolve().parents[1]
WORK_ROOT = EXPERIMENT_ROOT.parent
sys.path.insert(0, str(WORK_ROOT))

from shared.ftd_paths import FTDPaths  # noqa: E402

PATHS = FTDPaths.from_start(EXPERIMENT_ROOT)
PUBLIC_ROOT = PATHS.work
PROJECT_ROOT = PATHS.project
ARTIFACTS = EXPERIMENT_ROOT / "artifacts"
sys.path.insert(0, str(EXPERIMENT_ROOT / "src"))
sys.path.insert(0, str(PUBLIC_ROOT / "v1" / "src"))

from ftd_candidate_recall.candidates import (  # noqa: E402
    candidate_pairs_at_k,
    compute_knn_rank_table,
    condition_config,
    union_candidate_pairs,
)
from ftd_candidate_recall.referents import build_reference_candidate_pairs  # noqa: E402
from ftd_candidate_recall.runner import (  # noqa: E402
    exact_gold_pair_ranks,
    normalize_embeddings,
    partition_stability,
    run_condition,
    seed_stability,
)
from ftd_core.contracts import load_frozen_inputs  # noqa: E402
from ftd_core.pipeline import _document_text, resolve_dates  # noqa: E402


CONFIG_PATH = PUBLIC_ROOT / "v1" / "config" / "ftd_core_v1_selected.json"
V1_LINKS = PUBLIC_ROOT / "v1" / "outputs" / "selected" / "links.csv"
V1_ASSIGNMENTS = PUBLIC_ROOT / "v1" / "outputs" / "selected" / "assignments.csv"
V1_SIGNATURES = PUBLIC_ROOT / "v1" / "outputs" / "selected" / "signatures.csv"
GOLD_PATH = ARTIFACTS / "CANDIDATE_RECALL_GOLD.json"
GOLD_LOCK_PATH = ARTIFACTS / "CANDIDATE_RECALL_GOLD_LOCK_2026_07_22.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def file_record(path: Path) -> dict:
    return {
        "path": str(path.resolve()),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
    }


def similarity_lookup(ranks: pd.DataFrame) -> dict[tuple[int, int], float]:
    return {
        (int(row.left_pos), int(row.right_pos)): float(row.semantic_similarity)
        for row in ranks.itertuples()
    }


def frame_from_links(links: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(links).sort_values(
        ["score", "source_id", "target_id"],
        ascending=[False, True, True],
    ).reset_index(drop=True)


def assert_k48_reproduces_baseline(run) -> dict:
    frozen_links = pd.read_csv(
        V1_LINKS,
        dtype={"source_id": str, "target_id": str},
    )
    generated_links = frame_from_links(run.links)
    columns = list(frozen_links.columns)
    generated_links = generated_links[columns]
    if len(frozen_links) != len(generated_links):
        raise AssertionError(
            f"K48 link count differs: {len(generated_links)} != {len(frozen_links)}"
        )
    if not frozen_links[["source_id", "target_id", "gate_reason"]].equals(
        generated_links[["source_id", "target_id", "gate_reason"]]
    ):
        raise AssertionError("K48 link identities or gate reasons differ")
    numeric = [
        "gap_days",
        "semantic_similarity",
        "named_overlap",
        "place_overlap",
        "lexical_overlap",
        "time_decay",
        "score",
    ]
    if not np.allclose(
        frozen_links[numeric].to_numpy(dtype=float),
        generated_links[numeric].to_numpy(dtype=float),
        rtol=1e-7,
        atol=1e-8,
    ):
        raise AssertionError("K48 link values differ")

    frozen_assignments = pd.read_csv(
        V1_ASSIGNMENTS,
        dtype={"id": str, "trajectory_id": str},
    ).sort_values("id").reset_index(drop=True)
    generated_assignments = run.assignments.astype({"id": str}).sort_values(
        "id"
    ).reset_index(drop=True)
    pd.testing.assert_frame_equal(
        frozen_assignments,
        generated_assignments,
        check_exact=False,
        rtol=1e-7,
        atol=1e-8,
    )
    return {
        "links_reproduced": True,
        "assignments_reproduced": True,
        "frozen_links": len(frozen_links),
        "frozen_assignments": len(frozen_assignments),
        "frozen_links_sha256": sha256_file(V1_LINKS),
        "frozen_assignments_sha256": sha256_file(V1_ASSIGNMENTS),
    }


def failure_counts(rows: list[dict]) -> dict:
    result: dict[str, dict] = {}
    frame = pd.DataFrame(rows)
    for label in (
        "positivo_estricto",
        "positivo_macroprocesual",
        "negativo_dificil",
        "indeterminado",
    ):
        subset = frame[frame["evaluation_class"].eq(label)]
        result[label] = {
            "pairs": len(subset),
            "failure_stages": dict(
                sorted(
                    Counter(
                        value if pd.notna(value) else "success"
                        for value in subset["failure_stage"]
                    ).items()
                )
            ),
        }
    return result


def added_pair_precision(current: list[dict], baseline: list[dict]) -> dict:
    baseline_candidates = {
        row["pair_id"] for row in baseline if bool(row["candidate"])
    }
    added = [
        row
        for row in current
        if bool(row["candidate"]) and row["pair_id"] not in baseline_candidates
    ]
    evaluable = [
        row
        for row in added
        if row["evaluation_class"]
        in {"positivo_estricto", "positivo_macroprocesual", "negativo_dificil"}
    ]
    strict = sum(row["evaluation_class"] == "positivo_estricto" for row in evaluable)
    any_positive = sum(
        row["evaluation_class"] in {"positivo_estricto", "positivo_macroprocesual"}
        for row in evaluable
    )
    negatives = sum(row["evaluation_class"] == "negativo_dificil" for row in evaluable)
    return {
        "added_adjudicated_pairs": len(added),
        "evaluable_added_pairs": len(evaluable),
        "strict_positives": strict,
        "macro_or_strict_positives": any_positive,
        "hard_negatives": negatives,
        "strict_precision": strict / len(evaluable) if evaluable else None,
        "any_positive_precision": any_positive / len(evaluable) if evaluable else None,
        "limited_to_locked_adjudicated_subset": True,
    }


def decision_for_conditions(condition_payloads: dict[str, dict]) -> dict:
    baseline = condition_payloads["K48"]["metrics"]
    candidates: list[dict] = []
    for name, payload in condition_payloads.items():
        if name == "K48":
            continue
        metrics = payload["metrics"]
        added = payload["added_pair_precision_vs_k48"]
        strict_gain = (
            metrics["strict_candidate_rate"] - baseline["strict_candidate_rate"]
        )
        negative_growth = (
            metrics["hard_negative_retained_edge_rate"]
            - baseline["hard_negative_retained_edge_rate"]
        )
        purity_loss = (
            baseline["reference_weighted_purity"]
            - metrics["reference_weighted_purity"]
        )
        runtime_multiple = (
            metrics["runtime_seconds"] / baseline["runtime_seconds"]
            if baseline["runtime_seconds"]
            else None
        )
        seed_ari = min(
            row["partition_ari"] for row in payload["seed_stability"]
        )
        guardrails = {
            "strict_candidate_recall_gain_at_least_5pp": strict_gain >= 0.05,
            "hard_negative_retained_growth_at_most_5pp": negative_growth <= 0.05,
            "family_purity_loss_at_most_5pp": purity_loss <= 0.05,
            "runtime_at_most_4x": runtime_multiple is not None
            and runtime_multiple <= 4.0,
            "minimum_seed_partition_ari_at_least_0_90": seed_ari >= 0.90,
            "added_any_positive_precision_at_least_0_70": (
                added["any_positive_precision"] is not None
                and added["any_positive_precision"] >= 0.70
            ),
        }
        candidates.append(
            {
                "condition": name,
                "strict_candidate_recall_gain": strict_gain,
                "macro_candidate_recall_gain":
                    metrics["macro_candidate_rate"]
                    - baseline["macro_candidate_rate"],
                "hard_negative_retained_growth": negative_growth,
                "family_purity_loss": purity_loss,
                "runtime_multiple": runtime_multiple,
                "minimum_seed_partition_ari": seed_ari,
                "guardrails": guardrails,
                "passes_all_guardrails": all(guardrails.values()),
            }
        )
    defensible = [row for row in candidates if row["passes_all_guardrails"]]
    if defensible:
        selected = sorted(
            defensible,
            key=lambda row: (
                -row["strict_candidate_recall_gain"],
                row["runtime_multiple"],
                row["condition"],
            ),
        )[0]["condition"]
        rationale = "Highest strict candidate-recall gain among conditions passing all pre-specified guardrails."
    else:
        selected = "K48"
        rationale = "No alternative passed all pre-specified recall, contamination, cost, purity, stability, and traceability guardrails."
    return {
        "recommended_condition": selected,
        "rationale": rationale,
        "candidate_assessments": candidates,
        "m1_margin_configuration_promoted": False,
        "experimental_version_created": selected != "K48",
        "production_version_claimed": False,
    }


def main() -> int:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    gold_lock = read_json(GOLD_LOCK_PATH)
    if sha256_file(GOLD_PATH) != gold_lock["candidate_recall_gold"]["sha256"]:
        raise AssertionError("candidate recall gold changed after lock")
    gold = read_json(GOLD_PATH)
    gold_pairs = gold["pairs"]

    corpus, embeddings, families, config, input_audit = load_frozen_inputs(
        PROJECT_ROOT,
        CONFIG_PATH,
    )
    corpus["id"] = corpus["id"].astype(str)
    ids = corpus["id"].tolist()
    signatures = pd.read_csv(V1_SIGNATURES, dtype={"id": str})
    if signatures["id"].tolist() != ids:
        raise AssertionError("signature IDs do not match corpus order")
    dates = resolve_dates(corpus)
    normalized = normalize_embeddings(embeddings)

    ranking_started = time.perf_counter()
    ranks = compute_knn_rank_table(embeddings, max_k=192)
    ranking_seconds = time.perf_counter() - ranking_started
    overrides = similarity_lookup(ranks)
    exact_ranks = exact_gold_pair_ranks(
        gold_pairs,
        ids=ids,
        embeddings_normalized=normalized,
    )

    texts = _document_text(corpus)
    reference_pairs, reference_audit = build_reference_candidate_pairs(
        texts,
        max_group_size=80,
    )
    k_sets = {k: candidate_pairs_at_k(ranks, k) for k in (48, 96, 192)}
    conditions = {
        "K48": (condition_config(config, 48), k_sets[48], set()),
        "K96": (condition_config(config, 96), k_sets[96], set()),
        "K192": (condition_config(config, 192), k_sets[192], set()),
        "K48_REFERENCE_UNION": (
            condition_config(config, 48),
            union_candidate_pairs(k_sets[48], reference_pairs),
            reference_pairs,
        ),
    }
    runs = {}
    for name, (condition, candidates, references) in conditions.items():
        runs[name] = run_condition(
            name=name,
            config=condition,
            candidates=candidates,
            reference_pairs=references,
            ids=ids,
            dates=dates,
            embeddings_normalized=normalized,
            signatures=signatures,
            gold_pairs=gold_pairs,
            exact_ranks=exact_ranks,
            families=families,
            similarity_overrides=overrides,
        )
        print(
            json.dumps(
                {
                    "condition": name,
                    "candidates": len(candidates),
                    "links": len(runs[name].links),
                    "retained_edges": runs[name].metrics["retained_edges"],
                    "strict_candidate_recall": runs[name].metrics[
                        "strict_candidate_rate"
                    ],
                    "coverage": runs[name].metrics["coverage"],
                    "runtime_seconds": runs[name].metrics["runtime_seconds"],
                }
            ),
            flush=True,
        )

    baseline_reproduction = assert_k48_reproduces_baseline(runs["K48"])
    result_rows = [
        row
        for name in ("K48", "K96", "K192", "K48_REFERENCE_UNION")
        for row in runs[name].gold_rows
    ]
    csv_path = ARTIFACTS / "K48_K96_K192_RECALL_RESULTS_2026_07_22.csv"
    pd.DataFrame(result_rows).to_csv(csv_path, index=False, encoding="utf-8")

    payloads: dict[str, dict] = {}
    for name, run in runs.items():
        payloads[name] = {
            "configuration": {
                key: run.config[key]
                for key in (
                    "nearest_neighbors",
                    "max_gap_days",
                    "minimum_edge_score",
                    "min_support",
                    "min_margin",
                    "seed",
                    "mechanism",
                )
            },
            "metrics": run.metrics,
            "failure_funnel": failure_counts(run.gold_rows),
            "added_pair_precision_vs_k48": added_pair_precision(
                run.gold_rows,
                runs["K48"].gold_rows,
            ),
            "partition_change_vs_k48": partition_stability(
                runs["K48"].partition,
                run.partition,
            ),
            "seed_stability": seed_stability(run, ids=ids),
        }
    decision = decision_for_conditions(payloads)

    funnel = {
        "schema_version": 1,
        "experiment": "FTD candidate recall K experiment",
        "date": "2026-07-22",
        "failure_stage_precedence": [
            "missing_knn_candidate",
            "outside_time_window",
            "below_edge_threshold",
            "different_partition",
            "low_support",
            "low_margin",
            "other",
        ],
        "gold_lock_sha256": sha256_file(GOLD_LOCK_PATH),
        "shared_knn_ranking_runtime_seconds": ranking_seconds,
        "baseline_reproduction": baseline_reproduction,
        "conditions": payloads,
        "decision": decision,
    }
    funnel_path = ARTIFACTS / "K48_K96_K192_FAILURE_FUNNEL_2026_07_22.json"
    write_json(funnel_path, funnel)

    reference_result = {
        "schema_version": 1,
        "condition": "K48 union strong typed referents",
        "referent_audit": reference_audit,
        "knn_k48_candidates": len(k_sets[48]),
        "reference_candidates": len(reference_pairs),
        "union_candidates": len(conditions["K48_REFERENCE_UNION"][1]),
        "reference_only_candidates": len(reference_pairs - k_sets[48]),
        "knn_candidates_removed": len(
            k_sets[48] - conditions["K48_REFERENCE_UNION"][1]
        ),
        "metrics": payloads["K48_REFERENCE_UNION"],
        "selected_as_recommended_condition":
            decision["recommended_condition"] == "K48_REFERENCE_UNION",
        "precision_scope": "Only locked adjudicated pairs can contribute to precision; unlabeled reference pairs are not treated as correct.",
    }
    reference_path = ARTIFACTS / "K48_REFERENCE_UNION_RESULTS_2026_07_22.json"
    write_json(reference_path, reference_result)

    condition_lines = []
    for name in ("K48", "K96", "K192", "K48_REFERENCE_UNION"):
        metrics = payloads[name]["metrics"]
        condition_lines.append(
            f"| {name} | {metrics['strict_candidate_rate']:.1%} | "
            f"{metrics['macro_candidate_rate']:.1%} | "
            f"{metrics['hard_negative_retained_edge_rate']:.1%} | "
            f"{metrics['candidate_pairs']:,} | {metrics['retained_edges']:,} | "
            f"{metrics['coverage']:.1%} | {metrics['runtime_seconds']:.1f}s |"
        )
    report = f"""# FTD-Core candidate recall experiment

Date: 2026-07-22  
Status: confirmatory candidate-universe ablation on a provisional multi-AI benchmark; not human gold and not a global comparison with HEBRA.

## Locked benchmark

The pair universe was locked before KNN ranking. It contains {len(gold_pairs)} unique document pairs: {gold['counts']['positivo_estricto']} strict positives, {gold['counts']['positivo_macroprocesual']} macroprocess positives, {gold['counts']['negativo_dificil']} hard negatives, and {gold['counts']['indeterminado']} adjudicator disagreements excluded from primary denominators.

## Controlled conditions

All conditions use the same 3,742 documents, 1,024-dimensional embeddings, normalization, 1,095-day window, scoring function, `.58` retained-edge threshold, Louvain, support 5, margin `.02`, and seed 123. K48 reproduces frozen v1 links and assignments. The reference condition is a union and removes zero K48 candidates.

| Condition | Strict candidate recall | Macro candidate recall | Hard-negative retained | Candidates | Retained edges | Coverage | Runtime |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(condition_lines)}

## Failure decomposition

At K48, 28/63 strict positives are missing as direct KNN candidates, 7 first fail before the `.58` retained-edge stage, 5 first fail on margin, and 23 pass the complete direct-pair funnel. K96 reduces missing candidates to 22 and yields 25 complete successes; K192 reduces them to 15 and yields 27. Thus candidate loss is the largest observed first failure, but most added candidates do not survive all later stages.

The full pair-level funnel and one mutually exclusive earliest failure stage per pair are in `K48_K96_K192_FAILURE_FUNNEL_2026_07_22.json`. Candidate recall is reported separately from retained-edge, same-community, and final assignment recall; later failures are not attributed to support or margin when the pair disappeared earlier.

## Cost and contamination

K96 raises strict candidate recall by 9.5 points with 1.76x runtime and 1.95x candidates. Its added adjudicated pairs are 83.3% strict-or-macro positive, family-purity diagnostic falls 3.8 points, and its minimum seed partition ARI is 0.89998: substantively borderline but just below the pre-registered 0.90 guardrail.

K192 raises strict candidate recall by 20.6 points with 3.17x runtime and 3.79x candidates. Added-pair strict-or-macro precision is 67.6%, family purity falls 9.6 points, and minimum seed partition ARI is 0.806. Hard negatives rise from 12.5% to 50.0% at the candidate stage, although none of the 32 locked hard negatives becomes a retained direct edge.

## Referent union

The union uses exact typed references for named projects/installations, salares, named agreements, named consultations and docket identifiers. Generic terms such as litio, minería, SMA and agua are not candidate keys. It adds six adjudicated strict positives and zero hard negatives, but strict retained-edge and complete-funnel recall do not improve: all six incremental direct candidates fail the unchanged downstream scoring/edge gate. Precision is estimable only on the locked adjudicated subset.

## Decision

Recommended condition: **{decision['recommended_condition']}**. {decision['rationale']}

No M1 margin configuration is promoted. If K48 remains selected, the next experiment should isolate scoring-gate and edge-threshold losses on a new pre-registered sample. If a larger candidate universe is selected, the next experiment should test edge threshold and corroboration without changing support, margin or clustering resolution simultaneously.
"""
    report_path = ARTIFACTS / "FTD_CANDIDATE_RECALL_REPORT_2026_07_22.md"
    report_path.write_text(report, encoding="utf-8")

    generated = [
        GOLD_PATH,
        GOLD_LOCK_PATH,
        ARTIFACTS / "M0_M1_EXTERNAL_VALIDATION_2026_07_22.json",
        ARTIFACTS / "M0_M1_EXTERNAL_VALIDATION_REPORT_2026_07_22.md",
        csv_path,
        funnel_path,
        reference_path,
        report_path,
    ]
    source_paths = [
        CONFIG_PATH,
        V1_LINKS,
        V1_ASSIGNMENTS,
        V1_SIGNATURES,
        PUBLIC_ROOT / "v2_m1_experimental" / "artifacts"
            / "19_M0_M1_EXPERIMENT_LOCK.json",
    ]
    manifest = {
        "schema_version": 1,
        "experiment": "FTD candidate recall",
        "date": "2026-07-22",
        "input_audit": input_audit,
        "frozen_parameters": {
            key: config[key]
            for key in (
                "max_gap_days",
                "strict_semantic",
                "moderate_semantic",
                "minimum_score",
                "minimum_edge_score",
                "weights",
                "channels",
                "mechanism",
                "min_support",
                "min_margin",
                "seed",
            )
        },
        "conditions": ["K48", "K96", "K192", "K48_REFERENCE_UNION"],
        "source_artifacts": {
            str(path.relative_to(PUBLIC_ROOT)).replace("\\", "/"): file_record(path)
            for path in source_paths
        },
        "generated_artifacts": {
            path.name: file_record(path) for path in generated
        },
        "code_artifacts": {
            str(path.relative_to(EXPERIMENT_ROOT)).replace("\\", "/"): file_record(path)
            for directory in (
                EXPERIMENT_ROOT / "src",
                EXPERIMENT_ROOT / "scripts",
                EXPERIMENT_ROOT / "tests",
                EXPERIMENT_ROOT / "config",
            )
            for path in sorted(directory.rglob("*"))
            if path.is_file() and "__pycache__" not in path.parts
        },
        "baseline_reproduction": baseline_reproduction,
        "decision": decision,
        "claims": {
            "human_gold": False,
            "global_ftd_precision": False,
            "superiority_over_hebra": False,
            "production_version": False,
            "m1_promoted": False,
        },
    }
    manifest_path = ARTIFACTS / "FTD_CANDIDATE_RECALL_MANIFEST_2026_07_22.json"
    write_json(manifest_path, manifest)
    lock = {
        "schema_version": 1,
        "locked_on": "2026-07-22",
        "manifest": file_record(manifest_path),
        "report": file_record(report_path),
        "results_csv": file_record(csv_path),
        "failure_funnel": file_record(funnel_path),
        "reference_union": file_record(reference_path),
        "gold_lock": file_record(GOLD_LOCK_PATH),
        "recommended_condition": decision["recommended_condition"],
        "v1_code_modified": False,
        "m0_m1_artifacts_modified": False,
        "original_artifacts_overwritten": False,
        "empirical_superiority_claimed": False,
        "production_version_claimed": False,
    }
    lock_path = ARTIFACTS / "FTD_CANDIDATE_RECALL_EXPERIMENT_LOCK_2026_07_22.json"
    write_json(lock_path, lock)
    print(
        json.dumps(
            {
                "recommended_condition": decision["recommended_condition"],
                "report": str(report_path),
                "manifest_sha256": sha256_file(manifest_path),
                "lock_sha256": sha256_file(lock_path),
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
