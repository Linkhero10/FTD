from __future__ import annotations

from dataclasses import dataclass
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

