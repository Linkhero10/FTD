# Linea base del constructo FTD para la auditoria G0

Fecha: 2026-07-26
Estado: preparacion independiente; espera la especificacion H1 de Claude.
Benchmark ejecutado: no.

## Proposito

Fijar lo que FTD afirma antes de leer la futura especificacion de comparabilidad. Este documento
no modifica el crosswalk, FTD v1, K48, el evaluador ni su contrato bloqueado.

## Respuestas desde FTD a las siete preguntas

| Pregunta | Linea base FTD |
|---|---|
| Unidad evaluada | Pares de documentos. FTD predice identidad estricta cuando ambos estan asignados al mismo `trajectory_id`. |
| Claim FTD | Una trayectoria pretende aproximar continuidad documental de un proceso o controversia especifica. No afirma correferencia de acto ni identidad institucional exhaustiva. |
| Operacionalizacion | Comunidad Louvain sobre aristas retenidas y luego abstencion por tamano de comunidad y margen. El algoritmo produce una particion parcial; el significado procesual es una hipotesis sustantiva evaluable, no una propiedad garantizada por Louvain. |
| Claim HEBRA v3 | Pendiente de H1. El crosswalk congelado atribuye al subhilo identidad de proceso especifico, pero G0 debe comprobar que HEBRA v3 mantiene exactamente ese claim y no solo identidad nominal de proyecto. |
| Interseccion candidata | Decision pairwise `mismo_proceso_especifico`. No implica equivalencia entre arquitecturas, ontologias, trayectorias completas o mecanismos de abstencion. |
| Referencia admisible | Una decision humana ciega puede servir como referencia pairwise si el codebook distingue proceso, macroproceso, relacion tematica y acto. Un consenso GPT-Claude solo constituye `provisional_ai_adjudicated_reference_52`. |
| Conclusion maxima | Comparacion acotada de coasignacion estricta sobre los 52 pares y documentos representados. No permite ganador global, validez sociologica del clustering, generalizacion al corpus ni utilidad temporal de trayectorias completas. |

## Metricas

Directamente defendibles, si H1 confirma el constructo comun:

- precision, recall y F1 pairwise, con `mismo_proceso_especifico` como unico positivo;
- coasignacion y Jaccard entre sistemas como acuerdo, no verdad;
- cobertura y abstencion sobre los IDs unicos de la muestra;
- fragmentacion falsa y sobreagregacion pairwise, separando falta de asignacion;
- contencion `trajectory -> macrohilo` como diagnostico secundario direccional.

No defendibles para zanjar la competencia con la muestra actual:

- B-cubed sin `gold_process_id` exhaustivo por documento;
- ARI/NMI como exactitud o verdad sustantiva;
- identidad `trajectory <-> macrohilo`;
- continuidad temporal, interpretabilidad o coherencia de trayectorias completas;
- cobertura poblacional o rendimiento global sobre 3.742 documentos;
- superioridad general de FTD o HEBRA.

## Riesgos que G0 debe intentar refutar

1. **Desajuste claim-mecanismo.** FTD llama trayectoria a una comunidad no ordenada; el codigo no
   demuestra por si mismo continuidad causal, narrativa ni temporal.
2. **Ambiguedad del positivo.** `mismo_proceso_especifico` puede colapsar proyecto, expediente,
   controversia y acto si el codebook no fija fronteras observables.
3. **Sesgo de seleccion.** Una muestra originada en HEBRA puede favorecer sus errores, coberturas o
   unidades. H1 debe documentar seleccion y representacion de positivos, negativos y abstenciones.
4. **Denominador reducido.** Cobertura sobre documentos presentes en 52 pares no equivale a
   cobertura del corpus ni permite comparar todas las comunidades.
5. **Insuficiencia de nivel.** Pairwise F1 no evalua mezcla o fragmentacion de trayectorias fuera de
   los pares muestreados ni su utilidad longitudinal.
6. **Dependencia de referencia.** Consenso IA-IA puede contener errores correlacionados; solo permite
   claims provisionales.

## Criterio de auditoria G0

- `go`: H1 define el mismo positivo estricto, justifica la muestra, limita los claims a pairwise y
  preserva abstencion, macroproceso e indeterminados por separado.
- `revise`: existe interseccion valida, pero faltan definiciones, estratos o limites reparables antes
  de integrar adjudicaciones.
- `no-go`: HEBRA v3 predice un objeto distinto, la referencia no puede observar la interseccion o la
  muestra no identifica la comparacion. En ese caso no se activa el benchmark.

## Evidencia congelada

- `Trabajo/v1/config/ftd_core_v1_selected.json`, SHA-256
  `9c06dfabdc7263bb9e8a3c8e97c068f6a885d7dba8e7821ff10733c071073aca`.
- `Trabajo/v1/src/ftd_core/trajectories.py`, SHA-256
  `4cd8bc966d9a21c6cf149582b5c8073aae07b692c41505977c845ce42639ca0b`.
- `Trabajo/v1/FTD_DOSSIER_AUDITABLE_2026_07_22.md`, SHA-256
  `db4c14440fc772ef216f5364200419d79e0e44aa8fbfdd6fbe1400a92a29a11a`.
- `Trabajo/common_benchmark/FTD_HEBRA_UNIT_CROSSWALK_2026_07_23.md`, SHA-256
  `2a56004e50c427c151d7540daa9a93b7ebd9d3e6b3f332f962dc4b3b5ce6ccf6`.
- `Trabajo/common_benchmark/design/COMMON_BENCHMARK_EVALUATOR_DESIGN_2026_07_23.md`, SHA-256
  `17fd5e093b37cc6da83d2baae69554a8bf87c2d16253ad2240f176e32284d9ed`.

## Estado de la puerta

G0 sigue `awaiting_claude_h1_specification`. Esta linea base no es la auditoria adversarial final y
no autoriza G4, integracion de adjudicaciones ni ejecucion del benchmark.
