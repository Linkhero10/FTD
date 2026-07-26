# FTD-Core candidate recall experiment

Isolated experiment that closes the M0/M1 external validation and tests KNN candidate recall at K=48, 96, and 192, plus a separate K48 union with strong typed referents.

## Status

- FTD-Core v1 and v2-M1 historical artifacts are read-only.
- M0/M1 validation uses GPT-5.6 Thinking and Claude Sonnet 5 only.
- Gemini is hashed and retained as historical evidence but excluded from metrics.
- The recall benchmark is provisional multi-AI evidence, not human gold.
- K48 remains the recommended configuration; no production version was created.

## Reproduce

Run from this directory:

```powershell
python -m pip install -r config/requirements.txt
python -m pytest tests -q
python scripts/build_candidate_recall_gold.py
python scripts/integrate_m0_m1_validation.py
python scripts/run_candidate_recall_experiment.py
python -m pytest tests -q
```

The gold-building script writes and hashes the unlabeled pair universe before merging labels. Do not run the ranking script before `CANDIDATE_RECALL_GOLD_LOCK_2026_07_22.json` exists and validates.

## Main artifacts

- `artifacts/M0_M1_EXTERNAL_VALIDATION_2026_07_22.json`
- `artifacts/M0_M1_EXTERNAL_VALIDATION_REPORT_2026_07_22.md`
- `artifacts/CANDIDATE_RECALL_GOLD_LOCK_2026_07_22.json`
- `artifacts/K48_K96_K192_RECALL_RESULTS_2026_07_22.csv`
- `artifacts/K48_K96_K192_FAILURE_FUNNEL_2026_07_22.json`
- `artifacts/K48_REFERENCE_UNION_RESULTS_2026_07_22.json`
- `artifacts/FTD_CANDIDATE_RECALL_REPORT_2026_07_22.md`
- `artifacts/FTD_CANDIDATE_RECALL_MANIFEST_2026_07_22.json`
- `artifacts/FTD_CANDIDATE_RECALL_EXPERIMENT_LOCK_2026_07_22.json`

## Interpretation boundary

Candidate recall, retained-edge recall, coassignment, and final assignment are separate metrics. BERTopic-family purity is a diagnostic, not process identity. The experiment does not establish global FTD precision, human validation, or empirical superiority over HEBRA.
