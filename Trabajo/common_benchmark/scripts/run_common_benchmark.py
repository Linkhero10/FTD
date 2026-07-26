from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ftd_hebra_benchmark.runner import run_benchmark  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the hash-activated FTD/HEBRA common benchmark."
    )
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--gold", type=Path, required=True)
    parser.add_argument("--ftd-assignments", type=Path, required=True)
    parser.add_argument("--hebra-assignments", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    result = run_benchmark(
        contract_path=args.contract,
        gold_path=args.gold,
        ftd_assignments_path=args.ftd_assignments,
        hebra_assignments_path=args.hebra_assignments,
        output_dir=args.output_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

