# FTD-Core v2-M1 experimental

This directory contains the isolated causal test of one confirmed implementation inconsistency: M0 calculates the abstention margin from all generated links, while M1 uses only links retained by the graph threshold.

## Contents

- `code/`: exact experimental source snapshot, tests and implementation plan from commit `ccb5b906577a1a6247bdcff1e8461ecc96ee383d`.
- `artifacts/`: implementation report, document-level audit, aggregate metrics, stability report, manifest and lock.
- `sealed_review/`: public withholding notice for the blind sheet and key.

## Result

- Assigned documents: 2,241 to 2,256.
- Coverage: 59.888% to 60.289%.
- Raw Louvain partition: identical.
- Provisional structural classification: small effect.

The experiment does not establish that the 15 new assignments are substantively correct. M1 is experimental and has not been promoted as a validated model version.

## Tests in the public layout

Eight self-contained experimental tests run directly from `code/`. The ninth frozen integration test resolves the original research-workspace path to compare against v1 and is intentionally preserved byte-for-byte; the experiment lock records its successful canonical execution. In this reorganized public clone, v1 tests run separately from `../v1/`.
