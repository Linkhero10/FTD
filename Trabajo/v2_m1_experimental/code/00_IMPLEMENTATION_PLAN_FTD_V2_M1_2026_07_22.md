# FTD-Core v2-M1 Experimental Implementation Plan

> **For agentic workers:** Execute inline without subagents. Use test-driven development and preserve every v1 input as read-only.

**Goal:** Measure the causal effect of excluding subthreshold links from Louvain assignment-margin calculations while keeping the graph, partition, parameters and inputs unchanged.

**Architecture:** A sibling experimental package reads frozen FTD-Core v1 artifacts and implements two explicit margin modes. A runner compares M0/M1, audits every document, evaluates perturbations, and writes only new Phase 3A artifacts `12-19` in the postcompetition directory.

**Tech Stack:** Python, pandas, NumPy, NetworkX, scikit-learn, pytest, JSON/CSV, SHA-256.

---

### Task 1: Regression contract

**Files:** `tests/test_m0_m1_trajectories.py`, `src/ftd_core_v2_m1/trajectories.py`

- [ ] Write tests for M0 reproduction, M1 retained-link margins, Louvain partition invariance, status-only changes, components compatibility and the synthetic subthreshold external edge.
- [ ] Run tests and confirm import/behavior failure before implementation.
- [ ] Implement only explicit `m0_all_generated` and `m1_retained` assignment-link universes.
- [ ] Run experimental and original suites.

### Task 2: Causal runner and audit

**Files:** `src/ftd_core_v2_m1/experiment.py`, `run_m0_m1.py`

- [ ] Load frozen v1 config, links, assignments, corpus and family diagnostics.
- [ ] Assert M0 reproduces v1 and M0/M1 community maps have identical ordered SHA-256.
- [ ] Generate document-level changes with link evidence and aggregate structural metrics.
- [ ] Run seeds 42/123/2024, edge-drop 5%, and document-drop 10% on shared IDs.

### Task 3: Blind package

**Files:** Phase 3A artifacts `16-18`

- [ ] Select changed documents deterministically and include full target text plus representative community documents.
- [ ] Remove mode, score, status and selection reason from the blind sheet.
- [ ] Keep the mapping and empty adjudication fields only in the sealed key.
- [ ] Record integration rules and SHA-256 hashes in the manifest.

### Task 4: Reporting and freeze

**Files:** Phase 3A artifacts `12-19`

- [ ] Report implementation, aggregate effect, invariance, stability and allowed/prohibited claims.
- [ ] Classify only structural effect magnitude; do not claim empirical correctness.
- [ ] Run all tests, parse JSON/CSV, verify frozen hashes and create the final lock.

