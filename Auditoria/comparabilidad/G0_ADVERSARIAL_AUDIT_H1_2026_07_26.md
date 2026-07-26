# Auditoria adversarial G0 de la especificacion H1

Fecha: 2026-07-26
Objeto auditado: `HEBRA/Auditoria/benchmark_comun/ESPECIFICACION.md`.
Veredicto: **REVISE**.
Benchmark ejecutado: no.

## Resumen

H1 demuestra una interseccion defendible pero estrecha: coasignacion pairwise a
`mismo_proceso_especifico`. No supera todavia la puerta G0. El problema v2/v3 es real como
proveniencia conceptual del crosswalk, pero no bloquea el codigo: el evaluador no esta acoplado
a una version de HEBRA y el artefacto v3 ya contiene la columna declarada por contrato.

Los bloqueos restantes son metodologicos: H1 llama ordenado a un par que el contrato trata como
no ordenado; propone intervalos y un panel macro no implementados; usa solapamiento de intervalos
como regla de empate; y permite lenguaje de ventaja sobre una muestra diagnostica seleccionada
desde HEBRA v3.

## Hallazgos

| ID | Severidad | Dictamen | Correccion requerida |
|---|---|---|---|
| G0-01 | alta | A1 esta **parcialmente confirmado y sobredimensionado**. El crosswalk justifica `subhilo` con v2, pero el runner recibe una ruta explicita y no conoce versiones. `v3_node_assignment_all_threads.csv` contiene `subhilo_primario`, exactamente la columna del contrato. La cobertura 0 % de v2 prueba que v2 no debe ser el target; no produce un conjunto vacio si se entrega v3. | Addendum versionado que re-ancle el claim a v3 y contrato de activacion fechado que registre artefacto, hash y columna. No reescribir el crosswalk ni el lock congelados. No modificar codigo. |
| G0-02 | media | La unidad es una **diada no ordenada**, no un par ordenado. El contrato canoniza `(a,b)` y rechaza `(b,a)` como duplicado. | Sustituir `par ordenado` por `par no ordenado de documentos`. |
| G0-03 | alta | La regla `IC disjunto = ventaja; IC solapado = empate` es invalida. El solapamiento no prueba ausencia de diferencia y los sistemas se evaluan sobre los mismos pares. | Con el runner congelado, reportar diferencias observadas sin inferencia. Una comparacion inferencial futura requeriria diferencia pareada preespecificada, no dos IC independientes. |
| G0-04 | alta | El runner no calcula intervalos de confianza, F1 macroprocesual ni Jaccard amplio. Calcula F1 estricto, coasignacion/Jaccard binario, cobertura, diagnosticos estrictos, contencion y bloqueo B-cubed. | Alinear H1 con las metricas implementadas. Cualquier extension exige version nueva, TDD y lock previo a revelar la referencia; no puede introducirse despues de ver resultados. |
| G0-05 | alta | `ventaja acotada` sigue siendo demasiado fuerte. La muestra fue estratificada desde asignaciones y aristas HEBRA v3: 24 intra, 24 inter y 4 abstenciones, solo en H0001/H0002/H0004. | Claim maximo: `mayor acuerdo observado con la referencia provisional en esta muestra diagnostica seleccionada desde HEBRA v3`. No ganador ni estimador poblacional. |
| G0-06 | media | A2 es una contradiccion documental historica, no del evaluador. El codigo bloquea B-cubed con gold pairwise y no usa cierre transitivo. | Addendum del crosswalk que declare B-cubed bloqueado; preservar el original y su lock. |
| G0-07 | alta | C-013 es plausible, pero H6 no puede descomponer `divergencia sustantiva` frente a `variante de redaccion` solo por nucleo de tokens. Coincidencia lexical es un proxy con falsos positivos y negativos. | H6 puede reportarse como diagnostico lexical exploratorio. La descomposicion sustantiva requiere adjudicacion explicita; no debe relabelar automaticamente errores. |
| G0-08 | media | H1 mezcla comparabilidad del constructo con fiabilidad de la referencia. Bajo acuerdo IA no implica necesariamente objetos incomparables. | Separar `no comparabilidad de constructo`, `referencia insuficientemente fiable` e `insuficiencia muestral`. |
| G0-09 | se mantiene | El codebook v3 Nivel A coincide exactamente con las cinco etiquetas del contrato. Solo `mismo_proceso_especifico` es positivo estricto. | Integrar exclusivamente Nivel A. Nivel B se conserva historicamente, pero no activa ni etiqueta el benchmark. |
| G0-10 | se mantiene | El benchmark no prueba la tesis estructural que suspendio HEBRA y no evalua multipertenencia institucional/contenciosa. | Declararlo como limite obligatorio en el informe final. |
| G0-11 | se mantiene | Las decisiones individuales y desacuerdos GPT-Claude son evidencia de procedencia y fragilidad. | Conservar respuestas, hashes, matriz de desacuerdos y resolucion. La referencia integrada no los sustituye. |

## Respuesta G10: version que consume el evaluador

El evaluador **no consume una version** de HEBRA. `run_benchmark()` lee la ruta explicita
`--hebra-assignments`; `normalize_hebra_assignments()` exige la columna indicada por
`hebra_subhilo_source_column`. El contrato bloqueado declara `subhilo_primario` y el artefacto
v3 congelado contiene esa misma columna junto con `doc_id` y `macrohilo_id`.

Consecuencias:

1. no hay incompatibilidad de codigo ni necesidad de ejecutar v2;
2. V1 es documental y contractual, no estructural;
3. el crosswalk congelado no se modifica: se crea un addendum v3;
4. el contrato bloqueado tampoco se reescribe: la futura activacion fechada debe fijar
   `Trabajo/hebra_v3/artifacts/v3_node_assignment_all_threads.csv`, SHA-256
   `0d46a3bf0429b6ed1aba2c99f9266ed5f36f1c5b2892b3066f3c617588c63e30`, y la columna
   `subhilo_primario`.

## Interseccion que sobrevive

La pregunta valida es:

> En los 52 pares diagnosticos seleccionados desde HEBRA v3, ¿que acuerdo observado presenta
> cada sistema con `provisional_ai_adjudicated_reference_52` respecto de identidad estricta de
> proceso especifico?

Esto evalua una decision binaria por diada. No evalua trayectorias completas, orden temporal,
identidad institucional, multipertenencia, cobertura del corpus ni verdad sociologica.

## Condiciones para pasar de REVISE a GO

1. Addendum v3 nuevo, sin modificar crosswalk ni lock publicados.
2. Unidad corregida a diada no ordenada.
3. Panel limitado a lo implementado: pairwise estricto, coasignacion, cobertura, diagnosticos y
   contencion; B-cubed bloqueado.
4. Retirar la regla de IC solapados y el claim `ventaja`. Reportar diferencias observadas y sus
   conteos pareados.
5. H6 declarado proxy lexical exploratorio, no descomposicion sustantiva automatica.
6. Separar no comparabilidad, referencia poco fiable e insuficiencia muestral.
7. Preservar adjudicaciones individuales, desacuerdos y resolucion, usando solo Nivel A para el
   benchmark.

Hasta cumplir estas condiciones, G4 permanece bloqueada. No se modificaron FTD v1, K48,
crosswalk, contrato, codigo, HEBRA ni outputs; no se integraron adjudicaciones ni se ejecuto el
benchmark.

## Evidencia

- H1: SHA-256 `8bc64c715866eefd8b58838dbf025c469b1ae80837e3cce13576b309e5e8231e`.
- Hoja ciega v3: SHA-256 `42eeff28ad545c170e083eeb25ab7398e5b1443c00805151696c8e402323bb90`.
- Artefacto HEBRA v3: SHA-256 `0d46a3bf0429b6ed1aba2c99f9266ed5f36f1c5b2892b3066f3c617588c63e30`.
- Contrato FTD: SHA-256 `de632cf2bb992240cffd87b0deff7f7b62cd8d0c43d6c4cd29bbf4e5d763726f`.
- `contracts.py`: SHA-256 `f3775397f13e8dce5d8939d0d2023db1d9606dd6de12509f3747814bf9df272e`.
- `runner.py`: SHA-256 `11b446f702013fde46f299a3bd0994f49c05ad3ae601489e179b59df4230e54b`.
