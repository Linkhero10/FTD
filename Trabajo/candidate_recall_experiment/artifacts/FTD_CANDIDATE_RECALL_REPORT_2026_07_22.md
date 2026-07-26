# FTD-Core candidate recall experiment

Date: 2026-07-22  
Status: confirmatory candidate-universe ablation on a provisional multi-AI benchmark; not human gold and not a global comparison with HEBRA.

## Locked benchmark

The pair universe was locked before KNN ranking. It contains 159 unique document pairs: 63 strict positives, 42 macroprocess positives, 32 hard negatives, and 22 adjudicator disagreements excluded from primary denominators.

## Controlled conditions

All conditions use the same 3,742 documents, 1,024-dimensional embeddings, normalization, 1,095-day window, scoring function, `.58` retained-edge threshold, Louvain, support 5, margin `.02`, and seed 123. K48 reproduces frozen v1 links and assignments. The reference condition is a union and removes zero K48 candidates.

| Condition | Strict candidate recall | Macro candidate recall | Hard-negative retained | Candidates | Retained edges | Coverage | Runtime |
|---|---:|---:|---:|---:|---:|---:|---:|
| K48 | 55.6% | 38.1% | 0.0% | 137,609 | 17,017 | 59.9% | 19.5s |
| K96 | 65.1% | 47.6% | 0.0% | 268,919 | 21,795 | 60.9% | 32.9s |
| K192 | 76.2% | 66.7% | 0.0% | 520,873 | 24,938 | 62.0% | 64.6s |
| K48_REFERENCE_UNION | 65.1% | 38.1% | 0.0% | 145,338 | 17,498 | 60.7% | 22.3s |

## Failure decomposition

At K48, 28/63 strict positives are missing as direct KNN candidates, 7 first fail before the `.58` retained-edge stage, 5 first fail on margin, and 23 pass the complete direct-pair funnel. K96 reduces missing candidates to 22 and yields 25 complete successes; K192 reduces them to 15 and yields 27. Thus candidate loss is the largest observed first failure, but most added candidates do not survive all later stages.

The full pair-level funnel and one mutually exclusive earliest failure stage per pair are in `K48_K96_K192_FAILURE_FUNNEL_2026_07_22.json`. Candidate recall is reported separately from retained-edge, same-community, and final assignment recall; later failures are not attributed to support or margin when the pair disappeared earlier.

## Cost and contamination

K96 raises strict candidate recall by 9.5 points with 1.76x runtime and 1.95x candidates. Its added adjudicated pairs are 83.3% strict-or-macro positive, family-purity diagnostic falls 3.8 points, and its minimum seed partition ARI is 0.89998: substantively borderline but just below the pre-registered 0.90 guardrail.

K192 raises strict candidate recall by 20.6 points with 3.17x runtime and 3.79x candidates. Added-pair strict-or-macro precision is 67.6%, family purity falls 9.6 points, and minimum seed partition ARI is 0.806. Hard negatives rise from 12.5% to 50.0% at the candidate stage, although none of the 32 locked hard negatives becomes a retained direct edge.

## Referent union

The union uses exact typed references for named projects/installations, salares, named agreements, named consultations and docket identifiers. Generic terms such as litio, minería, SMA and agua are not candidate keys. It adds six adjudicated strict positives and zero hard negatives, but strict retained-edge and complete-funnel recall do not improve: all six incremental direct candidates fail the unchanged downstream scoring/edge gate. Precision is estimable only on the locked adjudicated subset.

## Decision

Recommended condition: **K48**. No alternative passed all pre-specified recall, contamination, cost, purity, stability, and traceability guardrails.

No M1 margin configuration is promoted. If K48 remains selected, the next experiment should isolate scoring-gate and edge-threshold losses on a new pre-registered sample. If a larger candidate universe is selected, the next experiment should test edge threshold and corroboration without changing support, margin or clustering resolution simultaneously.
