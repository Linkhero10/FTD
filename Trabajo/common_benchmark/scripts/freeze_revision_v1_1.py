from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
MANIFEST = ROOT / "COMMON_BENCHMARK_CODE_MANIFEST_V1_1_2026_07_26.json"
LOCK = ROOT / "COMMON_BENCHMARK_CODE_LOCK_V1_1_2026_07_26.json"
FILES = [
    ROOT / "README.md",
    ROOT / "src/ftd_hebra_benchmark/diagnostics.py",
    ROOT / "src/ftd_hebra_benchmark/runner.py",
    ROOT / "tests/test_diagnostics.py",
    REPO / "Auditoria/comparabilidad/ADDENDUM_ABSTENCION_NO_COMPARABLE_2026_07_26.md",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    artifacts = {
        path.relative_to(REPO).as_posix(): {
            "bytes": path.stat().st_size,
            "sha256": sha(path),
        }
        for path in FILES
    }
    MANIFEST.write_text(json.dumps({
        "schema_version": "1.1",
        "generated_on": "2026-07-26",
        "benchmark_executed": False,
        "revision_scope": "abstention_construct_guard_only",
        "artifacts": artifacts,
    }, indent=2) + "\n", encoding="utf-8")
    LOCK.write_text(json.dumps({
        "schema_version": "1.1",
        "manifest_path": MANIFEST.name,
        "manifest_sha256": sha(MANIFEST),
        "benchmark_executed": False,
        "ftd_k48_modified": False,
        "hebra_outputs_modified": False,
        "published_crosswalk_modified": False,
        "gold_present": False,
        "abstention_rates_directly_comparable": False,
        "empirical_winner_claimed": False,
    }, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
