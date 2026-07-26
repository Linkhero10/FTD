from __future__ import annotations

import argparse
import copy
import json
import sys
import time
from pathlib import Path

import pandas as pd


WORKSPACE = Path(__file__).resolve().parent
WORK_ROOT = WORKSPACE.parent
SRC = WORKSPACE / "src"
if str(WORK_ROOT) not in sys.path:
    sys.path.insert(0, str(WORK_ROOT))
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from shared.ftd_paths import FTDPaths  # noqa: E402

PROJECT_ROOT = FTDPaths.from_start(WORKSPACE).project

from ftd_core.contracts import load_frozen_inputs  # noqa: E402
from ftd_core.dashboard import build_dashboard  # noqa: E402
from ftd_core.metrics import (  # noqa: E402
    embedding_cluster_metrics,
    external_partition_diagnostics,
    stability_metrics,
    summarize_assignments,
)
from ftd_core.pipeline import build_signatures, run_pipeline_frames  # noqa: E402
from ftd_core.review import build_blind_pair_review  # noqa: E402
from ftd_core.trajectories import discover_trajectories, perturb_links  # noqa: E402


DEFAULT_CONFIG = WORKSPACE / "config" / "ftd_core_v1.json"


def _load(config_path: Path):
    return load_frozen_inputs(PROJECT_ROOT, config_path)


def command_validate(config_path: Path) -> int:
    _, _, _, _, audit = _load(config_path)
    print(json.dumps(audit, indent=2, ensure_ascii=False))
    return 0


def _variants(base: dict) -> list[tuple[str, dict]]:
    variants: list[tuple[str, dict]] = []

    def add(name: str, **changes):
        candidate = copy.deepcopy(base)
        candidate.update(changes)
        variants.append((name, candidate))

    add(
        "semantic_only",
        channels=[],
        strict_semantic=0.82,
        moderate_semantic=1.01,
        weights={"semantic": 0.95, "named": 0.0, "place": 0.0, "lexical": 0.0, "time": 0.05},
        minimum_edge_score=0.80,
    )
    add(
        "semantic_time_named",
        channels=["named"],
        weights={"semantic": 0.72, "named": 0.23, "place": 0.0, "lexical": 0.0, "time": 0.05},
        minimum_edge_score=0.62,
    )
    add(
        "semantic_time_places",
        channels=["places"],
        weights={"semantic": 0.72, "named": 0.0, "place": 0.23, "lexical": 0.0, "time": 0.05},
        minimum_edge_score=0.62,
    )
    add("full_components", mechanism="components")
    add("full_louvain")
    add("full_louvain_family_gate", family_gate=True)
    return variants


def command_sweep(config_path: Path) -> int:
    corpus, embeddings, families, base, input_audit = _load(config_path)
    sweep_root = WORKSPACE / "outputs" / "sweep"
    sweep_root.mkdir(parents=True, exist_ok=True)
    signatures = build_signatures(corpus, base)
    rows = []
    for name, config in _variants(base):
        started = time.perf_counter()
        output = sweep_root / name
        result = run_pipeline_frames(
            corpus,
            embeddings,
            families,
            config,
            output,
            precomputed_signatures=signatures,
        )
        row = {"run": name, **result["metrics"], "runtime_seconds": time.perf_counter() - started}
        rows.append(row)
        print(name, json.dumps(row, ensure_ascii=False))
    matrix = pd.DataFrame(rows)
    matrix.to_csv(WORKSPACE / "outputs" / "experiment_matrix.csv", index=False)
    (WORKSPACE / "outputs" / "input_audit.json").write_text(
        json.dumps(input_audit, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return 0


def command_run(config_path: Path) -> int:
    corpus, embeddings, families, config, input_audit = _load(config_path)
    output = WORKSPACE / "outputs" / "selected"
    started = time.perf_counter()
    result = run_pipeline_frames(corpus, embeddings, families, config, output)
    result["manifest"]["input_audit"] = input_audit
    result["manifest"]["runtime_seconds"] = time.perf_counter() - started
    (output / "manifest.json").write_text(
        json.dumps(result["manifest"], indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(result["metrics"], indent=2, ensure_ascii=False))
    return 0


def command_evaluate() -> int:
    sweep_root = WORKSPACE / "outputs" / "sweep"
    assignment_paths = sorted(sweep_root.glob("*/assignments.csv"))
    rows = []
    for left_index, left_path in enumerate(assignment_paths):
        left = pd.read_csv(left_path)
        for right_path in assignment_paths[left_index + 1 :]:
            right = pd.read_csv(right_path)
            rows.append(
                {
                    "left": left_path.parent.name,
                    "right": right_path.parent.name,
                    **stability_metrics(left, right),
                }
            )
    pd.DataFrame(rows).to_csv(WORKSPACE / "outputs" / "stability_pairs.csv", index=False)
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    return 0


def command_perturb(config_path: Path) -> int:
    corpus, embeddings, families, config, _ = _load(config_path)
    links = pd.read_csv(WORKSPACE / "outputs" / "sweep" / "full_louvain" / "links.csv")
    links_records = links.to_dict("records")
    ids = corpus["id"].astype(str).tolist()
    edge_tag = str(config["minimum_edge_score"]).replace(".", "p")
    root = WORKSPACE / "outputs" / f"perturbations_edge_{edge_tag}"
    root.mkdir(parents=True, exist_ok=True)
    runs = [
        ("seed_42", 42, 0.0, 42),
        ("seed_123", 123, 0.0, 42),
        ("seed_2024", 2024, 0.0, 42),
        ("edge_drop_05_seed42", 42, 0.05, 42),
        ("edge_drop_05_seed123", 123, 0.05, 123),
        ("edge_drop_05_seed2024", 2024, 0.05, 2024),
    ]
    assignments_by_run: dict[str, pd.DataFrame] = {}
    metric_rows = []
    for name, partition_seed, drop_fraction, drop_seed in runs:
        candidate_links = perturb_links(
            links_records,
            drop_fraction=drop_fraction,
            seed=drop_seed,
        )
        assignments = discover_trajectories(
            ids=ids,
            links=candidate_links,
            mechanism="louvain",
            minimum_edge_score=float(config["minimum_edge_score"]),
            min_support=int(config["min_support"]),
            min_margin=float(config["min_margin"]),
            seed=partition_seed,
        )
        metrics = summarize_assignments(assignments)
        metrics.update(embedding_cluster_metrics(assignments, embeddings, ids))
        metrics.update(external_partition_diagnostics(assignments, families))
        metrics.update(
            {
                "run": name,
                "partition_seed": partition_seed,
                "edge_drop_fraction": drop_fraction,
                "retained_links": len(candidate_links),
            }
        )
        output = root / name
        output.mkdir(parents=True, exist_ok=True)
        assignments.to_csv(output / "assignments.csv", index=False)
        (output / "metrics.json").write_text(
            json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        assignments_by_run[name] = assignments
        metric_rows.append(metrics)
        print(name, json.dumps(metrics, ensure_ascii=False))

    stability_rows = []
    names = list(assignments_by_run)
    for left_index, left_name in enumerate(names):
        for right_name in names[left_index + 1 :]:
            stability_rows.append(
                {
                    "left": left_name,
                    "right": right_name,
                    **stability_metrics(
                        assignments_by_run[left_name], assignments_by_run[right_name]
                    ),
                }
            )
    pd.DataFrame(metric_rows).to_csv(root / "metrics_by_run.csv", index=False)
    pd.DataFrame(stability_rows).to_csv(root / "stability_pairs.csv", index=False)
    return 0


def command_tune(config_path: Path) -> int:
    corpus, embeddings, families, config, _ = _load(config_path)
    links = pd.read_csv(WORKSPACE / "outputs" / "sweep" / "full_louvain" / "links.csv")
    links_records = links.to_dict("records")
    ids = corpus["id"].astype(str).tolist()
    rows = []
    for minimum_edge_score in [0.56, 0.59, 0.62, 0.65]:
        for min_margin in [0.00, 0.01, 0.02, 0.03]:
            assignments = discover_trajectories(
                ids=ids,
                links=links_records,
                mechanism="louvain",
                minimum_edge_score=minimum_edge_score,
                min_support=int(config["min_support"]),
                min_margin=min_margin,
                seed=123,
            )
            metrics = summarize_assignments(assignments)
            metrics.update(embedding_cluster_metrics(assignments, embeddings, ids))
            metrics.update(external_partition_diagnostics(assignments, families))
            metrics.update(
                {
                    "minimum_edge_score": minimum_edge_score,
                    "min_margin": min_margin,
                    "seed": 123,
                }
            )
            rows.append(metrics)
            print(json.dumps(metrics, ensure_ascii=False))
    frame = pd.DataFrame(rows)
    frame.to_csv(WORKSPACE / "outputs" / "threshold_sweep.csv", index=False)
    return 0


def command_dashboard() -> int:
    output = build_dashboard(WORKSPACE, PROJECT_ROOT, WORKSPACE / "dashboard" / "index.html")
    print(output)
    return 0


def command_review(config_path: Path) -> int:
    corpus, _, _, _, _ = _load(config_path)
    selected = WORKSPACE / "outputs" / "selected"
    assignments = pd.read_csv(selected / "assignments.csv", dtype={"id": str})
    links = pd.read_csv(
        selected / "links.csv", dtype={"source_id": str, "target_id": str}
    )
    blind, key = build_blind_pair_review(
        assignments,
        links,
        corpus,
        per_stratum=20,
        seed=20260722,
    )
    blind.to_csv(WORKSPACE / "outputs" / "human_review_blind.csv", index=False)
    private = WORKSPACE / "outputs" / "private"
    private.mkdir(parents=True, exist_ok=True)
    key.to_csv(private / "human_review_answer_key.csv", index=False)
    print(json.dumps({"blind_pairs": len(blind), "key_rows": len(key)}))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the isolated FTD-Core experiment")
    parser.add_argument(
        "command",
        choices=[
            "validate", "sweep", "run", "evaluate", "perturb", "tune", "dashboard", "review"
        ],
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = parser.parse_args()
    if args.command == "validate":
        return command_validate(args.config)
    if args.command == "sweep":
        return command_sweep(args.config)
    if args.command == "run":
        return command_run(args.config)
    if args.command == "perturb":
        return command_perturb(args.config)
    if args.command == "tune":
        return command_tune(args.config)
    if args.command == "dashboard":
        return command_dashboard()
    if args.command == "review":
        return command_review(args.config)
    return command_evaluate()


if __name__ == "__main__":
    raise SystemExit(main())
