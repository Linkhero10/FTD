# FTD-Core Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use `executing-plans` inline. The project forbids subagents. Track every task with tests and scoped commits.

**Goal:** Build and evaluate an auditable CPU-first trajectory discovery model on the frozen 3,742-document active corpus without changing canonical models or consumers.

**Architecture:** FTD-Core loads the canonical corpus and aligned embeddings, extracts literal document signatures, creates gated temporal-semantic links, and discovers trajectories with weighted graph communities. Baselines and ablations use the same IDs; every output stays under `competition/gpt5.6sol`.

**Tech Stack:** Python 3.11+, NumPy, pandas, SciPy, scikit-learn, NetworkX, pytest/unittest-compatible tests, static HTML/CSS/JavaScript dashboard.

---

## Scope And Safety

- Do not access, enumerate, search, index, or read `competition/fable5`.
- Do not modify Atlas, phases `00-10`, active corpus, embeddings, existing models, or dashboards.
- Do not truncate corpus or embeddings to force alignment.
- Do not use the five known conflict dossiers to construct rules or tune parameters.
- Do not use LLM-derived actors/actions/projects in the primary model.
- Existing BERTopic family assignments are an evaluation baseline and optional ablation, not ground truth.
- All generated evidence is provisional until independent human review.

## File Map

| Path | Responsibility |
|---|---|
| `config/ftd_core_v1.json` | Frozen parameters and input paths |
| `src/ftd_core/contracts.py` | Strict input loading, ID/order/date validation, hashes |
| `src/ftd_core/signatures.py` | Literal entities, places and lexical action/object signatures |
| `src/ftd_core/links.py` | Candidate neighbors, gates and component scores |
| `src/ftd_core/trajectories.py` | Weighted graph partition and abstention |
| `src/ftd_core/metrics.py` | Coverage, margin, cohesion, stability and temporal diagnostics |
| `src/ftd_core/pipeline.py` | End-to-end experiment orchestration and artifacts |
| `src/ftd_core/dashboard.py` | Self-contained diagnostic dashboard generator |
| `run_ftd_core.py` | CLI entrypoint |
| `tests/` | Contract, signature, link, partition, metric and smoke tests |
| `outputs/` | Generated manifests, assignments, links, summaries and metrics |
| `dashboard/` | Generated local dashboard |
| `EXPERIMENT_REPORT.md` | Evidence, negative results, comparison and FARO verdict |

## Frozen Inputs

| Input | Path | Expected contract |
|---|---|---|
| Active corpus | `01_bases_de_datos/03_refiltro_api_qwen_y_base_actual/06_base_actual_fusionada_3742_incluidas.csv` | 3,742 unique IDs |
| Embeddings | `04_embeddings/01_embeddings_canonicos/active_corpus_embeddings_3742.npz` | `(3742, 1024)`, active corpus order |
| Embedding manifest | `04_embeddings/01_embeddings_canonicos/active_corpus_embeddings_3742.manifest.json` | Source/output hashes and zero unresolved IDs |
| BERTopic families | `09_metodologia/faro_model_research/promoted_family_assignments.csv` | 3,742 unique IDs and `benchmark_pos=0..3741` |
| RollingBERT baseline | `09_metodologia/faro_model_research/outputs/rollingbert_R1_seed42/document_assignments.csv` | Read-only comparator if contract passes |

## Task 1: Contract And Configuration

**Files:**
- Create: `config/ftd_core_v1.json`
- Create: `src/ftd_core/__init__.py`
- Create: `src/ftd_core/contracts.py`
- Create: `tests/conftest.py`
- Create: `tests/test_contracts.py`

- [ ] Write a test that accepts equal ordered IDs and embedding rows.
- [ ] Run it and verify failure because `contracts.py` does not exist.
- [ ] Implement strict loaders and SHA-256 helpers.
- [ ] Run the test and verify pass.
- [ ] Write tests rejecting duplicate IDs, shape mismatch and family-order mismatch.
- [ ] Run the tests and verify failure.
- [ ] Implement the three explicit failures without truncation.
- [ ] Run all contract tests and verify pass.
- [ ] Freeze initial parameters and input paths in JSON.

## Task 2: Literal Document Signatures

**Files:**
- Create: `src/ftd_core/signatures.py`
- Create: `tests/test_signatures.py`

Signature channels:

1. `named_phrases`: capitalized multi-token spans found literally in title/body.
2. `places`: literal matches to a gazetteer assembled from nonempty geographic columns, retained only when present in document text.
3. `salient_terms`: TF-IDF terms from title plus bounded body text.
4. `source`: normalized news source, used only as a diversity diagnostic.

- [ ] Write failing tests for accent normalization, literal span evidence and false place rejection.
- [ ] Implement deterministic normalization while retaining original evidence spans.
- [ ] Verify tests pass.
- [ ] Write a failing test that excludes generic capitalized stop phrases.
- [ ] Implement a short general stoplist and minimum evidence rules.
- [ ] Verify all signature tests pass.
- [ ] Add corpus-level TF-IDF fitting with fixed vocabulary limits and deterministic ordering.

## Task 3: Candidate Links And Gates

**Files:**
- Create: `src/ftd_core/links.py`
- Create: `tests/test_links.py`

Candidate generation uses cosine nearest neighbors from canonical embeddings. A link is considered only if it passes the date window and one of these evidence gates:

- semantic similarity above strict threshold; or
- moderate semantic similarity plus literal entity/place overlap.

Recorded components:

`score = ws*semantic + wn*named_overlap + wp*place_overlap + wl*lexical_overlap + wt*time_decay`

- [ ] Write a failing test for temporal direction and maximum-gap rejection.
- [ ] Implement pairwise gate evaluation.
- [ ] Verify pass.
- [ ] Write failing tests for strict semantic and corroborated moderate gates.
- [ ] Implement transparent component scoring and gate reason.
- [ ] Verify pass.
- [ ] Write a failing test proving every accepted link exposes all score components.
- [ ] Implement serializable link evidence.
- [ ] Verify all link tests pass.

## Task 4: Trajectories And Abstention

**Files:**
- Create: `src/ftd_core/trajectories.py`
- Create: `tests/test_trajectories.py`

Two mechanisms are compared:

- `components`: thresholded connected components after bridge pruning.
- `louvain`: weighted communities with deterministic seed and minimum support.

Singletons, low-support groups and low-margin memberships remain abstained. The algorithm must never relabel abstention as successful coverage.

- [ ] Write failing tests for deterministic labels, bridge pruning and minimum support.
- [ ] Implement connected components mechanism.
- [ ] Verify pass.
- [ ] Write a failing test for seeded Louvain and stable canonical label ordering.
- [ ] Implement Louvain mechanism.
- [ ] Verify pass.
- [ ] Write failing tests for low-margin and low-support abstention.
- [ ] Implement membership margin and abstention states.
- [ ] Verify all trajectory tests pass.

## Task 5: Evaluation And Real Perturbations

**Files:**
- Create: `src/ftd_core/metrics.py`
- Create: `tests/test_metrics.py`

Metrics:

- coverage and abstention;
- cluster support distribution;
- embedding cohesion and nearest-alternative margin;
- entity/place consistency;
- source diversity;
- temporal span, gaps and year coverage;
- ARI/NMI across real perturbations;
- pair retention under document bootstrap/order/edge perturbation;
- agreement and fragmentation relative to BERTopic, reported diagnostically.

- [ ] Write failing tests for coverage/abstention accounting.
- [ ] Implement accounting and verify pass.
- [ ] Write failing tests for cohesion and margin on synthetic vectors.
- [ ] Implement metrics and verify pass.
- [ ] Write failing tests showing label permutation leaves ARI/NMI unchanged.
- [ ] Implement stability comparison and verify pass.
- [ ] Write a failing test showing removed documents are not treated as disagreements.
- [ ] Implement shared-ID alignment and verify all metric tests pass.

## Task 6: End-To-End Pipeline

**Files:**
- Create: `src/ftd_core/pipeline.py`
- Create: `run_ftd_core.py`
- Create: `tests/test_pipeline_smoke.py`

- [ ] Write a failing synthetic smoke test expecting manifest, signatures, links, assignments, trajectory summaries and metrics.
- [ ] Implement orchestration for a small in-memory fixture.
- [ ] Verify pass.
- [ ] Add CLI modes `validate`, `sweep`, `run`, `evaluate`, and `dashboard`.
- [ ] Verify `validate` fails on a deliberately mismatched fixture and passes on frozen inputs.
- [ ] Run a bounded parameter sweep on the full corpus.
- [ ] Select parameters by preregistered diagnostics, not known case names.
- [ ] Freeze the selected configuration as `config/ftd_core_v1_selected.json`.
- [ ] Run seeds and perturbations for selected configuration.

## Task 7: Ablations And Baselines

**Generated outputs:**
- `outputs/experiment_matrix.csv`
- `outputs/metrics_by_run.csv`
- `outputs/stability_pairs.csv`
- `outputs/baseline_comparison.json`

Required ablations:

1. semantic-only link graph;
2. semantic + time;
3. semantic + time + named phrases;
4. semantic + time + places;
5. full literal signature model;
6. full model with BERTopic-family compatibility gate, reported as an auxiliary variant.

- [ ] Execute all ablations on identical IDs.
- [ ] Compare coverage, cohesion, margin, stability, fragmentation and temporal diagnostics.
- [ ] Reject any added channel that does not improve a preregistered diagnostic.
- [ ] Preserve all negative results.

## Task 8: Scientific Dashboard

**Files:**
- Create: `src/ftd_core/dashboard.py`
- Create: `tests/test_dashboard.py`
- Generate: `dashboard/index.html`

Views:

- experiment comparison table;
- coverage versus precision proxies and abstention;
- stability matrix;
- trajectory browser with timeline;
- link evidence inspector;
- uncertainty and provenance panel.

- [ ] Write a failing test for required provenance and uncertainty fields.
- [ ] Implement a self-contained HTML generator with embedded escaped JSON.
- [ ] Verify pass.
- [ ] Generate dashboard from selected run.
- [ ] Inspect desktop and mobile rendering with Playwright.
- [ ] Check no text overlap, empty states, keyboard focus and responsive tables.

## Task 9: FARO Report And Closure

**Files:**
- Create: `EXPERIMENT_REPORT.md`
- Create: `outputs/human_review_blind.csv`
- Create: `outputs/final_manifest.json`

- [ ] Audit representative, boundary, mixed and abstained documents without using known dossiers for tuning.
- [ ] Prepare a blind human-review sample with system identity removed.
- [ ] State which claims are confirmed, probable, exploratory or refuted.
- [ ] Compare against BERTopic, RollingBERT, TTTA and OmegaEvolve evidence under explicitly named universes.
- [ ] Record runtime, memory, hashes, parameters and test results.
- [ ] Run the complete isolated test suite.
- [ ] Run scoped integrity checks on every generated CSV/JSON/HTML.
- [ ] Commit only `competition/gpt5.6sol` and the recorded relocation of the dossier.

## Selection Rules

The selected run must pass all gates:

1. Exactly 3,742 input IDs and embedding rows.
2. No duplicate IDs or silent truncation.
3. No future information in candidate-link generation.
4. Every accepted link has visible evidence components.
5. Coverage and abstention are reported together.
6. At least three real perturbations are evaluated.
7. No known conflict dossier is used for tuning.
8. Added signature channels survive ablation.

Among passing runs, prefer the Pareto-smallest model. A more complex model is selected only if it improves stability plus at least one of cohesion, margin, literal consistency or temporal continuity without a critical coverage collapse.

## Verification Commands

```powershell
python -m pytest 09_metodologia/faro_model_research/competition/gpt5.6sol/tests -q
python 09_metodologia/faro_model_research/competition/gpt5.6sol/run_ftd_core.py validate
python 09_metodologia/faro_model_research/competition/gpt5.6sol/run_ftd_core.py sweep
python 09_metodologia/faro_model_research/competition/gpt5.6sol/run_ftd_core.py run
python 09_metodologia/faro_model_research/competition/gpt5.6sol/run_ftd_core.py dashboard
```
