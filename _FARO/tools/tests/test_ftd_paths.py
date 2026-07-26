from pathlib import Path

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

