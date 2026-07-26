from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit_manifest(
    root: Path, manifest_path: Path, transformations: dict | None = None
) -> dict:
    payload = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    records = payload.get("records", [])
    summary = payload.get("summary", {})
    errors: list[dict] = []
    transformations = transformations or {}
    authorized_transformations = 0
    counts = Counter(record.get("status") for record in records)

    if summary.get("source_files") != len(records):
        errors.append(
            {
                "code": "source_count_mismatch",
                "expected": summary.get("source_files"),
                "actual": len(records),
            }
        )

    expected_counts = {
        "canonical_files": counts["canonical_copy"]
        + counts["preserved_path_conflict"],
        "aliases": counts["duplicate_alias"],
        "excluded_caches": counts["excluded_cache"],
        "conflicts": counts["preserved_path_conflict"],
    }
    for field, actual in expected_counts.items():
        if summary.get(field) != actual:
            errors.append(
                {
                    "code": "summary_count_mismatch",
                    "field": field,
                    "expected": summary.get(field),
                    "actual": actual,
                }
            )

    checked: set[tuple[str, str]] = set()
    for record in records:
        if record.get("status") == "excluded_cache":
            continue
        canonical_path = record.get("canonical_path", "")
        expected_hash = record.get("sha256", "")
        key = (canonical_path, expected_hash)
        if key in checked:
            continue
        checked.add(key)
        path = root / canonical_path
        if not path.is_file():
            errors.append(
                {"code": "missing_canonical_file", "path": canonical_path}
            )
            continue
        actual_hash = sha256_file(path)
        if actual_hash != expected_hash:
            transformation = transformations.get(canonical_path, {})
            if (
                transformation.get("before_sha256") == expected_hash
                and transformation.get("after_sha256") == actual_hash
                and transformation.get("change_class") == "path_only_compatibility"
            ):
                authorized_transformations += 1
                continue
            errors.append(
                {
                    "code": "hash_mismatch",
                    "path": canonical_path,
                    "expected": expected_hash,
                    "actual": actual_hash,
                }
            )

    return {
        "schema_version": 1,
        "passed": not errors,
        "records": len(records),
        "unique_canonical_hash_paths_checked": len(checked),
        "counts": dict(sorted(counts.items())),
        "authorized_transformations": authorized_transformations,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit FTD migration hashes")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--transformations", type=Path)
    args = parser.parse_args()
    manifest = args.manifest or (
        args.root / "Auditoria/migracion/PRE_MIGRATION_SOURCE_MANIFEST.json"
    )
    transformations = None
    if args.transformations:
        payload = json.loads(args.transformations.read_text(encoding="utf-8-sig"))
        transformations = payload.get("transformations", payload)
    result = audit_manifest(args.root, manifest, transformations=transformations)
    encoded = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
