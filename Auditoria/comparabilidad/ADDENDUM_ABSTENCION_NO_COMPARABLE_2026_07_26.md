# Addendum — abstención no comparable FTD/HEBRA

**Estado:** corrección metodológica previa a ejecución. No modifica FTD K48,
HEBRA, el crosswalk congelado, el gold ni las métricas pairwise.

## Hallazgo

El evaluador reportaba cobertura y tasa de abstención para ambos sistemas, pero
no institucionalizaba que esas tasas representan mecanismos distintos:

- **FTD:** decisión posterior al grafo por soporte y margen.
- **HEBRA v3:** la capa de asignación propaga `llm_project_name` vacío producido
  upstream; no aplica una política posterior comparable.

## Regla corregida

Las tasas y causas se conservan como diagnósticos descriptivos separados. Está
prohibido calcular o interpretar diferencias como ventaja, rankings de prudencia,
curvas conjuntas cobertura-riesgo o no inferioridad entre sistemas.

La fragmentación sigue separando `different_strict_units`, `one_unassigned` y
`both_unassigned`, porque la falta de asignación afecta el embudo pairwise; eso
no convierte las políticas de abstención en equivalentes.

## Cambio de software

`coverage_diagnostics()` y el bloque `claims` emiten guardas explícitas
`raw_rates_directly_comparable=false` y
`abstention_quality_ranking_allowed=false`. Una prueba sintética fija el contrato.

`benchmark_executed=false` permanece intacto.
