from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


SOURCE_NAMES = (
    "gpt5.6sol_github_public",
    "gpt5.6sol",
    "gpt5.6sol_v1_postcompetition",
    "gpt5.6sol_v2_m1_experimental",
)

CACHE_PARTS = {".pytest_cache", "__pycache__", ".playwright-cli"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_cache_path(relative_path: Path) -> bool:
    return bool(CACHE_PARTS.intersection(relative_path.parts)) or (
        relative_path.suffix == ".pyc"
    )


def classify_destination(source_name: str, relative_path: Path) -> Path:
    if source_name == "gpt5.6sol":
        return Path("Trabajo/v1") / relative_path

    if source_name == "gpt5.6sol_v2_m1_experimental":
        return Path("Trabajo/v2_m1_experimental/code") / relative_path

    if source_name == "gpt5.6sol_v1_postcompetition":
        prefix = relative_path.name.split("_", 1)[0]
        if prefix in {"12", "13", "14", "15", "18", "19"}:
            return Path("Trabajo/v2_m1_experimental/artifacts") / relative_path
        if prefix in {"16", "17"}:
            return Path("Trabajo/v2_m1_experimental/sealed_review") / relative_path
        return Path("Trabajo/phase2_replica") / relative_path

    if source_name != "gpt5.6sol_github_public":
        raise ValueError(f"Unknown source root: {source_name}")

    first = relative_path.parts[0]
    rest = Path(*relative_path.parts[1:]) if len(relative_path.parts) > 1 else None
    if first in {
        "v1",
        "phase2_replica",
        "v2_m1_experimental",
        "candidate_recall_experiment",
        "common_benchmark",
    }:
        return Path("Trabajo") / first / rest if rest else Path("Trabajo") / first
    if first == "entrega_ftd_para_revision":
        return Path("Productos") / relative_path
    if relative_path == Path("README.md"):
        return Path("Auditoria/publicacion_historica/README_GITHUB_2026_07_23.md")
    return Path("Auditoria/publicacion_historica") / relative_path


def iter_source_files(source_root: Path) -> Iterable[tuple[Path, Path]]:
    runtime_roots = {
        "v1",
        "phase2_replica",
        "v2_m1_experimental",
        "candidate_recall_experiment",
        "common_benchmark",
    }

    def sort_key(item: Path) -> tuple[int, str]:
        relative = item.relative_to(source_root)
        first = relative.parts[0] if relative.parts else ""
        if source_root.name == "gpt5.6sol_github_public":
            priority = 0 if first in runtime_roots else 2 if first == "entrega_ftd_para_revision" else 1
        else:
            priority = 0
        return priority, relative.as_posix().lower()

    for path in sorted(source_root.rglob("*"), key=sort_key):
        if not path.is_file() or ".git" in path.relative_to(source_root).parts:
            continue
        yield path, path.relative_to(source_root)


def _conflict_destination(target: Path, source_name: str, relative_path: Path) -> Path:
    candidate = target / "Auditoria/migracion/conflictos" / source_name / relative_path
    if not candidate.exists():
        return candidate
    index = 2
    while True:
        alternative = candidate.with_name(f"{candidate.name}.collision-{index}")
        if not alternative.exists():
            return alternative
        index += 1


def _write_manifests(target: Path, records: list[dict], summary: dict) -> None:
    audit = target / "Auditoria/migracion"
    audit.mkdir(parents=True, exist_ok=True)
    fields = [
        "source_root",
        "source_relative_path",
        "source_size",
        "sha256",
        "status",
        "intended_destination",
        "canonical_path",
    ]
    with (audit / "source_to_canonical.csv").open(
        "w", newline="", encoding="utf-8"
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    aliases = [record for record in records if record["status"] == "duplicate_alias"]
    with (audit / "path_aliases.csv").open(
        "w", newline="", encoding="utf-8"
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(aliases)
    manifest = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "hash_algorithm": "sha256",
        "summary": {key: value for key, value in summary.items() if key != "records"},
        "records": records,
    }
    (audit / "PRE_MIGRATION_SOURCE_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )


def migrate_sources(
    source_roots: list[Path], target: Path, write_manifests: bool = True
) -> dict:
    records: list[dict] = []
    canonical_by_hash: dict[str, Path] = {}
    canonical_files = aliases = caches = conflicts = 0

    for source_root in source_roots:
        if source_root.name not in SOURCE_NAMES:
            raise ValueError(f"Unexpected source directory: {source_root}")
        for source_path, relative_path in iter_source_files(source_root):
            intended = classify_destination(source_root.name, relative_path)
            base_record = {
                "source_root": source_root.name,
                "source_relative_path": relative_path.as_posix(),
                "source_size": source_path.stat().st_size,
                "sha256": "",
                "status": "",
                "intended_destination": intended.as_posix(),
                "canonical_path": "",
            }
            if is_cache_path(relative_path):
                base_record["status"] = "excluded_cache"
                records.append(base_record)
                caches += 1
                continue

            digest = sha256_file(source_path)
            base_record["sha256"] = digest
            if digest in canonical_by_hash:
                base_record["status"] = "duplicate_alias"
                base_record["canonical_path"] = canonical_by_hash[digest].as_posix()
                records.append(base_record)
                aliases += 1
                continue

            destination = target / intended
            if destination.exists() and sha256_file(destination) != digest:
                destination = _conflict_destination(target, source_root.name, relative_path)
                base_record["status"] = "preserved_path_conflict"
                conflicts += 1
            else:
                base_record["status"] = "canonical_copy"

            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_path, destination)
            canonical_relative = destination.relative_to(target)
            canonical_by_hash[digest] = canonical_relative
            base_record["canonical_path"] = canonical_relative.as_posix()
            records.append(base_record)
            canonical_files += 1

    summary = {
        "source_files": len(records),
        "canonical_files": canonical_files,
        "aliases": aliases,
        "excluded_caches": caches,
        "conflicts": conflicts,
        "records": records,
    }
    if write_manifests:
        _write_manifests(target, records, summary)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Migrate FTD trees into FARO V4")
    parser.add_argument("--competition-root", required=True, type=Path)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    if not args.execute:
        parser.error("--execute is required; migration is never implicit")
    roots = [args.competition_root / name for name in SOURCE_NAMES]
    missing = [str(path) for path in roots if not path.is_dir()]
    if missing:
        parser.error(f"missing source roots: {missing}")
    summary = migrate_sources(roots, args.target)
    print(json.dumps({key: value for key, value in summary.items() if key != "records"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
