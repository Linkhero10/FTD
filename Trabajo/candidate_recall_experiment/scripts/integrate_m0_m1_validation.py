from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd


EXPERIMENT_ROOT = Path(__file__).resolve().parents[1]
WORK_ROOT = EXPERIMENT_ROOT.parent
sys.path.insert(0, str(WORK_ROOT))

from shared.ftd_paths import FTDPaths  # noqa: E402

PATHS = FTDPaths.from_start(EXPERIMENT_ROOT)
PUBLIC_ROOT = PATHS.work
PACKAGE = PATHS.validation_package
POST = PATHS.m0_m1 / "sealed_review"
ARTIFACTS = EXPERIMENT_ROOT / "artifacts"
sys.path.insert(0, str(EXPERIMENT_ROOT / "src"))

from ftd_candidate_recall.m0_m1 import (  # noqa: E402
    agreement_metrics,
    integrate_cases,
    summarize_stratum,
)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def artifact(path: Path) -> dict:
    return {
        "path": str(path.resolve()),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
    }


def write_json(path: Path, payload: dict) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    paths = {
        "blind_sheet": PACKAGE / "16_M0_M1_BLIND_REVIEW_SHEET.json",
        "sealed_key": POST / "17_M0_M1_BLIND_KEY_DO_NOT_OPEN.json",
        "gpt_adjudication": PACKAGE / "RESPUESTA_FTD_GPT_5_6_2026_07_22.json",
        "claude_adjudication": PACKAGE / "RESPUESTA_FTD_CLAUDE_SONNET_5_2026_07_22.json",
        "gemini_historical_invalid": PACKAGE / "RESPUESTA_FTD_GEMINI_2026_07_22.json",
        "document_audit": PUBLIC_ROOT / "v2_m1_experimental" / "artifacts"
            / "13_M0_M1_DOCUMENT_LEVEL_CHANGES.csv",
        "aggregate_metrics": PUBLIC_ROOT / "v2_m1_experimental" / "artifacts"
            / "14_M0_M1_AGGREGATE_METRICS.json",
        "v1_assignments": PUBLIC_ROOT / "v1" / "outputs" / "selected" / "assignments.csv",
    }
    key = read_json(paths["sealed_key"])
    gpt = read_json(paths["gpt_adjudication"])
    claude = read_json(paths["claude_adjudication"])
    agreement = agreement_metrics(gpt, claude)
    if agreement != {
        "cases": 15,
        "agreements": 15,
        "agreement": 1.0,
        "cohen_kappa": 1.0,
    }:
        raise AssertionError(f"unexpected GPT/Claude agreement: {agreement}")

    audit = pd.read_csv(paths["document_audit"], dtype={"document_id": str})
    assignments = pd.read_csv(paths["v1_assignments"], dtype={"id": str})
    integrated, summary = integrate_cases(key, gpt, audit, assignments)
    aggregate = read_json(paths["aggregate_metrics"])
    summary.update(
        {
            "coverage_m0": float(aggregate["m0"]["coverage"]),
            "coverage_m1": float(aggregate["m1"]["coverage"]),
            "coverage_gain_percentage_points": float(
                aggregate["coverage_change_percentage_points"]
            ),
            "corpus_documents": int(aggregate["m0"]["documents"]),
            "partition_identical_bitwise": bool(
                aggregate["partition_identical_bitwise"]
            ),
            "margin_median_m0_all_documents": float(
                aggregate["m0"]["margin_distribution"]["p50"]
            ),
            "margin_median_m1_all_documents": float(
                aggregate["m1"]["margin_distribution"]["p50"]
            ),
            "margin_mean_m0_all_documents": float(
                aggregate["m0"]["margin_distribution"]["mean"]
            ),
            "margin_mean_m1_all_documents": float(
                aggregate["m1"]["margin_distribution"]["mean"]
            ),
        }
    )

    integrated["margin_m0"] = pd.to_numeric(integrated["margin_m0"])
    integrated["margin_m1"] = pd.to_numeric(integrated["margin_m1"])
    integrated["community_size"] = pd.to_numeric(integrated["community_size"]).astype(int)
    integrated["margin_m0_bin"] = pd.cut(
        integrated["margin_m0"],
        bins=[float("-inf"), 0.005, 0.010, 0.015, 0.020, float("inf")],
        labels=["<=.005", "(.005,.010]", "(.010,.015]", "(.015,.020]", ">.020"],
    )
    integrated["community_size_bin"] = pd.cut(
        integrated["community_size"],
        bins=[0, 19, 49, 99, 199, float("inf")],
        labels=["5-19", "20-49", "50-99", "100-199", "200+"],
    )
    strata = {
        "community": summarize_stratum(integrated, "candidate_community"),
        "support_exact": summarize_stratum(integrated, "community_size"),
        "margin_m0_bin": summarize_stratum(integrated, "margin_m0_bin"),
        "community_size_bin": summarize_stratum(integrated, "community_size_bin"),
    }
    result = {
        "schema_version": 1,
        "experiment": "FTD-Core M0/M1 external validation",
        "date": "2026-07-22",
        "scope": "Only the 15 documents whose decision changed from M0 abstention to M1 assignment.",
        "not_global_precision": True,
        "valid_adjudicators": ["GPT-5.6 Thinking", "Claude Sonnet 5"],
        "adjudicator_agreement": agreement,
        "invalid_historical_adjudicator": {
            "model": "Gemini",
            "valid_for_metrics": False,
            "reason": "Case-to-justification misalignment identified before integration.",
            **artifact(paths["gemini_historical_invalid"]),
        },
        "summary": summary,
        "interpretation": {
            "formal_inconsistency_corrected": True,
            "margin_scale_changed_radically": True,
            "m1_validated_for_production": False,
            "m1_promoted": False,
            "m0_and_m1_preserved_as_historical_artifacts": True,
            "permitted_claim": "M1 corrects the formal link-universe inconsistency but its 15 incremental assignments have 20% provisional precision.",
        },
        "stratified_results": strata,
        "cases": integrated.where(pd.notna(integrated), None).to_dict("records"),
        "sources": {name: artifact(path) for name, path in paths.items()},
    }
    output = ARTIFACTS / "M0_M1_EXTERNAL_VALIDATION_2026_07_22.json"
    write_json(output, result)

    low, high = summary["incremental_precision_wilson_95"]
    report = f"""# FTD-Core M0/M1 external validation

Date: 2026-07-22  
Status: closed provisional multi-AI validation; not human gold; not global FTD precision.

## Result

GPT-5.6 Thinking and Claude Sonnet 5 agreed on all 15 changed documents (agreement 100%; Cohen's kappa 1.00): 3 `asignacion_correcta` and 12 `asignacion_incorrecta`. Gemini is retained by hash as a historical artifact but excluded because its case justifications are visibly misaligned.

M1 incremental precision is **3/15 = 20.0%** (Wilson 95% CI: {low:.1%}-{high:.1%}). It introduced 12 incorrect assignments, gained 15 assigned documents ({summary['coverage_gain_percentage_points']:.3f} coverage points), and changed the number of correct decisions by **-9** relative to retaining M0 abstention for these cases.

## Scope

This is a census of the 15 M0-to-M1 changes, not a random sample of FTD documents and not an estimate of global precision. Results by community, support, M0 margin and community size are stored in the JSON; small stratum counts preclude generalization.

## Methodological conclusion

M1 corrects the formal inconsistency whereby Louvain used retained edges but margin used all generated links. It also changes the margin scale radically: the all-document median moves from {summary['margin_median_m0_all_documents']:.3f} to {summary['margin_median_m1_all_documents']:.3f}, and the mean from {summary['margin_mean_m0_all_documents']:.3f} to {summary['margin_mean_m1_all_documents']:.3f}. The raw partition remains identical.

The correction is technically coherent but is **not validated as a production configuration**. M1 with `min_margin=.02` must not be promoted. M0 and M1 remain immutable historical artifacts.
"""
    report_path = ARTIFACTS / "M0_M1_EXTERNAL_VALIDATION_REPORT_2026_07_22.md"
    report_path.write_text(report, encoding="utf-8")
    print(
        json.dumps(
            {
                "cases": agreement["cases"],
                "agreement": agreement["agreement"],
                "kappa": agreement["cohen_kappa"],
                "correct": summary["correct_assignments"],
                "incorrect": summary["errors_introduced"],
                "incremental_precision": summary["incremental_precision"],
                "net_correct_decision_change": summary["net_correct_decision_change"],
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
