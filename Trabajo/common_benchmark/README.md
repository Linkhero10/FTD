# FTD-Core / HEBRA common benchmark evaluator

Status: code-ready, activation blocked, real benchmark not executed.

This package compares frozen FTD `trajectory_id` with HEBRA primary
subthreads and measures directional `trajectory_id -> macrohilo_id`
containment. It does not modify either model.

## Current guard

`config/common_benchmark_contract.json` is intentionally blocked:

- `activation_status="awaiting_hebra_v3_blind_gold"`
- `expected_gold_sha256=null`
- `expected_pair_count=52`
- `benchmark_executed=false`
- `recommended_k=48`

The runner validates activation before reading either assignment CSV. With the
current contract it exits without creating an output directory.

## Gold contract

Both systems consume one and only one final gold JSON. The activation hash
must identify the integrated 52-pair gold produced after:

1. independent GPT-5.6 adjudication;
2. independent Claude Sonnet 5 adjudication;
3. explicit resolution of their disagreements.

The gold records the SHA-256 of both independent responses and the resolution
artifact. A hash of an individual response cannot activate the runner.

The pair labels are:

- `mismo_proceso_especifico`
- `mismo_macroproceso`
- `relacionado_tematicamente`
- `no_relacionado`
- `indeterminado`

Only `mismo_proceso_especifico` is a strict identity positive.

## HEBRA column mapping

The verified HEBRA hierarchy output uses `subhilo_primario`. The blocked
contract names this column explicitly. The loader converts only the named
source column to internal `subhilo_id`; it never infers or silently falls back
between `subhilo_primario` and `subhilo_id`.

If HEBRA v3 changes the column name, create a new dated activation contract
that names the actual column. Do not rewrite the blocked contract after this
package is locked.

## Metrics

- strict pairwise precision, recall and F1;
- conditional pairwise metrics among jointly assigned documents;
- coassignment agreement and Jaccard;
- document coverage and distinct abstention causes, reported descriptively by
  system; raw abstention rates are **not** a common quality construct;
- false fragmentation separated into different units, one unassigned and
  both unassigned;
- overaggregation separated by macroprocess, thematic relation and unrelated
  gold labels;
- directional FTD trajectory to HEBRA macrohilo containment;
- B-cubed only with exhaustive `gold_process_id` per evaluated document.

Pairwise classes are never converted to document classes through connected
components or transitive closure. With pairwise-only gold, B-cubed is recorded
as `blocked_missing_exhaustive_gold_process_id`.

FTD abstains after graph construction using support and margin. HEBRA v3's
assignment layer propagates an empty upstream `llm_project_name`. The evaluator
therefore emits both rates and their causes for traceability, plus an explicit
`raw_rates_directly_comparable=false` guard. It does not calculate a comparative
abstention advantage or a shared risk-coverage curve.

## Synthetic verification

```powershell
python -m pytest common_benchmark/tests -q
```

The tests use temporary synthetic files only. They do not open real FTD,
HEBRA or gold artifacts.

## Future activation

After the final gold is sealed, create a new dated contract with
`activation_status="ready"` and its SHA-256. Then run with five explicit paths:

```powershell
python common_benchmark/scripts/run_common_benchmark.py `
  --contract <dated-activation-contract.json> `
  --gold <final-integrated-gold.json> `
  --ftd-assignments <frozen-ftd-k48-assignments.csv> `
  --hebra-assignments <frozen-hebra-v3-assignments.csv> `
  --output-dir <new-empty-output-directory>
```

No path has a production default. The runner refuses to overwrite an existing
output directory.
