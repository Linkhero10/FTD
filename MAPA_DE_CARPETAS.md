# Mapa De Carpetas

| Zona | Contenido | Regla |
|---|---|---|
| `Fuentes/` | Historiales Git y dependencias documentadas | Inmutable |
| `Trabajo/` | Unidades ejecutables por fase | Cambios solo versionados |
| `Productos/` | Catalogo de informes, dashboards y entregas | No duplica blobs |
| `Auditoria/` | Hashes, locks, decisiones, claims y migracion | Append-only |
| `_FARO/` | Gobierno, memoria, indices, skills y herramientas | Plano de control |

`Trabajo/` conserva la topologia relativa necesaria entre `v1`,
`v2_m1_experimental`, `candidate_recall_experiment` y `common_benchmark`.
Esto es una unidad reproducible, no un conjunto de repositorios anidados.

