# FTD-Core v1: frozen final performance report

Date: 2026-07-22  
Evidence class: `independent_expert_ai_adjudication`  
Human validation: **no**  
Model status: v1 and published commit `8391b83` frozen; no parameter, threshold, rule, reference, code or clustering change.

## 1. Evidence lock

Original adjudication files remain unchanged in `../gpt5.6sol/validacion/`. Their pre-processing hashes are recorded in `00_SOURCE_HASHES_BEFORE_PROCESSING.md`. Integration used:

| Evidence | SHA-256 |
|---|---|
| External adjudication CSV | `3a36097571e9b31ebbcc861f1c350946a798c5741eeae955018a6a27f0ed7fd5` |
| Sealed answer key | `8c6dce40a129446ff775cbbd7a7e8877b2a2e4579e86c9d824491921122c3713` |
| Blind sample | `3eae0f8180d081b5a9be7ece59f322a0bea7296e16201bc0562ba0d7e0db61b9` |

Coverage and ID checks: 60/60 unique adjudication IDs matched 60/60 unique key IDs. The external file declares `blind_at_decision=true` and `evidence_layer=independent_expert_ai_adjudication` for every row.

## 2. Decision rule

Only `mismo_proceso` is a positive identity decision. `relacionado` is always displayed separately and never treated as a clean success. `indeterminado` is excluded from the principal denominator; sensitivity counts it as error. There were zero indeterminate FTD decisions, so principal and sensitivity estimates are identical.

Wilson 95% intervals are reported for binomial proportions. The sample was stratified and targeted, not a simple random sample; intervals describe these audited strata and must not be generalized to all 3,742 documents as survey estimates.

## 3. Results by sealed stratum

| Sealed stratum | `mismo_proceso` | `relacionado` | `no_relacionado` | Strict reading |
|---|---:|---:|---:|---|
| Internal, same trajectory | 18 | 2 | 0 | 18 identities supported; 2 related mixtures |
| Boundary, different trajectories | 3 | 16 | 1 | 3 fragmentations; only 1 clean nonrelation |
| Abstention boundary | 15 | 4 | 1 | 15 strict overabstentions; 4 related; 1 nonrelated pair |

### Principal rates

| Metric | Estimate | Wilson 95% CI |
|---|---:|---:|
| Internal strict identity | 18/20 = 90.0% | 69.9%-97.2% |
| Internal related mixing | 2/20 = 10.0% | 2.8%-30.1% |
| Boundary strict nonidentity | 17/20 = 85.0% | 64.0%-94.8% |
| Boundary clean nonrelation | 1/20 = 5.0% | 0.9%-23.6% |
| Fragmentation | 3/20 = 15.0% | 5.2%-36.0% |
| Strict overabstention | 15/20 = 75.0% | 53.1%-88.8% |
| Related among abstentions | 4/20 = 20.0% | 8.1%-41.6% |

For the 40 nonabstained internal/boundary pairs, strict binary identity accuracy is 35/40 = 87.5% (73.9%-94.5%). This number counts `relacionado` boundary pairs only as *not identical*; it is not clean separation. Requiring the exact clean outcomes `internal=mismo_proceso` and `boundary=no_relacionado` gives 19/40 = 47.5% (32.9%-62.5%). The 18 related cases are therefore visible, not silently converted into success.

## 4. Error audit

### False positives and mixing

The system grouped two pairs that the expert considered related but not identical:

- `PAIR-0015`: Codelco Fundicion Ventanas versus AES Andes Ventanas II.
- `PAIR-0019`: two wind-infrastructure failures without enough evidence of the same installation or event.

There were no internal `no_relacionado` pairs. The observed mixing problem is process-boundary imprecision, not gross topical mismatch.

### False negatives and fragmentation

Three different-trajectory pairs were adjudicated as the same process:

- `PAIR-0009`: CORFO/SQM, Convenio 169 and Salar de Atacama.
- `PAIR-0018`: Simco/Produccion de Sales Maricunga and Comunidad Pai Ote.
- `PAIR-0060`: community blockade linked to the Codelco-SQM agreement chronology.

Sixteen additional boundary pairs were `relacionado`: they are not strict false negatives, but show that trajectory boundaries often split a broader field or policy process.

### Overabstention

Fifteen of 20 abstention pairs were strict same-process identities, all with high expert confidence: `PAIR-0002`, `0006`, `0007`, `0010`, `0013`, `0016`, `0030`, `0040`, `0041`, `0044`, `0045`, `0046`, `0047`, `0049`, `0059`. This is the dominant v1 failure.

## 5. Isolation distinction

The external FTD adjudication contains zero explicit `aislado_correcto` and zero explicit `pertenece_a_un_proceso` labels, despite defining both categories in its method report. Therefore document-level isolation accuracy is **not evaluable** from this file.

For pair-level diagnosis only:

- the 15 abstention pairs labeled `mismo_proceso` prove that those sampled abstentions belong to an identifiable process and count as overabstention;
- the four `relacionado` pairs remain separate;
- the single `no_relacionado` pair does **not** prove either document is `aislado_correcto` outside that sampled pairing.

No silent mapping from `no_relacionado` to `aislado_correcto` is made.

## 6. Frozen v1 verdict

**Supported provisionally by independent expert AI:** internal trajectory identity is high in the audited sample (18/20), and gross cross-process mixing was not observed.

**Refuted as a practical strength:** abstention is not well calibrated; 15/20 sampled abstention pairs were the same process. v1 precision was purchased with substantial recoverable loss.

**Ambiguous:** boundaries separate strict identities reasonably, but 16/20 boundary pairs remain related. Whether this is useful multiscale separation or excessive fragmentation requires a new document-level, human-reviewed protocol.

**Not established:** human validity, population performance, transfer to another domain and superiority over the competitor.

The dominant v1 priorities are now measured, but v1 remains immutable. Any v2 must be specified before and evaluated on a new sealed sample.

## 7. Reproducible artifacts

- `01_integrated_adjudication.csv`: row-level joined evidence and error class.
- `02_counts_by_stratum.csv`: exact cross-tabulation.
- `03_v1_performance_metrics.json`: full-precision metrics and interval bounds.
- `integrate_independent_ai_adjudication.py`: deterministic integration script.
- `05_FTD_CORE_V1_PERFORMANCE_LOCK.json`: final report and artifact hashes.
