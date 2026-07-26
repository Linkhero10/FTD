from __future__ import annotations

from dataclasses import dataclass
import csv
from pathlib import Path


VALIDATION_PACKAGE_NAME = "PAQUETE_VALIDACION_MULTI_IA_COMPLETO_2026_07_22"


def find_ftd_root(start: Path) -> Path:
    current = start.resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if candidate.name == "FTD" and (candidate / "_FARO").is_dir():
            return candidate
    raise RuntimeError(f"FTD root not found from {start}")


@dataclass(frozen=True)
class FTDPaths:
    root: Path

    @classmethod
    def from_start(cls, start: Path) -> "FTDPaths":
        return cls(root=find_ftd_root(start))

    @property
    def work(self) -> Path:
        return self.root / "Trabajo"

    @property
    def competition(self) -> Path:
        return self.root.parent

    @property
    def project(self) -> Path:
        return self.root.parents[3]

    @property
    def v1(self) -> Path:
        return self.work / "v1"

    @property
    def phase2(self) -> Path:
        return self.work / "phase2_replica"

    @property
    def m0_m1(self) -> Path:
        return self.work / "v2_m1_experimental"

    @property
    def validation_package(self) -> Path:
        return self.competition / VALIDATION_PACKAGE_NAME

    def resolve_historical_path(self, path: Path) -> Path:
        if path.is_file():
            return path
        source_names = {
            "gpt5.6sol",
            "gpt5.6sol_github_public",
            "gpt5.6sol_v1_postcompetition",
            "gpt5.6sol_v2_m1_experimental",
        }
        parts = path.parts
        source_index = next(
            (index for index, part in enumerate(parts) if part in source_names),
            None,
        )
        if source_index is None:
            raise FileNotFoundError(path)
        source_root = parts[source_index]
        source_relative = Path(*parts[source_index + 1 :]).as_posix()
        ledger = self.root / "Auditoria/migracion/source_to_canonical.csv"
        with ledger.open(newline="", encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                if (
                    row["source_root"] == source_root
                    and row["source_relative_path"] == source_relative
                ):
                    canonical = self.root / row["canonical_path"]
                    if canonical.is_file():
                        return canonical
                    break
        raise FileNotFoundError(path)
