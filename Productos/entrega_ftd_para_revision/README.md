# Entrega FTD para revision externa

Fecha de generacion de los artefactos: 2026-07-22.
Fecha de empaquetado para revision: 2026-07-23.

## Archivo a revisar primero

Revisar primero:

`v1/FTD_DOSSIER_AUDITABLE_2026_07_22.md`

Este dossier resume el resultado principal de FTD Core v1, la configuracion seleccionada, los outputs y los criterios de interpretacion. Para una lectura cuantitativa directa, continuar con `v1/outputs/selected/metrics.json` y `v1/outputs/selected/manifest.json`.

## Version o configuracion FTD

- Configuracion principal: `v1/config/ftd_core_v1_selected.json`.
- Configuracion base completa: `v1/config/ftd_core_v1.json`.
- Salida seleccionada principal: `v1/outputs/selected/`.
- Evaluacion M0/M1 experimental: `v2_m1_experimental/artifacts/`.
- Replica phase2 y metricas finales FTD Core v1: `phase2_replica/`.

No se ejecuto FTD nuevamente para preparar esta entrega; solo se copiaron artefactos finales existentes.

## Contenido por bloque

- `README.md`: este indice de entrega.
- `v1/`: FTD Core v1, dossier auditable, reporte de experimento, configuraciones, dashboard HTML y salidas CSV/JSON.
- `v1/outputs/selected/`: resultado principal seleccionado; contiene asignaciones, enlaces, firmas, trayectorias, metricas y manifiesto.
- `v1/outputs/sweep/`: barridos comparativos de configuraciones.
- `v1/outputs/perturbations*/`: pruebas de estabilidad por semillas y caida de enlaces.
- `phase2_replica/`: adjudicacion integrada, metricas de performance, reportes y locks de replica FTD.
- `v2_m1_experimental/`: resultados y manifiestos de la variante experimental M0/M1.

## Dependencias entre archivos

- `v1/FTD_DOSSIER_AUDITABLE_2026_07_22.md` depende de `v1/config/ftd_core_v1_selected.json`, `v1/outputs/selected/manifest.json` y `v1/outputs/selected/*`.
- `v1/dashboard/index.html` consume conceptualmente los outputs de `v1/outputs/selected/`.
- `v1/EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md` resume `v1/outputs/experiment_matrix.csv`, `v1/outputs/threshold_sweep.csv`, `v1/outputs/sweep/*` y `v1/outputs/perturbations*/*`.
- `phase2_replica/04_FTD_CORE_V1_FINAL_PERFORMANCE_REPORT.md` depende de `phase2_replica/01_integrated_adjudication.csv`, `phase2_replica/02_counts_by_stratum.csv`, `phase2_replica/03_v1_performance_metrics.json` y `phase2_replica/05_FTD_CORE_V1_PERFORMANCE_LOCK.json`.
- `v2_m1_experimental/artifacts/15_M0_M1_STABILITY_REPORT.md` depende de `13_M0_M1_DOCUMENT_LEVEL_CHANGES.csv`, `14_M0_M1_AGGREGATE_METRICS.json`, `18_M0_M1_MANIFEST.json` y `19_M0_M1_EXPERIMENT_LOCK.json`.

## Lista de archivos publicados

```text
README.md
phase2_replica/00_SOURCE_HASHES_BEFORE_PROCESSING.md
phase2_replica/01_integrated_adjudication.csv
phase2_replica/02_counts_by_stratum.csv
phase2_replica/03_v1_performance_metrics.json
phase2_replica/04_FTD_CORE_V1_FINAL_PERFORMANCE_REPORT.md
phase2_replica/05_FTD_CORE_V1_PERFORMANCE_LOCK.json
v1/EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md
v1/FTD_DOSSIER_AUDITABLE_2026_07_22.md
v1/PLAN_IMPLEMENTACION_FTD_CORE_2026_07_22.md
v1/PLAN_STATUS_2026_07_22.md
v1/README.md
v1/config/ftd_core_v1.json
v1/config/ftd_core_v1_selected.json
v1/dashboard/index.html
v1/outputs/experiment_matrix.csv
v1/outputs/input_audit.json
v1/outputs/provisional_ai_pair_review.csv
v1/outputs/selected/assignments.csv
v1/outputs/selected/links.csv
v1/outputs/selected/manifest.json
v1/outputs/selected/metrics.json
v1/outputs/selected/signatures.csv
v1/outputs/selected/trajectory_summaries.csv
v1/outputs/stability_pairs.csv
v1/outputs/threshold_0p58_assignments.csv
v1/outputs/threshold_sweep.csv
v1/outputs/perturbations/metrics_by_run.csv
v1/outputs/perturbations/stability_pairs.csv
v1/outputs/perturbations/edge_drop_05_seed123/assignments.csv
v1/outputs/perturbations/edge_drop_05_seed123/metrics.json
v1/outputs/perturbations/edge_drop_05_seed2024/assignments.csv
v1/outputs/perturbations/edge_drop_05_seed2024/metrics.json
v1/outputs/perturbations/edge_drop_05_seed42/assignments.csv
v1/outputs/perturbations/edge_drop_05_seed42/metrics.json
v1/outputs/perturbations/seed_123/assignments.csv
v1/outputs/perturbations/seed_123/metrics.json
v1/outputs/perturbations/seed_2024/assignments.csv
v1/outputs/perturbations/seed_2024/metrics.json
v1/outputs/perturbations/seed_42/assignments.csv
v1/outputs/perturbations/seed_42/metrics.json
v1/outputs/perturbations_edge_0p56/metrics_by_run.csv
v1/outputs/perturbations_edge_0p56/stability_pairs.csv
v1/outputs/perturbations_edge_0p56/edge_drop_05_seed123/assignments.csv
v1/outputs/perturbations_edge_0p56/edge_drop_05_seed123/metrics.json
v1/outputs/perturbations_edge_0p56/edge_drop_05_seed2024/assignments.csv
v1/outputs/perturbations_edge_0p56/edge_drop_05_seed2024/metrics.json
v1/outputs/perturbations_edge_0p56/edge_drop_05_seed42/assignments.csv
v1/outputs/perturbations_edge_0p56/edge_drop_05_seed42/metrics.json
v1/outputs/perturbations_edge_0p56/seed_123/assignments.csv
v1/outputs/perturbations_edge_0p56/seed_123/metrics.json
v1/outputs/perturbations_edge_0p56/seed_2024/assignments.csv
v1/outputs/perturbations_edge_0p56/seed_2024/metrics.json
v1/outputs/perturbations_edge_0p56/seed_42/assignments.csv
v1/outputs/perturbations_edge_0p56/seed_42/metrics.json
v1/outputs/perturbations_edge_0p58/metrics_by_run.csv
v1/outputs/perturbations_edge_0p58/stability_pairs.csv
v1/outputs/perturbations_edge_0p58/edge_drop_05_seed123/assignments.csv
v1/outputs/perturbations_edge_0p58/edge_drop_05_seed123/metrics.json
v1/outputs/perturbations_edge_0p58/edge_drop_05_seed2024/assignments.csv
v1/outputs/perturbations_edge_0p58/edge_drop_05_seed2024/metrics.json
v1/outputs/perturbations_edge_0p58/edge_drop_05_seed42/assignments.csv
v1/outputs/perturbations_edge_0p58/edge_drop_05_seed42/metrics.json
v1/outputs/perturbations_edge_0p58/seed_123/assignments.csv
v1/outputs/perturbations_edge_0p58/seed_123/metrics.json
v1/outputs/perturbations_edge_0p58/seed_2024/assignments.csv
v1/outputs/perturbations_edge_0p58/seed_2024/metrics.json
v1/outputs/perturbations_edge_0p58/seed_42/assignments.csv
v1/outputs/perturbations_edge_0p58/seed_42/metrics.json
v1/outputs/sweep/full_components/assignments.csv
v1/outputs/sweep/full_components/links.csv
v1/outputs/sweep/full_components/manifest.json
v1/outputs/sweep/full_components/metrics.json
v1/outputs/sweep/full_components/signatures.csv
v1/outputs/sweep/full_components/trajectory_summaries.csv
v1/outputs/sweep/full_louvain/assignments.csv
v1/outputs/sweep/full_louvain/links.csv
v1/outputs/sweep/full_louvain/manifest.json
v1/outputs/sweep/full_louvain/metrics.json
v1/outputs/sweep/full_louvain/signatures.csv
v1/outputs/sweep/full_louvain/trajectory_summaries.csv
v1/outputs/sweep/full_louvain_family_gate/assignments.csv
v1/outputs/sweep/full_louvain_family_gate/links.csv
v1/outputs/sweep/full_louvain_family_gate/manifest.json
v1/outputs/sweep/full_louvain_family_gate/metrics.json
v1/outputs/sweep/full_louvain_family_gate/signatures.csv
v1/outputs/sweep/full_louvain_family_gate/trajectory_summaries.csv
v1/outputs/sweep/semantic_only/assignments.csv
v1/outputs/sweep/semantic_only/links.csv
v1/outputs/sweep/semantic_only/manifest.json
v1/outputs/sweep/semantic_only/metrics.json
v1/outputs/sweep/semantic_only/signatures.csv
v1/outputs/sweep/semantic_only/trajectory_summaries.csv
v1/outputs/sweep/semantic_time_named/assignments.csv
v1/outputs/sweep/semantic_time_named/links.csv
v1/outputs/sweep/semantic_time_named/manifest.json
v1/outputs/sweep/semantic_time_named/metrics.json
v1/outputs/sweep/semantic_time_named/signatures.csv
v1/outputs/sweep/semantic_time_named/trajectory_summaries.csv
v1/outputs/sweep/semantic_time_places/assignments.csv
v1/outputs/sweep/semantic_time_places/links.csv
v1/outputs/sweep/semantic_time_places/manifest.json
v1/outputs/sweep/semantic_time_places/metrics.json
v1/outputs/sweep/semantic_time_places/signatures.csv
v1/outputs/sweep/semantic_time_places/trajectory_summaries.csv
v2_m1_experimental/README.md
v2_m1_experimental/artifacts/12_M0_M1_IMPLEMENTATION_NOTE.md
v2_m1_experimental/artifacts/13_M0_M1_DOCUMENT_LEVEL_CHANGES.csv
v2_m1_experimental/artifacts/14_M0_M1_AGGREGATE_METRICS.json
v2_m1_experimental/artifacts/15_M0_M1_STABILITY_REPORT.md
v2_m1_experimental/artifacts/18_M0_M1_MANIFEST.json
v2_m1_experimental/artifacts/19_M0_M1_EXPERIMENT_LOCK.json
v2_m1_experimental/code/00_IMPLEMENTATION_PLAN_FTD_V2_M1_2026_07_22.md
v2_m1_experimental/sealed_review/README.md
```
