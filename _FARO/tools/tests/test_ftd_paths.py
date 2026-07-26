from pathlib import Path
import csv

from shared.ftd_paths import FTDPaths, find_ftd_root


def test_finds_ftd_root_from_nested_work_file(tmp_path):
    root = tmp_path / "competition" / "FTD"
    nested = root / "Trabajo" / "candidate_recall_experiment" / "scripts"
    (root / "_FARO").mkdir(parents=True)
    nested.mkdir(parents=True)

    assert find_ftd_root(nested) == root


def test_resolves_runtime_and_external_dependencies_from_ftd_root(tmp_path):
    project = tmp_path / "project"
    competition = project / "09_metodologia" / "models" / "competition"
    root = competition / "FTD"
    (root / "_FARO").mkdir(parents=True)
    paths = FTDPaths.from_start(root / "Trabajo" / "v1")

    assert paths.root == root
    assert paths.competition == competition
    assert paths.project == project
    assert paths.v1 == root / "Trabajo" / "v1"
    assert paths.m0_m1 == root / "Trabajo" / "v2_m1_experimental"
    assert paths.validation_package == (
        competition / "PAQUETE_VALIDACION_MULTI_IA_COMPLETO_2026_07_22"
    )


def test_rejects_paths_outside_an_ftd_project(tmp_path):
    try:
        find_ftd_root(Path(tmp_path))
    except RuntimeError as exc:
        assert "FTD root" in str(exc)
    else:
        raise AssertionError("path outside FTD was accepted")


def test_resolves_removed_legacy_path_through_migration_ledger(tmp_path):
    root = tmp_path / "competition" / "FTD"
    (root / "_FARO").mkdir(parents=True)
    canonical = root / "Trabajo" / "v1" / "result.json"
    canonical.parent.mkdir(parents=True)
    canonical.write_text("result", encoding="utf-8")
    ledger = root / "Auditoria" / "migracion" / "source_to_canonical.csv"
    ledger.parent.mkdir(parents=True)
    with ledger.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "source_root",
                "source_relative_path",
                "canonical_path",
            ],
        )
        writer.writeheader()
        writer.writerow(
            {
                "source_root": "gpt5.6sol_github_public",
                "source_relative_path": "v1/result.json",
                "canonical_path": "Trabajo/v1/result.json",
            }
        )
    historical = (
        tmp_path
        / "old"
        / "gpt5.6sol_github_public"
        / "v1"
        / "result.json"
    )

    paths = FTDPaths.from_start(root)

    assert paths.resolve_historical_path(historical) == canonical
