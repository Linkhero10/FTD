import hashlib
import json

from audit_ftd import audit_manifest


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_audit_accepts_canonical_files_aliases_and_excluded_caches(tmp_path):
    canonical = tmp_path / "Trabajo" / "v1" / "result.json"
    canonical.parent.mkdir(parents=True)
    canonical.write_bytes(b"result\n")
    manifest = {
        "summary": {
            "source_files": 3,
            "canonical_files": 1,
            "aliases": 1,
            "excluded_caches": 1,
            "conflicts": 0,
        },
        "records": [
            {
                "status": "canonical_copy",
                "sha256": _sha(b"result\n"),
                "canonical_path": "Trabajo/v1/result.json",
            },
            {
                "status": "duplicate_alias",
                "sha256": _sha(b"result\n"),
                "canonical_path": "Trabajo/v1/result.json",
            },
            {"status": "excluded_cache", "sha256": "", "canonical_path": ""},
        ],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    result = audit_manifest(tmp_path, path)

    assert result["passed"] is True
    assert result["errors"] == []


def test_audit_rejects_hash_mismatch(tmp_path):
    canonical = tmp_path / "Trabajo" / "v1" / "result.json"
    canonical.parent.mkdir(parents=True)
    canonical.write_bytes(b"changed\n")
    manifest = {
        "summary": {
            "source_files": 1,
            "canonical_files": 1,
            "aliases": 0,
            "excluded_caches": 0,
            "conflicts": 0,
        },
        "records": [
            {
                "status": "canonical_copy",
                "sha256": _sha(b"original\n"),
                "canonical_path": "Trabajo/v1/result.json",
            }
        ],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    result = audit_manifest(tmp_path, path)

    assert result["passed"] is False
    assert result["errors"][0]["code"] == "hash_mismatch"


def test_audit_accepts_explicit_path_only_transformation(tmp_path):
    canonical = tmp_path / "Trabajo" / "v1" / "runner.py"
    canonical.parent.mkdir(parents=True)
    canonical.write_bytes(b"new path resolver\n")
    old_hash = _sha(b"old absolute path\n")
    new_hash = _sha(b"new path resolver\n")
    manifest = {
        "summary": {
            "source_files": 1,
            "canonical_files": 1,
            "aliases": 0,
            "excluded_caches": 0,
            "conflicts": 0,
        },
        "records": [
            {
                "status": "canonical_copy",
                "sha256": old_hash,
                "canonical_path": "Trabajo/v1/runner.py",
            }
        ],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    transformations = {
        "Trabajo/v1/runner.py": {
            "before_sha256": old_hash,
            "after_sha256": new_hash,
            "change_class": "path_only_compatibility",
        }
    }

    result = audit_manifest(tmp_path, path, transformations=transformations)

    assert result["passed"] is True
    assert result["authorized_transformations"] == 1


def test_audit_rejects_summary_count_drift(tmp_path):
    manifest = {
        "summary": {
            "source_files": 2,
            "canonical_files": 0,
            "aliases": 0,
            "excluded_caches": 0,
            "conflicts": 0,
        },
        "records": [],
    }
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")

    result = audit_manifest(tmp_path, path)

    assert result["passed"] is False
    assert any(error["code"] == "source_count_mismatch" for error in result["errors"])
