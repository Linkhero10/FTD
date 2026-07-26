# Handoff FTD

Actualizado: 2026-07-25.

FTD fue consolidado desde cuatro arboles `gpt5.6*` a FARO V4. La migracion
esta cerrada, los origenes fueron retirados y 102 pruebas pasan. El baseline
vigente sigue siendo v1 con K48. M1 no fue promovido. El benchmark comun sigue
bloqueado porque `expected_gold_sha256=null` y no existe gold final consensuado
de 52 pares.

Proximo paso exacto: recibir la resolucion final de desacuerdos GPT/Claude,
construir un unico gold de 52 pares, registrar su hash y ejecutar el benchmark
una sola vez sin recalibrar FTD.

Antes de continuar: leer `START_HERE.md`, `Auditoria/ESTADO_FTD.md` y el lock
del benchmark. No usar una adjudicacion individual como gold.

Correccion 2026-07-26: el evaluador v1.1 conserva cobertura y abstencion como
diagnosticos separados, pero codifica que las tasas FTD/HEBRA no son comparables.
Ver `Auditoria/comparabilidad/ADDENDUM_ABSTENCION_NO_COMPARABLE_2026_07_26.md`.
