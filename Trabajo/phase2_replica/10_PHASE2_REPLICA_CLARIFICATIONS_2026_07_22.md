# Aclaraciones metodologicas a la replica canonica de Fase 2

Fecha: 2026-07-22  
Estado: adenda interpretativa; sin cambios de codigo, parametros, outputs, comunidades o artefactos v1; sin experimentos ejecutados.  
Documento interpretado: `08_PHASE2_CANONICAL_REPLICA_RESPONSE_2026_07_22.md`, SHA-256 `6bb77c2dc78d854ec116c300fdf6eb05618aad8271306946f930fe4926b835f5`.

Esta adenda no reemplaza ni modifica el informe `08`. Restringe el alcance de algunos claims y fija definiciones para experimentos futuros.

## 1. Sobreabstencion de FTD-Core

La formulacion correcta es:

> La sobreabstencion es el error mas claramente observado en la evaluacion provisional disponible de FTD v1.

El resultado `15/20 mismo_proceso` procede de veinte pares seleccionados en la frontera de abstencion. El propio informe provisional define la auditoria como dirigida y niega que sus porcentajes sean estimaciones poblacionales (`../gpt5.6sol/PROVISIONAL_BLIND_REVIEW_REPORT.md:20-28`). No es una muestra aleatoria de las 1.501 abstenciones y no permite estimar que 75% de todas ellas sean incorrectas.

Tampoco permite comparar la magnitud global de la sobreabstencion con mezcla, fragmentacion causada por KNN, perdida de candidatos o errores de firmas. Es una senal diagnostica provisional, producida por IA sobre un estrato pequeno. Por tanto, “error dominante” queda rebajado hasta disponer de una evaluacion comun y representativa de todos los modos de error.

## 2. Fragmentacion e isolados de HEBRA

La formulacion correcta es:

> HEBRA muestra indicadores provisionales de fragmentacion cerca del umbral y posibles omisiones de continuidad entre documentos aislados.

`18/27` solo describe casos determinados del estrato R30: rechazos cercanos con `w in [0,40, 0,45)`. No estima una tasa global de falsos negativos de HEBRA. `11/13` solo describe documentos determinados dentro de una muestra pequena de aislados; no demuestra que 84,6% del universo aislado este sobreabstenido.

Que un documento pertenezca sustantivamente a un proceso no implica que HEBRA tuviera evidencia observable suficiente para asignarlo conforme a sus reglas. Debe separarse (a) continuidad real, (b) disponibilidad de referentes, (c) existencia de un candidato y (d) decision del umbral. La mezcla por chaining permanece como riesgo no resuelto, especialmente en el componente de 170 documentos; no queda desplazada por los indicios de fragmentacion.

Las etiquetas R30/ISO20 provienen de una sola IA y evidencia textual desigual. No permiten declarar un error dominante ni tasas poblacionales (`../fable5/outputs/f4b_v1_performance.json:89-124`; `../fable5/V1_PERFORMANCE_FINAL_2026_07_22.md:42-58`).

## 3. Contrato de alineacion corpus-embeddings en HEBRA

La critica precisa es:

> HEBRA comprueba dimensiones, pero no verifica internamente mediante IDs o manifiesto que el orden de las filas del NPZ corresponda al corpus. La alineacion podria estar garantizada aguas arriba, pero no esta institucionalizada como contrato autonomo dentro del repositorio.

HEBRA carga solo `arr_0`, exige forma `(n,1024)` y asume que el orden del CSV es el del NPZ (`../fable5/src/f2_build_threads.py:56-60,119-135`). Esto demuestra ausencia de verificacion autonoma en tiempo de ejecucion, no una desalineacion ocurrida.

Existe evidencia aguas arriba favorable: `../../../../04_embeddings/01_embeddings_canonicos/active_corpus_embeddings_3742.manifest.json` declara `assembly_rule=active_corpus_order_by_unique_id`, 3.742 filas y cero IDs no resueltos. `../../../../04_embeddings/build_active_embeddings.py:52-126,177-208` ensambla por ID en el orden del corpus. Sin embargo, el NPZ contiene solo `arr_0`; no incluye IDs para una comprobacion independiente posterior.

Para cerrar el punto deben inspeccionarse conjuntamente:

- `04_embeddings/build_active_embeddings.py` y sus pruebas;
- `04_embeddings/01_embeddings_canonicos/active_corpus_embeddings_3742.manifest.json`;
- `04_embeddings/01_embeddings_canonicos/active_corpus_embeddings_3742.npz`;
- `01_bases_de_datos/03_refiltro_api_qwen_y_base_actual/06_base_actual_fusionada_3742_incluidas.csv`;
- cualquier manifiesto o lista de IDs de las fuentes historica y suplementaria.

La resolucion definitiva exige reproducir el ensamblaje o disponer de un hash ordenado de IDs asociado al NPZ. Con la evidencia actual no se afirma desalineacion.

## 4. Umbral 0,58 y caso Bocamina

### 4.1 Reconstruccion cronologica

1. **Protocolo previo.** El plan ordenaba un barrido acotado, seleccion por diagnosticos preinscritos y prohibia usar dossiers conocidos para tuning (`../gpt5.6sol/PLAN_IMPLEMENTACION_FTD_CORE_2026_07_22.md:166-181,244-257`). Bocamina ya figuraba entre cinco dossiers conocidos en `../gpt5.6sol/FTD_DOSSIER_AUDITABLE_2026_07_22.md:264`.
2. **Configuraciones iniciales.** Se probaron variantes semantic-only, firmas parciales, componentes, Louvain completo y Louvain con gate BERTopic (`../gpt5.6sol/run_ftd_core.py:45-76`; resultados resumidos en `../gpt5.6sol/EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md:35-43`). La configuracion base Louvain usaba `.59` (`../gpt5.6sol/config/ftd_core_v1.json:16`).
3. **Barrido automatico.** `command_tune` comparo `minimum_edge_score in {.56,.59,.62,.65}` y `min_margin in {0,.01,.02,.03}` con cobertura, numero de trayectorias, cohesion, margen y diagnosticos de pureza/ARI/NMI frente a BERTopic (`../gpt5.6sol/run_ftd_core.py:213-244`; `../gpt5.6sol/outputs/threshold_sweep.csv`). `.58` no pertenecia a ese grid.
4. **Inspeccion de Bocamina.** El informe reconoce que `.56` unia Bocamina con una trayectoria carbonera amplia y que `.58` fue inspeccionado antes de congelar para mantener 53 trayectorias, recuperar cobertura y evitar esa mezcla (`../gpt5.6sol/EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md:45-49`). Los metadatos locales son coherentes con la secuencia: `threshold_sweep.csv` fue creado antes de `threshold_0p58_assignments.csv`; no sustituyen un log versionado, pero corroboran que `.58` fue una comprobacion adicional posterior al grid.
5. **Efecto sobre la eleccion.** Bocamina afecto directamente la eleccion sustantiva: el criterio narrado para preferir `.58` sobre `.56/.59` incluye conservar su separacion. El mismo informe admite “inspeccion local” y necesidad de holdout (`EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md:109-116`).
6. **Uso posterior.** Bocamina fue presentado como lectura sustantiva del resultado seleccionado (`EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md:78-82`), no como caso ciego confirmatorio. No aparece identificado como evaluacion en `PROVISIONAL_BLIND_REVIEW_REPORT.md` ni hay evidencia de que constituyera un estrato sellado independiente.

### 4.2 Clasificacion

**Seleccion contaminada por Bocamina.** El parametro `.58` debe tratarse como parametro de desarrollo y Bocamina como caso de desarrollo, no evidencia confirmatoria. La etiqueta de configuracion “selected_by_automated_diagnostics” (`../gpt5.6sol/config/ftd_core_v1_selected.json:4`) es incompleta: la decision final incorporo inspeccion sustantiva de un dossier conocido.

Claims rebajados:

- La separacion Bocamina/carbon no confirma calidad fuera de muestra.
- `.58` no puede describirse como seleccionado exclusivamente por diagnosticos automaticos preinscritos.
- Cualquier comparacion de precision o mezcla que dependa de esa separacion necesita un holdout nuevo sin Bocamina ni casos usados durante desarrollo.

## 5. Unidad correcta para M0/M1

“Sobreabstencion documental” significa que un documento que deberia asignarse a una comunidad de proceso permanece abstinente. No equivale a encontrar un par relacionado o incluso un par del mismo proceso.

Para cada documento cuyo estado cambie entre M0 y M1 se debe registrar:

- `document_id`;
- estado M0 y estado M1;
- comunidad candidata;
- documentos representativos de esa comunidad;
- proceso o controversia adjudicada;
- decision `asignacion_correcta | asignacion_incorrecta | debe_abstener | indeterminado`;
- confianza;
- evidencia textual completa.

La adjudicacion debe comparar el documento con la identidad global de la comunidad candidata. Probar que un par pertenece al mismo proceso no demuestra que el documento haya sido asignado a la comunidad correcta: la comunidad podria mezclar procesos o el par podria ser atipico.

La metrica primaria futura es la **reduccion de abstenciones incorrectas con asignacion correcta a comunidad**, con `indeterminado` fuera del denominador principal y sensibilidad contandolo como error. `relacionado` no cuenta como identidad positiva.

## 6. Panel minimo de estabilidad M0/M1

En la corrida no perturbada, la particion Louvain base debe ser identica entre M0 y M1. Solo pueden cambiar los estados asignado/abstencion; cualquier cambio de comunidad invalida la comparacion.

El panel minimo, reportado globalmente, por semilla y por edge-drop, incluye:

1. porcentaje de documentos que cambian `asignado <-> abstencion`;
2. Jaccard del conjunto de documentos asignados;
3. estabilidad de la causa de abstencion;
4. ARI de la particion entre documentos asignados;
5. coasignacion por pares;
6. proporcion de documentos que conservan la misma comunidad;
7. todas las metricas restringidas a IDs compartidos en cada perturbacion;
8. resultados separados por semilla y edge-drop.

ARI de estados por si solo no es suficiente: confunde cambios de cobertura con cambios de particion y puede ocultar desplazamientos individuales.

## 7. Criterios de exito revisados

### Umbral minimo practico

Todos deben cumplirse:

- cobertura aumenta al menos 5 puntos absolutos;
- mezcla no aumenta mas de 5 puntos;
- comunidades permanecen identicas en la corrida no perturbada;
- identidad estricta es no inferior dentro de un margen de `-5` puntos.

### Objetivo sustantivo

- reduccion de al menos 15 puntos absolutos en abstenciones incorrectas, evaluadas documentalmente y con asignacion correcta a comunidad.

### Resultados posibles

- **Exito fuerte:** cumple el umbral minimo practico y el objetivo sustantivo.
- **Mejora limitada:** cumple todo el umbral minimo practico, pero no alcanza la reduccion de 15 puntos.
- **Fracaso:** incumple uno o mas requisitos del umbral minimo practico, altera comunidades, o no demuestra que las nuevas asignaciones sean correctas.

Alcanzar el minimo practico sin el objetivo sustantivo no es fracaso total; demuestra una mejora acotada que no justifica claims fuertes.

## 8. Claims actualizados

| Afirmacion original | Clasificacion | Formulacion corregida | Evidencia requerida |
|---|---|---|---|
| La sobreabstencion es el error dominante de FTD v1. | Se rebaja | Es el error mas claramente observado en la evaluacion provisional disponible. | Muestra representativa de todos los modos de error y universo de abstenciones. |
| `15/20` estima la tasa de sobreabstencion de FTD. | Se precisa | Es un diagnostico del estrato dirigido de frontera; no una tasa poblacional. | Muestreo aleatorio/estratificado documental de las 1.501 abstenciones. |
| HEBRA tiene fragmentacion confirmada o 66,7% de FN. | Se rebaja | Hay indicadores provisionales de fragmentacion en R30 cerca del umbral. | Positivos independientes a lo largo de todo el espacio de candidatos y no candidatos. |
| 84,6% de los aislados HEBRA estan sobreabstenidos. | Se rebaja | `11/13` determinados sugieren posibles omisiones de continuidad en una muestra pequena. | Muestra documental representativa; separar evidencia disponible, candidatura y asignabilidad. |
| Los embeddings HEBRA estan desalineados. | Se precisa | No hay evidencia de desalineacion; falta un contrato autonomo de IDs/orden dentro de HEBRA. | Reejecucion del builder o hash/lista ordenada de IDs ligada al NPZ. |
| KNN=48 omite continuidad de largo plazo. | Queda pendiente | Es una hipotesis plausible, no un defecto medido. | Recall exacto de candidatos para K=48/96/192 sobre positivos nuevos sellados. |
| `.58` fue seleccionado por diagnosticos automaticos independientes. | Se rebaja | `.58` es parametro de desarrollo cuya seleccion fue contaminada por inspeccion de Bocamina. | Holdout nuevo; Bocamina excluido de evidencia confirmatoria. |
| FTD muestra alta identidad interna. | Se precisa | Muestra alta identidad estricta en un estrato pequeno de pares internos adjudicado provisionalmente por IA. | Muestra comun nueva, texto completo, comunidad completa y adjudicadores independientes. |
| FTD o HEBRA tiene superioridad empirica. | Queda pendiente | No existe ganador empirico. | Evaluacion comun, sellada, ciega y comparable con incertidumbre y modos de error completos. |
| El defecto del margen causa la sobreabstencion observada. | Queda pendiente | La inconsistencia esta confirmada en codigo; su efecto causal y magnitud no. | M0/M1 documental bajo las definiciones de esta adenda. |
| La mezcla por chaining de HEBRA esta demostrada. | Queda pendiente | Es un riesgo no resuelto, no un defecto empiricamente demostrado. | Auditoria estructural y adjudicacion full-text del componente de 170 documentos. |

## 9. Estado del informe congelado

El informe `08_PHASE2_CANONICAL_REPLICA_RESPONSE_2026_07_22.md` no fue modificado. Su SHA-256 permanece `6bb77c2dc78d854ec116c300fdf6eb05618aad8271306946f930fe4926b835f5`.

Esta adenda solo restringe y precisa la interpretacion de claims. No se modificaron codigo, parametros, outputs, comunidades ni artefactos v1; no se ejecuto M0/M1 ni ningun otro experimento. No existe ganador empirico.

M0/M1 continua siendo el primer experimento recomendado, sujeto a la unidad documental, el panel de estabilidad y los criterios de exito definidos aqui. Su evaluacion debe usar evidencia nueva y no reutilizar la adjudicacion v1 como confirmacion.
