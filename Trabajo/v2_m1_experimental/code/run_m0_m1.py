from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXPERIMENT_ROOT = Path(__file__).resolve().parent
WORK_ROOT = EXPERIMENT_ROOT.parents[1]
sys.path.insert(0, str(EXPERIMENT_ROOT / "src"))
sys.path.insert(0, str(WORK_ROOT))

from shared.ftd_paths import FTDPaths

from ftd_core_v2_m1.experiment import (
    aggregate_metrics,
    build_blind_review_package,
    build_document_audit,
    partition_sha256,
    stability_comparison,
)
from ftd_core_v2_m1.trajectories import (
    M0_ALL_GENERATED,
    M1_RETAINED,
    discover_partition,
    discover_trajectories,
    perturb_links,
)

PATHS = FTDPaths.from_start(EXPERIMENT_ROOT)
PROJECT_ROOT = PATHS.project
V1_ROOT = PATHS.v1
POST_ROOT = PATHS.m0_m1 / "sealed_review"
CONFIG_PATH = V1_ROOT / "config" / "ftd_core_v1_selected.json"
LINKS_PATH = V1_ROOT / "outputs" / "selected" / "links.csv"
ASSIGNMENTS_PATH = V1_ROOT / "outputs" / "selected" / "assignments.csv"
FAMILIES_PATH = PROJECT_ROOT / "09_metodologia" / "faro_model_research" / "promoted_family_assignments.csv"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def git_output(*args: str) -> str:
    return subprocess.check_output(["git", "-C", str(EXPERIMENT_ROOT), *args], text=True).strip()


def project_relative(path: Path) -> str:
    return str(path.relative_to(PROJECT_ROOT)).replace("\\", "/")


def run_modes(
    *, ids: list[str], links: list[dict], config: dict, seed: int
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, str], dict[str, str]]:
    common = {
        "ids": ids,
        "links": links,
        "mechanism": "louvain",
        "minimum_edge_score": float(config["minimum_edge_score"]),
        "seed": seed,
    }
    partition_m0 = discover_partition(**common, margin_mode=M0_ALL_GENERATED)
    partition_m1 = discover_partition(**common, margin_mode=M1_RETAINED)
    assignments = {
        "min_support": int(config["min_support"]),
        "min_margin": float(config["min_margin"]),
    }
    m0 = discover_trajectories(**common, **assignments, margin_mode=M0_ALL_GENERATED)
    m1 = discover_trajectories(**common, **assignments, margin_mode=M1_RETAINED)
    if partition_sha256(partition_m0) != partition_sha256(partition_m1):
        raise AssertionError("M0/M1 changed the Louvain partition")
    return m0, m1, partition_m0, partition_m1


def stability_rows(ids: list[str], links: list[dict], config: dict) -> list[dict]:
    rows: list[dict] = []
    baselines: dict[int, tuple[pd.DataFrame, pd.DataFrame, dict[str, str], dict[str, str]]] = {}
    for seed in (42, 123, 2024):
        baseline = run_modes(ids=ids, links=links, config=config, seed=seed)
        baselines[seed] = baseline
        m0, m1, p0, p1 = baseline
        rows.append(
            {
                "condition": "seed_only",
                "seed": seed,
                "comparison": "m0_vs_m1",
                **stability_comparison(m0, m1, left_partition=p0, right_partition=p1),
                "partition_hash_equal": partition_sha256(p0) == partition_sha256(p1),
            }
        )

        edge_links = perturb_links(links, drop_fraction=0.05, seed=seed)
        edge_result = run_modes(ids=ids, links=edge_links, config=config, seed=seed)
        edge_m0, edge_m1, edge_p0, edge_p1 = edge_result
        rows.append(
            {
                "condition": "edge_drop_05",
                "seed": seed,
                "comparison": "m0_vs_m1",
                **stability_comparison(edge_m0, edge_m1, left_partition=edge_p0, right_partition=edge_p1),
                "partition_hash_equal": partition_sha256(edge_p0) == partition_sha256(edge_p1),
            }
        )
        for mode, base_frame, perturbed_frame, base_partition, perturbed_partition in (
            ("m0", m0, edge_m0, p0, edge_p0),
            ("m1", m1, edge_m1, p1, edge_p1),
        ):
            rows.append(
                {
                    "condition": "edge_drop_05",
                    "seed": seed,
                    "comparison": f"{mode}_perturbed_vs_seed_baseline",
                    **stability_comparison(
                        base_frame,
                        perturbed_frame,
                        left_partition=base_partition,
                        right_partition=perturbed_partition,
                    ),
                    "partition_hash_equal": partition_sha256(base_partition)
                    == partition_sha256(perturbed_partition),
                }
            )

        generator = np.random.default_rng(seed)
        keep_count = int(round(len(ids) * 0.90))
        keep_positions = set(generator.choice(len(ids), size=keep_count, replace=False).tolist())
        document_ids = [item for index, item in enumerate(ids) if index in keep_positions]
        keep_ids = set(document_ids)
        document_links = [
            link
            for link in links
            if str(link["source_id"]) in keep_ids and str(link["target_id"]) in keep_ids
        ]
        document_result = run_modes(ids=document_ids, links=document_links, config=config, seed=seed)
        doc_m0, doc_m1, doc_p0, doc_p1 = document_result
        rows.append(
            {
                "condition": "document_drop_10",
                "seed": seed,
                "comparison": "m0_vs_m1",
                **stability_comparison(doc_m0, doc_m1, left_partition=doc_p0, right_partition=doc_p1),
                "partition_hash_equal": partition_sha256(doc_p0) == partition_sha256(doc_p1),
            }
        )
        for mode, base_frame, perturbed_frame, base_partition, perturbed_partition in (
            ("m0", m0, doc_m0, p0, doc_p0),
            ("m1", m1, doc_m1, p1, doc_p1),
        ):
            rows.append(
                {
                    "condition": "document_drop_10",
                    "seed": seed,
                    "comparison": f"{mode}_perturbed_vs_seed_baseline",
                    **stability_comparison(
                        base_frame,
                        perturbed_frame,
                        left_partition=base_partition,
                        right_partition=perturbed_partition,
                    ),
                    "partition_hash_equal": partition_sha256(base_partition)
                    == partition_sha256(perturbed_partition),
                }
            )
    return rows


def markdown_stability(rows: list[dict]) -> str:
    headers = [
        "condition",
        "seed",
        "comparison",
        "shared_ids",
        "assigned_abstained_change_percent",
        "assigned_set_jaccard",
        "abstention_cause_stability",
        "assigned_partition_ari",
        "coassignment_pair_jaccard",
        "same_community_proportion",
        "partition_hash_equal",
    ]
    lines = [
        "# FTD-Core v2-M1 experimental: stability report",
        "",
        "No adjudication was executed. Metrics compare only shared IDs. `partition_hash_equal` in M0/M1 rows tests causal invariance; perturbation rows are expected to differ from their baseline.",
        "",
        "| " + " | ".join(headers) + " |",
        "|" + "|".join(["---"] * len(headers)) + "|",
    ]
    for row in rows:
        values = []
        for header in headers:
            value = row[header]
            if isinstance(value, float):
                values.append(f"{value:.6f}")
            else:
                values.append(str(value))
        lines.append("| " + " | ".join(values) + " |")
    lines.extend(
        [
            "",
            "Document-drop was feasible without changing candidate generation or scoring: IDs and already-generated incident links were removed together, preserving canonical order among retained IDs.",
            "",
            "ARI is reported only for partitions among documents assigned in both compared runs. It is not used as the sole stability metric.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    POST_ROOT.mkdir(parents=True, exist_ok=True)
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    corpus_path = PROJECT_ROOT / Path(config["inputs"]["corpus"])
    corpus = pd.read_csv(corpus_path, dtype={"id": str}, low_memory=False)
    ids = corpus["id"].astype(str).tolist()
    links_frame = pd.read_csv(LINKS_PATH, dtype={"source_id": str, "target_id": str})
    links = links_frame.to_dict("records")
    frozen = pd.read_csv(ASSIGNMENTS_PATH, dtype={"id": str, "trajectory_id": str})
    families = pd.read_csv(FAMILIES_PATH, dtype={"id": str})

    m0, m1, partition_m0, partition_m1 = run_modes(
        ids=ids, links=links, config=config, seed=int(config["seed"])
    )
    pd.testing.assert_frame_equal(
        m0.sort_values("id").reset_index(drop=True),
        frozen.sort_values("id").reset_index(drop=True),
        check_exact=False,
        rtol=1e-13,
        atol=1e-13,
    )
    audit = build_document_audit(
        ids=ids,
        links=links,
        partition=partition_m0,
        m0=m0,
        m1=m1,
        minimum_edge_score=float(config["minimum_edge_score"]),
    )
    aggregate = aggregate_metrics(
        m0=m0,
        m1=m1,
        partition_m0=partition_m0,
        partition_m1=partition_m1,
        family_assignments=families,
    )
    by_community = (
        audit.groupby(["louvain_community", "state_change"]).size().reset_index(name="documents")
    )
    aggregate["state_changes_by_community"] = by_community.to_dict("records")
    causal = stability_comparison(
        m0, m1, left_partition=partition_m0, right_partition=partition_m1
    )
    aggregate["causal_stability_panel"] = causal
    stability = stability_rows(ids, links, config)
    aggregate["stability_conditions"] = stability

    changed = audit[audit["state_change"].ne("no_change")]
    blind, key = build_blind_review_package(
        changes=audit,
        corpus=corpus,
        partition=partition_m0,
        m1=m1,
        max_cases=140,
        representatives=4,
        seed=20260722,
    )
    if not blind["cases"]:
        raise AssertionError("No changed documents available for blind review")
    for case in blind["cases"]:
        documents = [case["target_document"], *case["candidate_community_documents"]]
        if any(not document["full_text"].strip() for document in documents):
            raise AssertionError(f"Blind case lacks full text: {case['case_id']}")
    forbidden = ("state_m0", "state_m1", "score", "abstain", "selection_reason")
    blind_serialized = json.dumps(blind, ensure_ascii=False).lower()
    if any(token in blind_serialized for token in forbidden):
        raise AssertionError("Blind sheet contains hidden model information")

    audit_path = POST_ROOT / "13_M0_M1_DOCUMENT_LEVEL_CHANGES.csv"
    aggregate_path = POST_ROOT / "14_M0_M1_AGGREGATE_METRICS.json"
    stability_path = POST_ROOT / "15_M0_M1_STABILITY_REPORT.md"
    blind_path = POST_ROOT / "16_M0_M1_BLIND_REVIEW_SHEET.json"
    key_path = POST_ROOT / "17_M0_M1_BLIND_KEY_DO_NOT_OPEN.json"
    report_path = POST_ROOT / "12_M0_M1_IMPLEMENTATION_NOTE.md"
    manifest_path = POST_ROOT / "18_M0_M1_MANIFEST.json"

    audit.to_csv(audit_path, index=False, encoding="utf-8")
    write_json(aggregate_path, aggregate)
    stability_path.write_text(markdown_stability(stability), encoding="utf-8")
    write_json(blind_path, blind)
    write_json(key_path, key)

    coverage_delta = float(aggregate["coverage_change_percentage_points"])
    if not aggregate["partition_identical_bitwise"] or coverage_delta < 0:
        structural_effect = "adverse_effect"
    elif coverage_delta >= 5.0:
        structural_effect = "material_effect"
    elif coverage_delta > 0.0:
        structural_effect = "small_effect"
    else:
        structural_effect = "no_effect"
    aggregate["provisional_structural_effect"] = structural_effect
    write_json(aggregate_path, aggregate)

    transition_counts = audit["state_change"].value_counts().to_dict()
    report = f"""# FTD-Core v2-M1 experimental: implementation and causal result

Date: 2026-07-22  
Status: experimental structural audit; external document adjudication pending; no empirical winner claimed.

## 1. Executive summary

M0 reproduced the frozen v1 assignments. M1 changed only the link universe passed to `finalize_assignments` under Louvain: retained links with `score >= 0.58` replace all generated links. The complete pre-abstention partition has the same ordered SHA-256 in both modes: `{aggregate['partition_sha256_m0']}`.

The provisional structural classification is **{structural_effect}**: coverage changed by {coverage_delta:.3f} percentage points and {aggregate['changed_documents']} documents changed status. This does not establish that new assignments are correct. No adjudication was executed.

## 2. Exact change

- M0: Louvain uses retained links; margin uses all generated links.
- M1: Louvain and margin both use retained links.
- Unchanged: K=48, embeddings, signatures, scoring, 1,095-day window, `.58`, support 5, margin `.02`, Louvain, node order, seeds, corpus and contracts.
- v1 source and outputs were read-only; implementation lives in `gpt5.6sol_v2_m1_experimental/`.

## 3. Tests added

Nine experimental tests cover M0 reproduction, subthreshold exclusion from membership/alternative/margin, Louvain invariance, status-only changes, components compatibility, synthetic deflation, document audit, shared-ID stability and blind-sheet redaction. Final execution evidence is recorded in `19_M0_M1_EXPERIMENT_LOCK.json`.

## 4. Community invariance

The no-perturbation Louvain maps are bitwise identical: `{aggregate['partition_sha256_m0']}`. No document changes candidate community between M0 and M1. Only assignment/abstention states and their margin evidence can differ.

## 5. Document-level changes

- Abstinent to assigned: {transition_counts.get('abstinent_to_assigned', 0)}
- Assigned to abstinent: {transition_counts.get('assigned_to_abstinent', 0)}
- Abstention cause changed: {transition_counts.get('abstention_cause_changed', 0)}
- No change: {transition_counts.get('no_change', 0)}

`13_M0_M1_DOCUMENT_LEVEL_CHANGES.csv` records every document, both score triplets, causes, community and best internal/external evidence. A transition to assigned is not interpreted as a correction.

## 6. Aggregate metrics

| Metric | M0 | M1 |
|---|---:|---:|
| Assigned | {aggregate['m0']['assigned']} | {aggregate['m1']['assigned']} |
| Abstained | {aggregate['m0']['abstained']} | {aggregate['m1']['abstained']} |
| Coverage | {aggregate['m0']['coverage']:.6f} | {aggregate['m1']['coverage']:.6f} |
| Low support | {aggregate['m0']['abstain_low_support']} | {aggregate['m1']['abstain_low_support']} |
| Low margin | {aggregate['m0']['abstain_low_margin']} | {aggregate['m1']['abstain_low_margin']} |

BERTopic-family composition is included only as a diagnostic in `14`; it is not process validation.

## 7. Stability

`15_M0_M1_STABILITY_REPORT.md` reports M0/M1 and perturbation comparisons for seeds 42/123/2024, edge-drop 5% and document-drop 10%, restricted to shared IDs. It includes state transitions, assigned-set Jaccard, cause stability, assigned-partition ARI, pair coassignment and community retention.

## 8. New blind sample

`16` contains {len(blind['cases'])} new document-to-community cases with full target text and four representative community documents. Scores, modes, states and selection reasons are absent. `17` is the sealed key. It contains no adjudications.

## 9. Permitted claims

- M1 isolates the confirmed margin-link-universe inconsistency.
- M0 reproduces v1 under canonical node order.
- The M0/M1 raw partition is identical in the unperturbed run.
- The structural change in coverage and abstention can be reported descriptively.

## 10. Prohibited claims

- M1 improves process identity, mixture or substantive validity.
- Every abstinent-to-assigned transition is correct.
- The practical or substantive success thresholds have been met.
- FTD-Core v2-M1 is validated, superior, definitive or an empirical winner.

## 11. Provisional result

**{structural_effect.replace('_', ' ')}**, structurally only. Empirical success remains not evaluable until the new sealed document-level sample is independently adjudicated and integrated under the Phase 2 definitions.
"""
    report_path.write_text(report, encoding="utf-8")

    generated = [report_path, audit_path, aggregate_path, stability_path, blind_path, key_path]
    manifest = {
        "schema_version": 1,
        "model": "FTD-Core v2-M1 experimental",
        "generated_at": "2026-07-22",
        "base_project_commit": subprocess.check_output(
            ["git", "-C", str(PROJECT_ROOT.parent), "rev-parse", "HEAD"], text=True
        ).strip(),
        "experimental_commit": git_output("rev-parse", "HEAD"),
        "parameters_unchanged": {
            "nearest_neighbors": config["nearest_neighbors"],
            "minimum_edge_score": config["minimum_edge_score"],
            "min_support": config["min_support"],
            "min_margin": config["min_margin"],
            "seed": config["seed"],
            "max_gap_days": config["max_gap_days"],
            "mechanism": config["mechanism"],
        },
        "source_artifacts": {
            project_relative(path): {"bytes": path.stat().st_size, "sha256": sha256_file(path)}
            for path in (CONFIG_PATH, LINKS_PATH, ASSIGNMENTS_PATH, corpus_path, FAMILIES_PATH)
        },
        "generated_artifacts": {
            path.name: {"bytes": path.stat().st_size, "sha256": sha256_file(path)}
            for path in generated
        },
        "partition_identical_bitwise": aggregate["partition_identical_bitwise"],
        "partition_sha256": aggregate["partition_sha256_m0"],
        "adjudication_executed": False,
        "empirical_winner_claimed": False,
        "blind_integration_rules": {
            "strict_positive": "asignacion_correcta",
            "incorrect_or_should_abstain": ["asignacion_incorrecta", "debe_abstener"],
            "main_denominator": "exclude_indeterminado",
            "sensitivity": "count_indeterminado_as_error",
            "related_not_automatically_correct": True,
            "preserve_individual_adjudications": True,
            "ai_consensus_label": "provisional_multi_ai_consensus_not_human_gold",
        },
    }
    write_json(manifest_path, manifest)
    print(
        json.dumps(
            {
                "assigned_m0": aggregate["m0"]["assigned"],
                "assigned_m1": aggregate["m1"]["assigned"],
                "coverage_change_pp": coverage_delta,
                "changed_documents": aggregate["changed_documents"],
                "partition_sha256": aggregate["partition_sha256_m0"],
                "blind_cases": len(blind["cases"]),
                "structural_effect": structural_effect,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
