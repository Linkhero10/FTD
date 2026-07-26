# Common Benchmark Evaluator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a contract-blocked evaluator for frozen FTD K48 and future HEBRA v3 assignments without executing the real benchmark.

**Architecture:** Pure metric modules operate only on validated pandas tables. A contract layer validates one shared final-consensus gold by SHA-256 and explicitly maps HEBRA `subhilo_primario` to internal `subhilo_id`. The runner is the only I/O boundary and refuses to read assignments or create outputs while activation is blocked.

**Tech Stack:** Python 3.13, pandas, standard library, pytest.

---

### Task 1: Contracts and activation guard

**Files:**
- Create: `common_benchmark/config/common_benchmark_contract.json`
- Create: `common_benchmark/src/ftd_hebra_benchmark/__init__.py`
- Create: `common_benchmark/src/ftd_hebra_benchmark/contracts.py`
- Test: `common_benchmark/tests/test_contracts.py`
- Test: `common_benchmark/tests/test_runner_guard.py`

- [ ] Write synthetic tests requiring an explicit HEBRA source column, rejecting silent fallback, validating the final-consensus provenance hashes, rejecting individual-response provenance, and rejecting blocked activation.
- [ ] Run `python -m pytest common_benchmark/tests/test_contracts.py common_benchmark/tests/test_runner_guard.py -q` and verify collection/import failure because the package does not exist.
- [ ] Implement typed contract errors, SHA-256 helpers, gold validation, FTD/HEBRA assignment normalization, and activation validation.
- [ ] Run the same command and verify all contract tests pass.
- [ ] Commit only specification, plan, config and contract production files as `Add common benchmark contracts and guards`.

### Task 2: Pairwise metrics and diagnostics

**Files:**
- Create: `common_benchmark/src/ftd_hebra_benchmark/pairwise.py`
- Create: `common_benchmark/src/ftd_hebra_benchmark/diagnostics.py`
- Create: `common_benchmark/src/ftd_hebra_benchmark/containment.py`
- Create: `common_benchmark/src/ftd_hebra_benchmark/bcubed.py`
- Test: `common_benchmark/tests/test_pairwise.py`
- Test: `common_benchmark/tests/test_diagnostics.py`
- Test: `common_benchmark/tests/test_containment.py`
- Test: `common_benchmark/tests/test_bcubed.py`

- [ ] Write hand-calculated synthetic tests for pairwise confusion/F1, indeterminate sensitivity, coassignment, coverage, abstention, mutually exclusive false-fragmentation causes, overaggregation by gold category, directional containment, and the B-cubed exhaustive-label gate.
- [ ] Run the four test files and verify import failures for missing metric modules.
- [ ] Implement pure functions with no file access and no transitive closure.
- [ ] Run the four test files and verify all pass.
- [ ] Commit only metric production files as `Add common benchmark metrics`.

### Task 3: Blocked runner and CLI

**Files:**
- Create: `common_benchmark/src/ftd_hebra_benchmark/runner.py`
- Create: `common_benchmark/scripts/run_common_benchmark.py`
- Modify: `common_benchmark/tests/test_runner_guard.py`

- [ ] Add tests proving one shared gold object feeds both systems, every CLI path is required, a blocked contract creates no output directory, and B-cubed remains pending with pairwise-only gold.
- [ ] Run `python -m pytest common_benchmark/tests/test_runner_guard.py -q` and verify failure because runner/CLI behavior is missing.
- [ ] Implement orchestration, atomic future output writing and required CLI arguments. Activation validation must run before assignment reads.
- [ ] Run the runner tests and verify all pass without real artifacts.
- [ ] Commit runner and CLI only as `Add blocked common benchmark runner`.

### Task 4: Synthetic test suite

**Files:**
- Create: `common_benchmark/tests/conftest.py`
- Commit: all `common_benchmark/tests/test_*.py`
- Create: `common_benchmark/pytest.ini`

- [ ] Run `python -m pytest common_benchmark/tests -q` and verify the complete synthetic suite passes.
- [ ] Run existing `python -m pytest candidate_recall_experiment/tests v1/tests -q` and verify frozen FTD regression tests pass.
- [ ] Commit the synthetic tests and pytest configuration as `Add synthetic common benchmark tests`.

### Task 5: Documentation, manifest and lock

**Files:**
- Create: `common_benchmark/README.md`
- Create: `common_benchmark/COMMON_BENCHMARK_CODE_MANIFEST_2026_07_23.json`
- Create: `common_benchmark/COMMON_BENCHMARK_CODE_LOCK_2026_07_23.json`

- [ ] Document the blocked activation flow, schemas, future command shape and B-cubed limitation.
- [ ] Generate SHA-256 records for code, tests, config, design and plan without hashing real FTD/HEBRA outputs.
- [ ] Lock `benchmark_executed=false`, `expected_gold_sha256=null`, `recommended_k=48`, `ftd_modified=false`, `hebra_modified=false`, and the frozen crosswalk hashes.
- [ ] Parse all JSON, verify manifest hashes, run all 52 existing FTD tests plus the new suite, and confirm no benchmark output files exist.
- [ ] Commit documentation, manifest and lock as `Lock common benchmark evaluator package`.
- [ ] Push the five commits to `codex/ftd-candidate-recall`.
