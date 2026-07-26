from pathlib import Path

from migrate_ftd import SOURCE_NAMES, classify_destination, is_cache_path, migrate_sources


def test_published_frozen_workspace_has_canonical_precedence():
    assert SOURCE_NAMES[0] == "gpt5.6sol_github_public"


def test_classifies_original_workspaces_into_stable_runtime_layout():
    assert classify_destination("gpt5.6sol", Path("src/core.py")) == Path(
        "Trabajo/v1/src/core.py"
    )
    assert classify_destination(
        "gpt5.6sol_v2_m1_experimental", Path("tests/test_experiment.py")
    ) == Path("Trabajo/v2_m1_experimental/code/tests/test_experiment.py")


def test_classifies_postcompetition_files_by_methodological_role():
    assert classify_destination(
        "gpt5.6sol_v1_postcompetition", Path("08_PHASE2_REPORT.md")
    ) == Path("Trabajo/phase2_replica/08_PHASE2_REPORT.md")
    assert classify_destination(
        "gpt5.6sol_v1_postcompetition", Path("14_M0_M1_METRICS.json")
    ) == Path("Trabajo/v2_m1_experimental/artifacts/14_M0_M1_METRICS.json")
    assert classify_destination(
        "gpt5.6sol_v1_postcompetition", Path("17_M0_M1_BLIND_KEY_DO_NOT_OPEN.json")
    ) == Path(
        "Trabajo/v2_m1_experimental/sealed_review/17_M0_M1_BLIND_KEY_DO_NOT_OPEN.json"
    )


def test_classifies_public_components_without_preserving_nested_project_root():
    assert classify_destination(
        "gpt5.6sol_github_public", Path("candidate_recall_experiment/tests/test_x.py")
    ) == Path("Trabajo/candidate_recall_experiment/tests/test_x.py")
    assert classify_destination(
        "gpt5.6sol_github_public", Path("entrega_ftd_para_revision/README.md")
    ) == Path("Productos/entrega_ftd_para_revision/README.md")


def test_marks_only_non_evidentiary_runtime_caches():
    assert is_cache_path(Path("src/__pycache__/module.pyc"))
    assert is_cache_path(Path(".pytest_cache/v/cache/nodeids"))
    assert is_cache_path(Path(".playwright-cli/browser-state.json"))
    assert not is_cache_path(Path("outputs/final_manifest.json"))


def test_migration_keeps_one_canonical_copy_and_records_alias(tmp_path):
    first = tmp_path / "gpt5.6sol"
    public = tmp_path / "gpt5.6sol_github_public"
    target = tmp_path / "FTD"
    (first / "src").mkdir(parents=True)
    (public / "v1" / "src").mkdir(parents=True)
    (first / "src" / "same.py").write_bytes(b"same bytes\n")
    (public / "v1" / "src" / "same.py").write_bytes(b"same bytes\n")

    result = migrate_sources(
        source_roots=[first, public],
        target=target,
        write_manifests=False,
    )

    assert (target / "Trabajo/v1/src/same.py").read_bytes() == b"same bytes\n"
    assert result["canonical_files"] == 1
    assert result["aliases"] == 1
    assert result["records"][1]["status"] == "duplicate_alias"


def test_public_runtime_copy_precedes_identical_delivery_copy(tmp_path):
    public = tmp_path / "gpt5.6sol_github_public"
    target = tmp_path / "FTD"
    runtime = public / "v1" / "config"
    delivery = public / "entrega_ftd_para_revision" / "v1" / "config"
    runtime.mkdir(parents=True)
    delivery.mkdir(parents=True)
    (runtime / "selected.json").write_bytes(b"frozen\n")
    (delivery / "selected.json").write_bytes(b"frozen\n")

    result = migrate_sources(
        source_roots=[public],
        target=target,
        write_manifests=False,
    )

    assert (target / "Trabajo/v1/config/selected.json").is_file()
    assert not (
        target / "Productos/entrega_ftd_para_revision/v1/config/selected.json"
    ).exists()
    delivery_record = next(
        record
        for record in result["records"]
        if record["source_relative_path"].startswith("entrega_ftd_para_revision")
    )
    assert delivery_record["canonical_path"] == "Trabajo/v1/config/selected.json"


def test_migration_preserves_conflicting_bytes_in_audited_conflict_path(tmp_path):
    first = tmp_path / "gpt5.6sol"
    public = tmp_path / "gpt5.6sol_github_public"
    target = tmp_path / "FTD"
    (first / "src").mkdir(parents=True)
    (public / "v1" / "src").mkdir(parents=True)
    (first / "src" / "core.py").write_bytes(b"current\n")
    (public / "v1" / "src" / "core.py").write_bytes(b"published\n")

    result = migrate_sources(
        source_roots=[first, public],
        target=target,
        write_manifests=False,
    )

    conflict = target / (
        "Auditoria/migracion/conflictos/gpt5.6sol_github_public/v1/src/core.py"
    )
    assert (target / "Trabajo/v1/src/core.py").read_bytes() == b"current\n"
    assert conflict.read_bytes() == b"published\n"
    assert result["conflicts"] == 1
