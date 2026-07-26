# Common Benchmark Evaluator Design

Date: 2026-07-23
Status: approved design; implementation not started; benchmark not executed.

## 1. Objective

Build an isolated evaluator for the frozen FTD-Core K48 and future HEBRA v3
outputs. The primary comparison is FTD `trajectory_id` against HEBRA
`subhilo_id`. FTD `trajectory_id` to HEBRA `macrohilo_id` is evaluated only
as a containment relation.

The evaluator must not modify either system, infer gold classes from pairwise
labels, or execute until the sealed HEBRA v3 blind sample is registered by
SHA-256.

## 2. Isolation

All new files live under `common_benchmark/`. Existing `v1/`,
`candidate_recall_experiment/`, HEBRA files, the published crosswalk and its
lock remain byte-identical.

The package has no default paths to real FTD or HEBRA outputs. Every future
execution path is an explicit CLI argument. Unit tests use only in-memory or
temporary synthetic fixtures.

## 3. Single shared gold artifact

Both systems must be evaluated against one JSON artifact:

```json
{
  "schema_version": 1,
  "sample_id": "hebra_v3_blind_52",
  "scope": "pairwise_only",
  "pairs": [
    {
      "case_id": "C001",
      "document_id_a": "1",
      "document_id_b": "2",
      "label": "mismo_proceso_especifico"
    }
  ],
  "documents": []
}
```

Allowed pair labels are:

- `mismo_proceso_especifico`
- `mismo_macroproceso`
- `relacionado_tematicamente`
- `no_relacionado`
- `indeterminado`

The activation contract stores the expected SHA-256 externally. The evaluator
rejects a gold file when its hash differs, IDs repeat, pair order is reversed
in a duplicate, documents self-pair, labels are unknown, or required fields
are missing.

There is no separate FTD gold and HEBRA gold argument. The runner accepts one
and only one `--gold` path and joins both systems to the same `case_id` and
document IDs.

## 4. B-cubed gate

B-cubed is available only when the same gold JSON declares
`scope="exhaustive_documents"` and contains exactly one non-empty
`gold_process_id` for every unique evaluated document in `documents`.

Pairwise labels are never converted into classes. No connected components,
equivalence closure or transitive closure is permitted. If exhaustive
document labels are absent, the output records:

```json
{
  "bcubed_status": "blocked_missing_exhaustive_gold_process_id"
}
```

This is a valid benchmark state, not an execution failure.

## 5. Input contracts

FTD assignments require:

- `id`
- `trajectory_id`
- `status`

`status="assigned"` requires a non-empty trajectory. Every other status is
treated as no strict assignment while preserving the original cause.

HEBRA assignments require:

- `doc_id`
- `macrohilo_id`
- the source column named explicitly by the activation contract

The verified HEBRA v2 hierarchy artifact uses `subhilo_primario`, not
`subhilo_id`. The initial contract therefore declares
`hebra_subhilo_source_column="subhilo_primario"`. The loader converts only
that declared column to the internal canonical name `subhilo_id`. It never
falls back to another similarly named column. If HEBRA v3 changes the source
schema, a new contract must explicitly name the replacement.

The selected source value equal to `SIN_SUBHILO_ESPECIFICO` or empty is no
strict assignment. Macrohilo membership remains available for containment. A
future secondary-subhilo column is retained as metadata but the primary
benchmark uses one declared primary subhilo per document.

IDs must be unique in each assignment table. Missing gold IDs are reported
and prevent metric execution; they are never silently dropped.

## 6. Pairwise metrics

The strict gold positive is only `mismo_proceso_especifico`.
`mismo_macroproceso`, `relacionado_tematicamente` and `no_relacionado` are
strict negatives. `indeterminado` is excluded from the primary denominator
and reported in a sensitivity analysis as error.

For each system, a pair is predicted positive when both documents have a
strict assignment and share the same `trajectory_id` or `subhilo_id`.
Abstention therefore produces no positive prediction.

The primary end-to-end panel reports:

- true positives, false positives, false negatives and true negatives;
- precision, recall and F1;
- denominator and excluded indeterminate count.

A conditional panel restricted to pairs where both documents have strict
assignments is reported separately. It cannot replace the end-to-end panel.

## 7. Diagnostics

### 7.1 Coassignment

On the same gold pairs, compare the binary FTD and HEBRA coassignment
decisions:

- both coassign;
- FTD only;
- HEBRA only;
- neither;
- observed agreement;
- coassignment Jaccard.

This measures system agreement, not substantive correctness.

### 7.2 Coverage and abstention

On the unique document IDs present in the shared gold:

- strict assigned documents and rate by system;
- unassigned documents and rate by system;
- FTD abstention causes;
- HEBRA `SIN_SUBHILO_ESPECIFICO` count;
- pair counts with zero, one or two strictly assigned documents.

The mechanisms are not relabeled as equivalent.

### 7.3 False fragmentation

A false-fragmentation pair has strict-positive gold and is not coassigned.
Report mutually exclusive causes:

- `different_strict_units`: both assigned to different units;
- `one_unassigned`;
- `both_unassigned`.

This prevents abstention loss from being silently described as graph
fragmentation.

### 7.4 Overaggregation

An overaggregated pair is predicted in the same strict unit but lacks
strict-positive gold. Report separate counts for:

- `mismo_macroproceso`;
- `relacionado_tematicamente`;
- `no_relacionado`;
- `indeterminado` sensitivity only.

Relatedness and macroprocess continuity are never converted into strict
identity.

## 8. Containment

Containment uses documents with both an assigned FTD trajectory and an HEBRA
macrohilo. For each trajectory:

- number of represented macrohilos;
- dominant macrohilo;
- dominant share;
- minority-document count.

Aggregate metrics are:

- document-weighted containment purity;
- unweighted mean trajectory purity;
- trajectories spanning more than one macrohilo;
- minority documents outside each trajectory's dominant macrohilo;
- eligible and excluded document counts.

This is directional `trajectory -> macrohilo`; it is not ARI, identity, or a
one-to-one cluster comparison.

## 9. Components

```text
common_benchmark/
  config/common_benchmark_contract.json
  scripts/run_common_benchmark.py
  src/ftd_hebra_benchmark/
    __init__.py
    contracts.py
    pairwise.py
    diagnostics.py
    containment.py
    bcubed.py
    runner.py
  tests/
    conftest.py
    test_contracts.py
    test_pairwise.py
    test_diagnostics.py
    test_containment.py
    test_bcubed.py
    test_runner_guard.py
```

`contracts.py` owns schemas, IDs and SHA-256 validation. Metric modules are
pure functions over validated tables. `runner.py` is the only orchestration
boundary and writes future outputs atomically to an explicit directory.

## 10. Activation guard

The initial contract contains:

```json
{
  "activation_status": "awaiting_hebra_v3_blind_gold",
  "expected_gold_sha256": null,
  "gold_provenance": {
    "required_status": "final_consensus",
    "required_adjudicators": ["GPT-5.6", "Claude Sonnet 5"],
    "require_disagreements_resolved": true
  },
  "hebra_subhilo_source_column": "subhilo_primario",
  "benchmark_executed": false,
  "recommended_k": 48
}
```

The CLI requires explicit `--contract`, `--gold`, `--ftd-assignments`,
`--hebra-assignments` and `--output-dir`. Before reading assignments it
verifies that:

1. activation status is `ready`;
2. a 64-character expected gold hash exists;
3. the supplied gold matches that hash;
4. the gold declares `status="final_consensus"`;
5. its provenance records independent GPT-5.6 and Claude Sonnet 5
   adjudications plus a disagreement-resolution artifact;
6. all three provenance hashes are valid SHA-256 values;
7. `disagreements_resolved=true`;
8. the gold schema and 52-case cardinality are valid.

The activation hash is the SHA-256 of this final integrated gold. A hash of
either individual adjudicator response is invalid even if all 52 cases are
present.

Until a new locked contract registers HEBRA v3, the CLI exits without metric
outputs. Tests call metric functions directly with synthetic data and verify
this guard; they do not execute the benchmark.

## 11. Future outputs

After activation only, the runner will write:

- `COMMON_BENCHMARK_PAIR_AUDIT.csv`
- `COMMON_BENCHMARK_METRICS.json`
- `COMMON_BENCHMARK_MANIFEST.json`
- `COMMON_BENCHMARK_EXECUTION_LOCK.json`

The manifest records all input and output hashes. The execution lock records
the single gold hash, both assignment hashes, K48, metric definitions,
B-cubed status and `benchmark_executed=true`.

No output file is created while activation remains blocked.

## 12. Test strategy

TDD proceeds with synthetic fixtures only:

1. invalid hash and duplicate/reversed pairs fail;
2. both systems consume the same gold object;
3. pairwise confusion counts and F1 match hand calculations;
4. indeterminate handling has primary and sensitivity panels;
5. fragmentation separates assignment disagreement from abstention;
6. overaggregation preserves each non-strict gold category;
7. coverage retains distinct abstention causes;
8. containment is directional and matches hand calculations;
9. B-cubed rejects pairwise-only gold and accepts exhaustive document labels;
10. blocked runner creates no outputs;
11. no production path points to real FTD or HEBRA artifacts.

## 13. Non-goals

- No benchmark execution before HEBRA v3 gold.
- No FTD or HEBRA parameter changes.
- No recalibration of margin, support, score threshold or clustering.
- No pairwise-to-document gold inference.
- No empirical winner claim.
- No ensemble, migration or production promotion.
