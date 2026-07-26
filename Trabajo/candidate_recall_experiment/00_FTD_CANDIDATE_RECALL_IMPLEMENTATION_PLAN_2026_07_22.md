# FTD Candidate Recall Experiment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the M0/M1 external validation and test whether FTD-Core loses true process pairs in KNN candidate generation at K=48, 96, and 192, with a separate K48 plus strong-referent union.

**Architecture:** Preserve `v1/` and `v2_m1_experimental/` byte-for-byte. A new isolated package imports the frozen v1 scoring and trajectory functions, constructs a pair universe from pre-existing blind sheets before labels are merged, computes one K192 neighbor matrix, derives nested K conditions, and writes immutable analysis artifacts with source hashes. K experiments use frozen M0 assignment semantics because M1 is not validated for production.

**Tech Stack:** Python 3.13, pandas, NumPy, scikit-learn, NetworkX, pytest.

---

### Task 1: Freeze boundaries and test contracts

**Files:**
- Create: `candidate_recall_experiment/tests/test_gold.py`
- Create: `candidate_recall_experiment/tests/test_experiment.py`
- Create: `candidate_recall_experiment/pytest.ini`

- [ ] Write failing tests for pair-universe construction without adjudication fields, exact ID integrity, lock-before-ranking, nested K candidates, K-only config changes, reference-union superset behavior, causal failure stages, deterministic metrics, and v1 source hashes.
- [ ] Run `python -m pytest candidate_recall_experiment/tests -q` and confirm failure because the package does not exist.

### Task 2: Build and lock the recall benchmark

**Files:**
- Create: `candidate_recall_experiment/src/ftd_candidate_recall/gold.py`
- Create: `candidate_recall_experiment/src/ftd_candidate_recall/__init__.py`
- Create: `candidate_recall_experiment/scripts/build_candidate_recall_gold.py`
- Generate: `candidate_recall_experiment/artifacts/CANDIDATE_RECALL_GOLD.json`
- Generate: `candidate_recall_experiment/artifacts/CANDIDATE_RECALL_GOLD_LOCK_2026_07_22.json`

- [ ] Build the pair universe deterministically from all 104 HEBRA blind pairs and all 60 target-representative pairs in the FTD M0/M1 blind sheet.
- [ ] Hash and freeze the unlabeled universe before importing adjudications.
- [ ] Merge GPT/Claude consensus labels; preserve disagreements as `indeterminado`.
- [ ] Use pair-level process labels for FTD sheet pairs based on explicit objects in the full supplied texts; do not consult KNN output.
- [ ] Record `expert_ai_provisional`, never human gold.

### Task 3: Integrate M0/M1 external validation

**Files:**
- Create: `candidate_recall_experiment/src/ftd_candidate_recall/m0_m1.py`
- Create: `candidate_recall_experiment/scripts/integrate_m0_m1_validation.py`
- Generate: `candidate_recall_experiment/artifacts/M0_M1_EXTERNAL_VALIDATION_2026_07_22.json`
- Generate: `candidate_recall_experiment/artifacts/M0_M1_EXTERNAL_VALIDATION_REPORT_2026_07_22.md`

- [ ] Verify exact 15-case identity and 100% GPT/Claude agreement.
- [ ] Exclude Gemini from valid adjudicators while hashing it as historical evidence.
- [ ] Join the sealed key and document audit.
- [ ] Calculate incremental precision, Wilson 95% interval, errors introduced, coverage gain, net correct-decision change, and stratified results by community, support, margin, and size.
- [ ] State that M1 fixes a formal inconsistency and radically rescales margins but is not a validated production configuration.

### Task 4: Implement candidate and reference instrumentation

**Files:**
- Create: `candidate_recall_experiment/src/ftd_candidate_recall/candidates.py`
- Create: `candidate_recall_experiment/src/ftd_candidate_recall/referents.py`
- Create: `candidate_recall_experiment/src/ftd_candidate_recall/runner.py`

- [ ] Compute exact directional KNN ranks once through K192.
- [ ] Derive nested K48, K96, and K192 candidate sets without changing any other parameter.
- [ ] Evaluate frozen v1 scoring, time window, `.58` edge threshold, Louvain, support 5, margin `.02`, and seed 123.
- [ ] Extract only typed high-precision referents: named projects/installations, salares, named agreements, named consultations, docket identifiers, and company-plus-territory combinations.
- [ ] Form `K48 union referents` without deleting K48 candidates.
- [ ] Run tests and confirm K48 reproduces frozen links and assignments.

### Task 5: Execute failure funnel, cost, contamination, and stability

**Files:**
- Create: `candidate_recall_experiment/src/ftd_candidate_recall/metrics.py`
- Create: `candidate_recall_experiment/scripts/run_candidate_recall_experiment.py`
- Generate: `candidate_recall_experiment/artifacts/K48_K96_K192_RECALL_RESULTS_2026_07_22.csv`
- Generate: `candidate_recall_experiment/artifacts/K48_K96_K192_FAILURE_FUNNEL_2026_07_22.json`
- Generate: `candidate_recall_experiment/artifacts/K48_REFERENCE_UNION_RESULTS_2026_07_22.json`

- [ ] Classify each failed strict positive at its earliest causal stage.
- [ ] Report candidate, retained-edge, same-community, and assigned funnel stages.
- [ ] Measure runtime, memory, candidate growth, graph size, coverage, abstention, hard-negative contamination, partition changes, and community-family purity diagnostics.
- [ ] Re-run Louvain at seeds 42, 123, and 2024 for stability without changing the primary seed-123 comparison.

### Task 6: Freeze interpretation and reproduction

**Files:**
- Create: `candidate_recall_experiment/artifacts/FTD_CANDIDATE_RECALL_REPORT_2026_07_22.md`
- Create: `candidate_recall_experiment/artifacts/FTD_CANDIDATE_RECALL_MANIFEST_2026_07_22.json`
- Create: `candidate_recall_experiment/artifacts/FTD_CANDIDATE_RECALL_EXPERIMENT_LOCK_2026_07_22.json`
- Create: `candidate_recall_experiment/README.md`
- Modify: `README.md`

- [ ] Apply pre-specified selection criteria; retain K48 if no condition improves the balance defensibly.
- [ ] Separate confirmatory, exploratory, and development claims.
- [ ] Hash every source, generated artifact, v1 file, and M0/M1 historical artifact.
- [ ] Verify original hashes remain unchanged.
- [ ] Run all new tests, v1 tests, the public-layout-compatible M1 tests, and one fresh end-to-end reproduction.
