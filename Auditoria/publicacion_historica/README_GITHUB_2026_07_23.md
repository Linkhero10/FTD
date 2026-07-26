# FTD-Core research archive

Public, versioned archive of the FTD-Core trajectory-discovery experiments.

## Repository structure

- [`v1/`](v1/): original published FTD-Core v1 package, moved without changing file contents.
- [`phase2_replica/`](phase2_replica/): independent-AI adjudication integration, cross-replica audit, canonical response, clarifications and locks.
- [`v2_m1_experimental/`](v2_m1_experimental/): isolated M0/M1 causal experiment, code, tests, aggregate artifacts and experiment lock.
- [`candidate_recall_experiment/`](candidate_recall_experiment/): external M0/M1 closure and frozen K48/K96/K192 plus typed-referent candidate-recall experiment.
- [`common_benchmark/`](common_benchmark/): locked methodological crosswalk between FTD trajectories and HEBRA macro/subthreads; no benchmark execution.

## Current status

FTD-Core v1 remains frozen. The v2-M1 experiment changes only the link universe used to calculate assignment margins under Louvain. It recovered 15 documents and increased coverage by 0.401 percentage points while preserving the raw partition. This is a small structural effect, not external validation or evidence of empirical superiority.

The new document-level blind sheet and sealed key are intentionally not public. Their byte sizes and SHA-256 hashes remain registered in the v2 manifests and lock.

No empirical winner has been established.

The candidate-recall experiment retains K48 as the conservative recommendation. Larger K values recover more locked strict pairs but degrade cost, family-purity diagnostics, and seed stability; the typed-referent union recovers direct candidates without improving post-scoring strict recall. No production candidate was promoted.
