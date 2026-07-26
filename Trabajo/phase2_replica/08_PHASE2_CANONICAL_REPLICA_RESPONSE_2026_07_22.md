# Fase 2: replica canonica de HEBRA desde FTD-Core

Fecha: 2026-07-22  
Autor de esta replica: equipo GPT-5.6 Sol / FTD-Core  
Estado: diseno y auditoria; ningun experimento ejecutado; v1 intacta.  
Premisa oficial aceptada: HEBRA conserva ventaja conceptual, FTD-Core ventaja de ingenieria y no existe ganador empirico v1.

## 1. Resumen ejecutivo

HEBRA y FTD-Core intentan recuperar procesos, no topicos, pero resuelven la identidad de manera distinta. HEBRA restringe candidatos a documentos que comparten referentes tipados y luego usa similitud semantica como modulador. FTD parte de vecinos semanticos y usa firmas observables como corroboracion y puntuacion antes de particionar con Louvain.

HEBRA supera a FTD en tipado de evidencia, evaluacion estratificada y falsificacion temporal. FTD supera a HEBRA en contratos, modularidad, pruebas y separacion entre generacion de enlaces, particion y abstencion.

El principal error empirico de FTD v1 es la sobreabstencion: 15/20 pares abstinentes fueron `mismo_proceso`. Existe ademas un defecto confirmado: Louvain se construye con aristas `score >= .58`, pero el margen se calcula usando todas las aristas generadas, incluso las inferiores a `.58`. La propuesta v2 principal corrige solo esa inconsistencia. No adopta HEBRA, no amplia K y no agrega referentes antes de falsar por separado esas hipotesis.

## 2. Reconstruccion fiel de HEBRA

### 2.1 Modelo de grafo

HEBRA implementa un grafo simple, no dirigido, ponderado y temporalmente restringido. Los nodos son documentos. Las aristas son pares con referente compartido, distancia temporal permitida y puntuacion suficiente. El agrupamiento real es conectividad por union-find; por tanto, los hilos son componentes conexos, no comunidades optimizadas.

### 2.2 Representacion documental

Cada documento se representa mediante:

1. objeto: `llm_project_name`;
2. territorio: `llm_main_conflict_place_name`, con fallback a `geo_comuna` o `geo_region`;
3. actores: `llm_demandant_actor_name` y `llm_demanded_actor_name`;
4. embedding canonico de 1.024 dimensiones;
5. fecha ISO;
6. familia BERTopic solo como covariable descriptiva.

La lectura de campos esta en `../fable5/src/f1_5_normalize_referents_v2.py:85-105`. La normalizacion elimina acentos y articulos; la resolucion de alias se limita principalmente a parentesis y siglas compatibles (`f1_5_normalize_referents_v2.py:111-150`). No hay llamada LLM durante HEBRA, pero tres componentes centrales provienen de una capa LLM anterior.

### 2.3 Generacion de candidatos

HEBRA construye un indice invertido `(tipo, referente) -> documentos`; genera todos los pares dentro de cada referente y excluye referentes con frecuencia documental mayor que 400 (`../fable5/src/f2_build_threads.py:148-171`). No existe candidato sin referente compartido: `s_ref <= 0` se descarta (`f2_build_threads.py:173-188`).

El resumen congelado registra 166.959 pares candidatos y 52.945 puntuados (`../fable5/outputs/f2b_idf_v2_L2_threads_summary.json:36-39`).

### 2.4 Funcion de enlace

Los pesos por tipo son objeto `.5`, territorio `.3`, actor `.2. Cada coincidencia se pondera por IDF normalizado; un referente presente en cinco documentos o menos alcanza peso uno (`../fable5/src/f2_build_threads.py:71-86,158-162`).

La puntuacion es:

`w = .7*s_ref + .3*s_emb`

donde `s_emb` es coseno. Parametros: `ALPHA=.7`, `BETA=.3`, `SREF_STRONG=.5`, grid de umbral `{.35,.45,.55}` (`f2_build_threads.py:63-78`).

### 2.5 Tratamiento temporal

La implementacion calcula `dt = abs(fecha_i-fecha_j)`: es simetrica y retrospectiva, no una asignacion online dirigida al pasado (`../fable5/src/f2_build_threads.py:173-190`).

- `dt <= 365`: acepta `w >= tau`.
- `365 < dt <= 1095`: exige `s_ref >= .5` y `w >= tau`.
- `dt > 1095`: no existe candidato.

### 2.6 Construccion y agrupamiento

Para cada umbral, HEBRA une los extremos de toda arista aceptada mediante DSU (`../fable5/src/f2_build_threads.py:200-212`). Selecciona el menor umbral cuyo componente gigante no supera 30% de los documentos fechados (`f2_build_threads.py:247-252`). El elegido es `.45`.

Solo publica componentes con al menos tres documentos (`f2_build_threads.py:254-275`). Resultado: 9.981 aristas, 178 hilos, 1.853 documentos en hilos, cobertura 49,74%, 1.538 singletons, mediana de cuatro documentos y componente maximo de 170 (`../fable5/outputs/f2b_idf_v2_L2_threads_summary.json:58-73`).

### 2.7 Abstencion

HEBRA no estima incertidumbre individual. Un documento queda fuera si carece de componente publicado de tamano al menos tres. No hay score de pertenencia posterior, probabilidad ni mecanismo para distinguir singleton correcto de referente omitido.

### 2.8 Validaciones y estabilidad

La muestra F4-B sella 240 items: positivos por quintil, largos, aceptados/rechazados cerca del umbral, negativos dificiles, candidatos FN e isolados (`../fable5/src/f4b_build_blind_sample.py:1-14`).

La estabilidad elimina 10% de documentos y aplica jitter de fechas +/-7 dias en 20 replicas (`../fable5/src/f4d_stability.py:1-17,137-168`). Reporta Jaccard de aristas y de pares co-hilo; no ARI/NMI (`f4d_stability.py:112-131`).

El nulo condicionado usa 200 pseudo-corpus: 138/178 hilos muestran coherencia semantica significativa, 37/178 duracion corta y 0/178 latencia (`../fable5/F4_REPORT_2026_07_22.md:7-24`). La evaluacion IA externa registra, en su JSON canonico, 88 `mismo_proceso`, 21 `relacionado`, 0 `no_relacionado` y un indeterminado en 110 positivos (`../fable5/outputs/f4b_v1_performance.json:19-86`). No es validacion humana.

### 2.9 Contratos y reproducibilidad

El resumen conserva hashes de corpus, embeddings, referentes y script (`../fable5/outputs/f2b_idf_v2_L2_threads_summary.json:5-12`). El codigo comprueba solo la forma `(n,1024)` del embedding y asume correspondencia por orden de filas (`../fable5/src/f2_build_threads.py:119-146`). No verifica IDs embebidos, duplicados, manifiesto de orden ni dispone de suite automatizada equivalente a FTD.

## 3. Evaluacion critica de HEBRA

### 3.1 Tres fortalezas confirmadas

1. **Evidencia tipada y ponderada por rareza.** Objeto, territorio y actor son canales separados; IDF reduce el peso de referentes ubicuos. Esta estructura esta implementada y queda visible por arista (`f2_build_threads.py:71-86,181-190`).
2. **Muestra de error mejor estratificada.** El sellado incluye zonas de aceptacion, rechazo, largo plazo, negativos dificiles y aislamiento, no solo pares internos/frontera (`f4b_build_blind_sample.py:1-14`).
3. **Falsificacion mas amplia.** Incluye nulo condicionado, ablacion solo referentes, solo embeddings, sin enlaces largos, drop documental y jitter temporal (`../fable5/F4_REPORT_2026_07_22.md:74-88`).

### 3.2 Tres debilidades confirmadas

1. **Dependencia estructural de campos LLM.** La generacion de candidatos exige valores `llm_*`; no es solo etiquetado post-hoc (`f1_5_normalize_referents_v2.py:85-105`).
2. **Fragmentacion por la puerta dura.** Entre 27 rechazos cercanos determinados, 18 son el mismo proceso; entre 13 isolados determinados, 11 pertenecen a un proceso (`../fable5/outputs/f4b_v1_performance.json:89-124` y reporte narrativo `V1_PERFORMANCE_FINAL_2026_07_22.md:42-58`).
3. **Contrato de alineacion incompleto.** La forma del NPZ se verifica, pero el orden de sus filas no se contrasta con IDs o manifiesto; el grafo depende de esa correspondencia implicita (`f2_build_threads.py:119-146`).

Nota de integridad adicional: el informe narrativo rival intercambia resultados L30/U30 y declara confianza 120/73/47 (`../fable5/V1_PERFORMANCE_FINAL_2026_07_22.md:16-29`), mientras el JSON y la adjudicacion original contienen 160/62/18 y L30=24/6, U30=27/2/1 (`../fable5/outputs/f4b_v1_performance.json:13-69`). El JSON es la evidencia usada.

### 3.3 Tres riesgos no demostrados

1. **Encadenamiento transitivo.** Componentes conexos pueden unir procesos distintos mediante una secuencia de aristas localmente plausibles. El componente de 170 documentos aun no demuestra mezcla; requiere la prueba de puentes de la seccion 5.
2. **Error correlacionado de referentes.** Una misma extraccion LLM puede fabricar coincidencias o omitir alias en muchos documentos. La tasa real de ese error no ha sido auditada contra texto completo.
3. **Transferencia de dominio.** La cobertura casi total puede depender del esquema socioambiental y del pipeline Qwen. No se ha probado en otro dominio con objetos/actores distintos.

### 3.4 Error que probablemente reduce

Reduce mezcla tematica gruesa: la similitud semantica por si sola no crea arista. El control solo embeddings colapsa en un gigante de 89,9-99,3%, mientras los referentes lo impiden (`../fable5/F4_REPORT_2026_07_22.md:74-79`).

### 3.5 Error que probablemente introduce

Introduce falsos negativos por cambios de alias, actores, territorio o ausencia de referente, y amplifica fragmentacion/sobreabstencion. Esta direccion esta apoyada por R30 e ISO20, aunque el mecanismo causal exacto requiere ablacion.

### 3.6 Componente transferible

La ponderacion IDF de evidencia compartida es transferible como feature diagnostica. No obliga a importar los campos LLM ni la conectividad de HEBRA.

### 3.7 Componente que no debe adoptarse

No debe adoptarse `s_ref > 0` como puerta obligatoria. Convierte recall de extraccion en techo de recall de procesos y contradice el objetivo de generalizacion.

## 4. Autocritica de FTD-Core v1

### 4.1 Error principal demostrado

La sobreabstencion es el error dominante: 15/20 pares abstinentes fueron `mismo_proceso`, tasa 75% e IC Wilson 53,1-88,8% (`04_FTD_CORE_V1_FINAL_PERFORMANCE_REPORT.md:28-44,69-71`). La evaluacion es IA independiente, no humana, y el estrato usa pares, no documentos aislados.

### 4.2 Defecto de implementacion confirmado

El grafo Louvain conserva solo aristas `score >= minimum_edge_score` (`../gpt5.6sol/src/ftd_core/trajectories.py:103-128`), pero `finalize_assignments` recibe todas las aristas cuando `mechanism == "louvain"` (`trajectories.py:132-138`). El margen usa el maximo score interno menos el maximo externo sobre esa lista (`trajectories.py:46-68`). Por ello una arista inferior a `.58`, que no participo en la comunidad, puede reducir el margen y causar `abstain_low_margin`.

La prueba Louvain existente no cubre este contrato: usa `min_margin=0` y un umbral inferior a todas sus aristas relevantes (`../gpt5.6sol/tests/test_trajectories.py:44-60`). La prueba de margen llama directamente `finalize_assignments`, sin filtrar por umbral (`test_trajectories.py:63-78`).

Esto demuestra inconsistencia de calculo, no demuestra todavia cuanto explica de las 1.501 abstenciones.

### 4.3 Sospecha no demostrada

El techo KNN=48 puede omitir pares del mismo proceso que cambian fuertemente de vocabulario o reaparecen tras anos. Los candidatos se limitan a los 48 vecinos por documento (`../gpt5.6sol/src/ftd_core/pipeline.py:110-140`; config `../gpt5.6sol/config/ftd_core_v1_selected.json:12-17`). FTD v1 nunca midio recall de candidatos contra un conjunto positivo independiente.

### 4.4 Posible sesgo de la adjudicacion v1

- Solo 60 pares, 20 por estrato; intervalos amplios.
- Un unico evaluador GPT-5.6 Thinking.
- Evidencia truncada, no protocolo uniforme de texto completo.
- El estrato abstencion no usa `aislado_correcto | pertenece_a_un_proceso`; por ello la precision de aislamiento no es evaluable (`04_FTD_CORE_V1_FINAL_PERFORMANCE_REPORT.md:73-83`).
- La muestra fue generada desde el espacio de candidatos de FTD y no mide pares positivos ausentes del top-48.

### 4.5 Claim que debe rebajarse

El claim original “mejor precision de proceso provisional” (`../gpt5.6sol/EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md:98-107`) debe rebajarse a:

> FTD v1 muestra alta identidad interna en una muestra pequena adjudicada por una IA, pero no ha medido recall de candidatos, aislamiento documental ni superioridad frente a HEBRA bajo una muestra comun.

La afirmacion de que “precision primero” es una fortaleza practica (`EXPERIMENT_REPORT_FTD_CORE_2026_07_22.md:118-122`) tambien queda condicionada: parte de esa precision puede provenir de abstencion excesiva y del defecto de margen.

### 4.6 Caracteristica que debe preservarse

Debe preservarse la separacion modular entre contrato, firmas, enlaces, particion, metricas y dashboard, junto con validacion de IDs/orden y hashes (`../gpt5.6sol/src/ftd_core/contracts.py:30-108`). Permite probar una hipotesis por vez sin reescribir el sistema.

## 5. Experimentos previos a arquitectura

Ningun resultado de esta seccion se ha ejecutado. Son pruebas de falsacion, no elecciones de arquitectura.

### 5.1 HEBRA: naturaleza del componente de 170 documentos

**Pregunta:** H0000 contiene un proceso o varios, y su union depende de pocas aristas puente?

#### Datos congelados

- Subgrafo inducido por los 170 documentos del mayor hilo L2.
- Solo aristas aceptadas bajo la configuracion publicada `.45/L2`.
- Pesos `w`, `s_ref`, dias y referentes compartidos sin recomputar.

#### Diagnostico estructural

1. Reportar `n`, `m`, densidad, distribucion de grado, componentes biconexos, articulaciones y puentes exactos mediante low-link de Tarjan.
2. Para cada arista medir peso, edge betweenness y embeddedness (triangulos compartidos).
3. Definir antes de mirar resultados tres podas:
   - P0: solo puentes topologicos;
   - P1: aristas sin triangulos y en el cuartil inferior de `w`;
   - P2: top 5% de betweenness y mitad inferior de `w`.
4. Para cada poda medir numero/tamano de componentes, pair retention, continuidad temporal y proporcion de enlaces largos conservados.

#### Particiones comparativas

Sobre el mismo subgrafo sin cambiar candidatos ni pesos:

- componente conexo actual;
- Louvain ponderado;
- Leiden CPM/modularidad con grid de resolucion congelado `{.25,.5,1,1.5,2}`;
- Infomap ponderado no dirigido.

Cada algoritmo usa 20 semillas y perturbaciones edge-drop 5/10% y jitter +/-7 dias. No se elige por modularidad sola.

#### Evaluacion de identidad

Crear una muestra nueva con texto completo:

- 40 pares dentro de comunidades propuestas;
- 40 pares entre comunidades;
- 20 pares que cruzan aristas puente/podadas;
- 20 enlaces largos potencialmente fragmentados.

Solo `mismo_proceso` es positivo. Criterio de exito de una particion: identidad interna >=85%, identidad entre comunidades <=15%, coasignacion perturbada >=.80 y ninguna perdida >10 puntos en enlaces largos adjudicados como mismo proceso. Fracasa si las comunidades son inestables, si los pares entre comunidades siguen siendo el mismo proceso o si la poda fragmenta trayectorias legitimas.

#### Incertidumbre individual sin copiar el margen FTD

Para cada documento, estimar la matriz de coasignacion entre replicas. Definir incertidumbre como entropia normalizada de su distribucion de coasignacion a comunidades consensuadas, junto con `p_modal`, proporcion de replicas en la comunidad modal. Esto usa estabilidad empirica, no diferencia entre scores internos/externos.

### 5.2 FTD: recall de candidatos

**Hipotesis de falsacion:** top-48 puede ser un cuello de botella independiente del scoring y Louvain.

#### Gold nuevo

Construir antes de consultar rankings un conjunto sellado de pares de mismo proceso con texto completo, distribuido por `<=365`, `366-1095` y cambio lexico alto. Incluir duplicados periodisticos, misma instalacion con cambio de actor y reapariciones. Conservar tambien negativos dificiles de proyectos distintos.

#### Rank exacto

Calcular coseno blockwise contra los 3.742 embeddings. Para cada par positivo registrar rango dirigido `i->j`, `j->i` y rango minimo. Un par entra a `C_KNN(K)` si aparece en cualquiera de las dos direcciones y cumple ventana temporal.

Reportar recall con Wilson/BCa por `K in {48,96,192}`, por banda temporal y cambio lexico. Separar:

- pares fuera de top-48 pero dentro de top-96/192;
- pares de largo plazo ausentes incluso en top-192;
- pares fuera de la ventana de 1.095 dias, que son imposibles por politica temporal y no fallas KNN.

### 5.3 FTD: union de candidatos por referentes

Comparar cuatro condiciones sobre el mismo gold, sin modificar clustering:

1. `C_KNN48` actual;
2. `C_KNN96`;
3. `C_KNN192`;
4. `C_KNN48 union C_referentes_tipados`.

`C_referentes_tipados` usa la extraccion HEBRA congelada solo como condicion experimental. Medir recall, candidatos por documento, porcentaje de negativos dificiles incorporados, runtime y memoria. La union solo merece una prueba v2 posterior si mejora recall de largo plazo >=10 puntos con crecimiento <=4x y sin duplicar la tasa de negativos dificiles.

### 5.4 FTD: corroboracion en la puerta semantica estricta

La regla actual acepta toda similitud `>=.84` aunque no exista corroboracion (`../gpt5.6sol/src/ftd_core/links.py:45-55`). Comparar offline:

- G0 actual;
- G1: semantica estricta + al menos una firma literal;
- G2: semantica estricta + referente tipado;
- G3: semantica estricta + dos canales independientes.

No reclusterizar para seleccionar la regla. Primero medir recall de positivos, rechazo de negativos dificiles y composicion `mismo/relacionado/no`. Corroboracion es util solo si reduce mezcla >=5 puntos con perdida de recall <=5; de otro modo se rechaza.

### 5.5 FTD: auditoria del margen

Mantener exactamente las comunidades Louvain v1. Recalcular solo membership, alternative score y estado con:

- M0 actual: todas las aristas generadas;
- M1 coherente: solo aristas retenidas `score >= .58`.

Reportar documentos cuyo estado cambia, cobertura, causa de abstencion, distribucion de margen y resultados en una nueva muestra sellada de documentos cambiantes. Esta prueba identifica causalmente el efecto del defecto sin confundirlo con K, scoring o comunidad.

## 6. Propuesta v2 independiente

### 6.1 Hipotesis principal

**H1-v2:** una parte material de la sobreabstencion de FTD v1 es artefacto de calcular incertidumbre con aristas que no participaron en el grafo; usar solo aristas retenidas reducira sobreabstencion sin degradar identidad interna.

### 6.2 Cambio minimo

En la ruta Louvain, `finalize_assignments` recibiria `retained_links`, igual que la ruta components. No se implementa en esta fase.

### 6.3 Componente preservado

Se preservan KNN48, embeddings, firmas, funcion de enlace, ventana 1.095 dias, umbral `.58`, Louvain, `min_support=5`, `min_margin=.02`, semillas, contratos y outputs v1.

### 6.4 Componente modificado

Solo el universo de aristas usado por membership/alternative score: se eliminan de ese calculo aristas inferiores a `.58`. No se elimina la abstencion.

### 6.5 Metrica primaria

Reduccion pareada de sobreabstencion documental en una muestra nueva con etiquetas explicitas `aislado_correcto | pertenece_a_un_proceso | indeterminado`.

### 6.6 Guardrails

- v1 y sus outputs permanecen inmutables.
- La muestra v1 de 60 no se usa para seleccionar ni afirmar mejora.
- No se cambia ningun otro parametro.
- La particion Louvain debe permanecer bit a bit igual; solo pueden cambiar estados asignado/abstencion.
- `relacionado` nunca cuenta como identidad positiva.

### 6.7 Exito explicito

Todos deben cumplirse en la muestra nueva:

1. sobreabstencion disminuye al menos 15 puntos absolutos;
2. limite inferior del IC95 pareado para cambio de identidad interna es mayor que `-5` puntos;
3. mezcla `relacionado + no_relacionado` no aumenta mas de 5 puntos;
4. cobertura aumenta al menos 5 puntos;
5. ARI de estados bajo perturbaciones reales permanece >=.85.

### 6.8 Fracaso explicito

Fracasa si no cambia materialmente la abstencion, aumenta mezcla >5 puntos, altera comunidades, incumple estabilidad o el beneficio desaparece al contar indeterminados como error.

### 6.9 Riesgo de sobreajuste

El umbral de mejora de 15 puntos se inspira en el error observado, pero no se ajustara ningun parametro. El riesgo principal es que la muestra nueva sobrerrepresente documentos cercanos al margen. La seleccion debe estratificarse antes de revelar M0/M1.

### 6.10 Coste proyectado

Recalculo de asignaciones y metricas: `O(E)` sobre 48.077 enlaces, segundos a pocos minutos en CPU; no requiere embeddings nuevos, GPU ni API. El coste dominante es adjudicar 120-160 items con texto completo.

### 6.11 Estabilidad

Repetir semillas 42/123/2024, edge-drop 5% y document-drop 10%; comparar ARI/NMI, cambio de estados y coasignacion solo en IDs compartidos.

### 6.12 Evidencia nueva necesaria

Muestra sellada de 120-160 items conforme al memorando, decisiones independientes GPT-5.6/Gemini/tercer evaluador, decisiones individuales preservadas, consenso IA etiquetado como provisional y revision focalizada de desacuerdos. No constituye validacion humana.

## 7. Claims permitidos y no permitidos

### Permitidos

- HEBRA implementa una puerta de referentes tipados y FTD una puerta KNN semantica.
- FTD v1 tiene sobreabstencion provisional y un calculo de margen inconsistente con el grafo retenido.
- HEBRA v1 muestra fragmentacion/sobreabstencion provisional y mejor tipado de evidencia.
- Las propuestas de K, referentes, comunidades y margen son hipotesis experimentales.

### No permitidos

- Declarar ganador empirico v1.
- Llamar humana a cualquier adjudicacion IA.
- Afirmar que el defecto de margen explica todas las abstenciones antes de M0/M1.
- Afirmar que H0000 mezcla procesos antes de la auditoria de puentes/full text.
- Adoptar referentes, Leiden/Louvain/Infomap o K192 por atractivo narrativo.
- Evaluar v2 sobre la muestra quemada y presentarla como generalizacion.

## 8. Veredicto personal

### En que supera HEBRA a FTD

En representacion sociologica explicita de objeto-territorio-actores, ponderacion IDF y amplitud del protocolo de falsacion.

### Que adoptaria

Adoptaria la ponderacion por rareza como condicion experimental y posible feature futura, nunca su fuente LLM ni su puerta dura sin evidencia nueva.

### Que rechazaria

Rechazo exigir referente compartido como condicion necesaria universal.

### Sigue FTD siendo defendible

Si, como plataforma experimental auditable, no como modelo empiricamente vencedor. Su modularidad permite aislar el defecto de margen y medir candidate recall sin redisenar todo.

### Base recomendada para v2

Recomiendo FTD-Core como base de ingenieria para el primer experimento v2-M1, mientras HEBRA permanece comparador conceptual. No recomiendo promover ninguno como modelo cientifico definitivo.

### Resultado que cambiaria esta decision

Cambiaria hacia HEBRA si, en una muestra comun nueva con texto completo, su identidad estricta fuese no inferior a FTD y redujera fragmentacion/sobreabstencion al menos 15 puntos, mantuviera estabilidad y demostrara que sus referentes son correctos y transferibles. Descartaria FTD como base si M1 no reduce abstencion y el estudio K demuestra que top-48 pierde sistematicamente enlaces de largo plazo que la union referencial recupera sin mezcla.

## 9. Cierre

La Fase 2 debe comenzar con los experimentos diagnosticos M0/M1 y recall de candidatos, no con una fusion. La primera decision arquitectonica se toma solo despues de conocer si el cuello de botella de FTD esta en candidatos, scoring o abstencion, y si el gigante HEBRA es realmente multicomunitario.
