from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import pandas as pd
import sys


HERE = Path(__file__).resolve().parent
WORK_ROOT = HERE.parent
sys.path.insert(0, str(WORK_ROOT))

from shared.ftd_paths import FTDPaths

V1 = FTDPaths.from_start(HERE).v1
ADJUDICATION = V1 / "validacion" / "FTD_CORE_EXPERT_AI_ADJUDICATION_BLIND.csv"
KEY = V1 / "outputs" / "private" / "human_review_answer_key.csv"
BLIND = V1 / "outputs" / "human_review_blind.csv"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wilson(successes: int, total: int, z: float = 1.959963984540054) -> dict:
    if total == 0:
        return {"successes": successes, "total": total, "rate": None, "ci95": [None, None]}
    rate = successes / total
    denominator = 1 + z * z / total
    centre = (rate + z * z / (2 * total)) / denominator
    spread = z * math.sqrt(rate * (1 - rate) / total + z * z / (4 * total * total)) / denominator
    return {
        "successes": successes,
        "total": total,
        "rate": rate,
        "ci95": [max(0.0, centre - spread), min(1.0, centre + spread)],
        "interval": "Wilson 95%",
    }


def classify(row: pd.Series) -> str:
    stratum = row["sample_stratum"]
    verdict = row["expert_ai_verdict"]
    if verdict == "indeterminado":
        return f"{stratum}_indeterminate"
    if stratum == "internal":
        if verdict == "mismo_proceso":
            return "internal_identity_supported"
        if verdict == "relacionado":
            return "false_positive_related_mixing"
        return "false_positive_nonrelated_mixing"
    if stratum == "boundary":
        if verdict == "mismo_proceso":
            return "false_negative_fragmentation"
        if verdict == "relacionado":
            return "boundary_related_not_identity"
        return "boundary_clean_nonrelated"
    if verdict in {"mismo_proceso", "pertenece_a_un_proceso"}:
        return "overabstention_belongs_to_process"
    if verdict == "aislado_correcto":
        return "abstention_explicitly_correct_isolation"
    if verdict == "relacionado":
        return "abstention_related_not_identity"
    return "abstention_nonrelated_pair_not_proven_isolation"


def main() -> None:
    adjudication = pd.read_csv(ADJUDICATION)
    key = pd.read_csv(KEY, dtype={"source_id": str, "target_id": str})
    blind = pd.read_csv(BLIND, dtype={"source_id": str, "target_id": str})
    assert len(adjudication) == 60 == len(key)
    assert adjudication["review_item_id"].is_unique and key["review_item_id"].is_unique
    assert set(adjudication["review_item_id"]) == set(key["review_item_id"])
    assert set(adjudication["blind_at_decision"].astype(str).str.lower()) == {"true"}
    assert set(adjudication["evidence_layer"]) == {"independent_expert_ai_adjudication"}

    columns = [
        "review_item_id", "source_id", "target_id", "sample_stratum", "system_relation",
        "trajectory_id_a", "trajectory_id_b", "score",
    ]
    context = [
        "review_item_id", "titulo_a", "titulo_b", "fecha_iso_a", "fecha_iso_b",
        "fuente_a", "fuente_b",
    ]
    integrated = adjudication.merge(key[columns], on="review_item_id", validate="one_to_one")
    integrated = integrated.merge(blind[context], on="review_item_id", validate="one_to_one")
    integrated["determinate"] = integrated["expert_ai_verdict"] != "indeterminado"
    integrated["strict_identity_positive"] = integrated["expert_ai_verdict"] == "mismo_proceso"
    integrated["error_class"] = integrated.apply(classify, axis=1)
    integrated.sort_values("review_item_id").to_csv(HERE / "01_integrated_adjudication.csv", index=False)

    counts = pd.crosstab(integrated["sample_stratum"], integrated["expert_ai_verdict"])
    counts.to_csv(HERE / "02_counts_by_stratum.csv")

    internal = integrated[integrated["sample_stratum"] == "internal"]
    boundary = integrated[integrated["sample_stratum"] == "boundary"]
    abstention = integrated[integrated["sample_stratum"] == "abstention"]
    evaluated = integrated[integrated["sample_stratum"].isin(["internal", "boundary"])]

    def determinate(frame: pd.DataFrame) -> pd.DataFrame:
        return frame[frame["determinate"]]

    primary = {
        "internal_strict_identity": wilson(
            int((determinate(internal)["expert_ai_verdict"] == "mismo_proceso").sum()),
            len(determinate(internal)),
        ),
        "internal_related_mixing": wilson(
            int((determinate(internal)["expert_ai_verdict"] == "relacionado").sum()),
            len(determinate(internal)),
        ),
        "boundary_strict_nonidentity": wilson(
            int((determinate(boundary)["expert_ai_verdict"] != "mismo_proceso").sum()),
            len(determinate(boundary)),
        ),
        "boundary_clean_nonrelated": wilson(
            int((determinate(boundary)["expert_ai_verdict"] == "no_relacionado").sum()),
            len(determinate(boundary)),
        ),
        "fragmentation": wilson(
            int((determinate(boundary)["expert_ai_verdict"] == "mismo_proceso").sum()),
            len(determinate(boundary)),
        ),
        "overabstention_strict_identity": wilson(
            int((determinate(abstention)["expert_ai_verdict"] == "mismo_proceso").sum()),
            len(determinate(abstention)),
        ),
        "abstention_related": wilson(
            int((determinate(abstention)["expert_ai_verdict"] == "relacionado").sum()),
            len(determinate(abstention)),
        ),
        "nonabstained_strict_binary_accuracy": wilson(
            int(((determinate(evaluated)["sample_stratum"] == "internal") &
                 (determinate(evaluated)["expert_ai_verdict"] == "mismo_proceso")).sum() +
                (((determinate(evaluated)["sample_stratum"] == "boundary") &
                  (determinate(evaluated)["expert_ai_verdict"] != "mismo_proceso")).sum())),
            len(determinate(evaluated)),
        ),
        "nonabstained_clean_exact_rate": wilson(
            int(((determinate(evaluated)["sample_stratum"] == "internal") &
                 (determinate(evaluated)["expert_ai_verdict"] == "mismo_proceso")).sum() +
                (((determinate(evaluated)["sample_stratum"] == "boundary") &
                  (determinate(evaluated)["expert_ai_verdict"] == "no_relacionado")).sum())),
            len(determinate(evaluated)),
        ),
    }

    sensitivity = {}
    for name, metric in primary.items():
        frame = evaluated
        if name.startswith("internal"):
            frame = internal
        elif name.startswith("boundary") or name == "fragmentation":
            frame = boundary
        elif name.startswith("overabstention") or name.startswith("abstention"):
            frame = abstention
        sensitivity[name] = wilson(metric["successes"], len(frame))

    result = {
        "schema_version": 1,
        "evidence_class": "independent_expert_ai_adjudication",
        "human_validation": False,
        "strict_positive_definition": "mismo_proceso only",
        "related_policy": "reported separately; never a clean success",
        "indeterminate_policy": {
            "primary": "excluded from denominator",
            "sensitivity": "included as error",
            "observed_count": int((integrated["expert_ai_verdict"] == "indeterminado").sum()),
        },
        "isolation_policy": {
            "explicit_aislado_correcto": int((integrated["expert_ai_verdict"] == "aislado_correcto").sum()),
            "explicit_pertenece_a_un_proceso": int((integrated["expert_ai_verdict"] == "pertenece_a_un_proceso").sum()),
            "same_process_abstention_proxy": int(((integrated["sample_stratum"] == "abstention") & (integrated["expert_ai_verdict"] == "mismo_proceso")).sum()),
            "warning": "no_relacionado for one sampled pair does not prove aislado_correcto",
        },
        "source_hashes": {
            "adjudication_csv": sha256(ADJUDICATION),
            "sealed_key": sha256(KEY),
            "blind_sample": sha256(BLIND),
        },
        "counts_by_stratum": counts.fillna(0).astype(int).to_dict(orient="index"),
        "primary_metrics": primary,
        "indeterminate_as_error_sensitivity": sensitivity,
        "error_counts": integrated["error_class"].value_counts().to_dict(),
        "frozen_model": {
            "name": "FTD-Core v1",
            "published_commit": "8391b83",
            "parameters_changed": False,
            "clustering_changed": False,
        },
    }
    (HERE / "03_v1_performance_metrics.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
