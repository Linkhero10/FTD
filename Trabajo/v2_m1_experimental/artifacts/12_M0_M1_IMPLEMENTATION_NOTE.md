# FTD-Core v2-M1 experimental: implementation and causal result

Date: 2026-07-22  
Status: experimental structural audit; external document adjudication pending; no empirical winner claimed.

## 1. Executive summary

M0 reproduced the frozen v1 assignments. M1 changed only the link universe passed to `finalize_assignments` under Louvain: retained links with `score >= 0.58` replace all generated links. The complete pre-abstention partition has the same ordered SHA-256 in both modes: `c56050e5604c845d6c6b196bc2563684c4e171010168e4cbc12dda53d5f10d02`.

The provisional structural classification is **small_effect**: coverage changed by 0.401 percentage points and 15 documents changed status. This does not establish that new assignments are correct. No adjudication was executed.

## 2. Exact change

- M0: Louvain uses retained links; margin uses all generated links.
- M1: Louvain and margin both use retained links.
- Unchanged: K=48, embeddings, signatures, scoring, 1,095-day window, `.58`, support 5, margin `.02`, Louvain, node order, seeds, corpus and contracts.
- v1 source and outputs were read-only; implementation lives in `gpt5.6sol_v2_m1_experimental/`.

## 3. Tests added

Nine experimental tests cover M0 reproduction, subthreshold exclusion from membership/alternative/margin, Louvain invariance, status-only changes, components compatibility, synthetic deflation, document audit, shared-ID stability and blind-sheet redaction. Final execution evidence is recorded in `19_M0_M1_EXPERIMENT_LOCK.json`.

## 4. Community invariance

The no-perturbation Louvain maps are bitwise identical: `c56050e5604c845d6c6b196bc2563684c4e171010168e4cbc12dda53d5f10d02`. No document changes candidate community between M0 and M1. Only assignment/abstention states and their margin evidence can differ.

## 5. Document-level changes

- Abstinent to assigned: 15
- Assigned to abstinent: 0
- Abstention cause changed: 0
- No change: 3727

`13_M0_M1_DOCUMENT_LEVEL_CHANGES.csv` records every document, both score triplets, causes, community and best internal/external evidence. A transition to assigned is not interpreted as a correction.

## 6. Aggregate metrics

| Metric | M0 | M1 |
|---|---:|---:|
| Assigned | 2241 | 2256 |
| Abstained | 1501 | 1486 |
| Coverage | 0.598878 | 0.602886 |
| Low support | 1368 | 1368 |
| Low margin | 133 | 118 |

BERTopic-family composition is included only as a diagnostic in `14`; it is not process validation.

## 7. Stability

`15_M0_M1_STABILITY_REPORT.md` reports M0/M1 and perturbation comparisons for seeds 42/123/2024, edge-drop 5% and document-drop 10%, restricted to shared IDs. It includes state transitions, assigned-set Jaccard, cause stability, assigned-partition ARI, pair coassignment and community retention.

## 8. New blind sample

`16` contains 15 new document-to-community cases with full target text and four representative community documents. Scores, modes, states and selection reasons are absent. `17` is the sealed key. It contains no adjudications.

## 9. Permitted claims

- M1 isolates the confirmed margin-link-universe inconsistency.
- M0 reproduces v1 under canonical node order.
- The M0/M1 raw partition is identical in the unperturbed run.
- The structural change in coverage and abstention can be reported descriptively.

## 10. Prohibited claims

- M1 improves process identity, mixture or substantive validity.
- Every abstinent-to-assigned transition is correct.
- The practical or substantive success thresholds have been met.
- FTD-Core v2-M1 is validated, superior, definitive or an empirical winner.

## 11. Provisional result

**small effect**, structurally only. Empirical success remains not evaluable until the new sealed document-level sample is independently adjudicated and integrated under the Phase 2 definitions.
