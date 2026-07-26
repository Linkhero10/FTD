# Registro De Decisiones

| ID | Decision | Razon | Evidencia |
|---|---|---|---|
| D001 | Preservar FTD v1 | Es baseline reproducible; no hay ganador empirico | `Trabajo/phase2_replica/` |
| D002 | No promover M1 | Corrige el universo del margen, pero 12/15 cambios fueron adjudicados incorrectos por GPT/Claude | `Trabajo/candidate_recall_experiment/artifacts/M0_M1_EXTERNAL_VALIDATION_2026_07_22.json` |
| D003 | Mantener K48 | K96/K192 no justificaron su coste/contaminacion | `Trabajo/candidate_recall_experiment/artifacts/FTD_CANDIDATE_RECALL_REPORT_2026_07_22.md` |
| D004 | Bloquear benchmark comun | Falta gold final consensuado; no se activa con una respuesta individual | `Trabajo/common_benchmark/config/common_benchmark_contract.json` |
| D005 | No calcular B-cubed | Falta `gold_process_id` exhaustivo por documento | `Trabajo/common_benchmark/README.md` |
| D006 | Crear FTD FARO autonomo | Cuatro arboles contenian 600 archivos y duplicacion sustantiva | `Auditoria/migracion/PRE_MIGRATION_SOURCE_MANIFEST.json` |
| D007 | Usar snapshot publicado como v1 canonica | Sus hashes son los exigidos por el experimento de recall | `Trabajo/candidate_recall_experiment/tests/test_gold.py` |
| D008 | Adaptar nueve archivos solo por rutas | La profundidad FARO rompia resolucion, no logica cientifica | `Auditoria/migracion/PATH_COMPATIBILITY_TRANSFORMATIONS.json` |

