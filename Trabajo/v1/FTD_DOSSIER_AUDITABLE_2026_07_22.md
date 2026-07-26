# Expediente auditable: descubrimiento temporal de procesos

## 0. Identificacion y estado

| Campo | Valor |
|---|---|
| Documento | Expediente metodologico y tecnico del modelo en evaluacion |
| Fecha de corte | 2026-07-22 |
| Proyecto | Conflictos socioambientales y transicion energetica en Chile |
| Gobernanza | FARO local del proyecto; Atlas temporal y fases `00-10` permanecen canonicos |
| Estado | Diseno reducido aprobado; implementacion no iniciada |
| Naturaleza | Sintesis auditable de evidencia, decisiones, descartes y protocolo competitivo |
| Documento historico anterior | `docs/superpowers/specs/2026-07-22-faro-trajectory-discovery-design.md` |
| Commit del diseno anterior | `a05be3d` |
| Regla de preservacion | Este expediente no sustituye ni modifica corpus, modelos, dashboards ni resultados existentes |

Este documento no es una transcripcion literal del chat. Es un registro estructurado: distingue hechos verificados, interpretaciones, hipotesis, decisiones y trabajo pendiente. Cuando una afirmacion procede de revision automatizada o de IA se declara provisional.

## 1. Conclusion ejecutiva

El proyecto ya contiene buenos clasificadores y rastreadores de topicos, pero no ha demostrado aun que reconstruya procesos sociales. BERTopic ofrece la mejor particion semantica general. RollingBERT ofrece continuidad temporal operativa, aunque su estabilidad publicada esta inflada por semillas internas fijas. RollingLDA TTTA aporta una linea lexical interpretable, pero es menos estable y fuerza una representacion tematica debil. OTVMF, OmegaRollingLDA v4 y el OmegaEvolve autonomo no justifican promocion. OmegaEvolve-F/S es el avance mas relevante: introduce descubrimiento selectivo de estados dentro de familias BERTopic, con abstencion y buena estabilidad, pero sigue partiendo del topico como contenedor.

La propuesta vigente no es agregar todos los componentes recientes de la literatura. Es probar una hipotesis mas estrecha y sociologicamente relevante:

> Los topicos no son procesos sociales. Un enlace temporal auditable entre documentos, basado en continuidad semantica y firmas observables de actores, lugares, acciones y objetos, puede reconstruir trayectorias mas coherentes que una secuencia de topicos.

El nucleo reutilizara corpus, embeddings y BERTopic existentes. No usara LLM para decidir identidad, fusion, causalidad o promocion. Primero debe superar un protocolo ciego contra los modelos existentes y contra una implementacion independiente de Fable 5. Solo despues se evaluara una combinacion entre agentes.

## 2. Mandato y limites FARO

### 2.1 Pregunta de auditoria

Determinar si es posible descubrir automaticamente conflictos o procesos persistentes en noticias, conservar su identidad cuando cambia el vocabulario y describir cambios de actores, territorios y objetos de disputa, sin convertir cobertura en calidad ni introducir decisiones opacas.

### 2.2 Fronteras canonicas

1. Se conserva Atlas temporal y fases `00-10` como estructura canonica.
2. No se aplica FARO_GLOBAL V4 ni se migra la arquitectura local.
3. Las capas raw, limpias, validadas y candidatas permanecen separadas.
4. Ningun resultado nuevo puede sobrescribir evidencia previa.
5. El corpus activo de 3.742 documentos sigue siendo el universo de prototipo hasta una decision FARO expresa sobre la base candidata.
6. Los dashboards actuales son consumidores, no fuentes de verdad metodologica.
7. La revision de IA es evidencia provisional, no validacion humana independiente.

### 2.3 Estados epistemicos

| Estado | Uso en este expediente |
|---|---|
| Confirmado | Respaldado por artefacto local, contrato, salida o paper primario |
| Probable | Inferencia consistente, aun sin prueba directa completa |
| Exploratorio | Idea que requiere experimento |
| Ambiguo | Evidencia contradictoria o insuficiente |
| No evaluable | Falta artefacto, universo comparable o revision independiente |

### 2.4 Puertas de reemplazo

Un componente solo puede desplazar a otro si usa universo comparable, mejora una metrica relevante, no introduce regresion critica, es estable y trazable, y permite reversibilidad. Una puntuacion agregada alta no compensa una falla de contrato, fuga temporal o mezcla grave de procesos.

## 3. Fuentes de continuidad y gobernanza leidas

### 3.1 Inicio obligatorio

- `START_HERE.md`
- `AGENTS.md`
- `FARO.md`
- `memory-bank/current-handoff.md`
- `CONTINUAR_AQUI.md`

### 3.2 Indices, contratos y rutas

- `config/project_paths.yaml`
- `config/artifact_contracts.yaml`
- `repo_index/artifact_map.yaml`
- `repo_index/pipeline_dag.yaml`
- `CATALOGO_DASHBOARDS.md`
- `05_modelos_topicos/README.md`

### 3.3 Metodologia y comparaciones

- `09_metodologia/METODOLOGIA_MAESTRA.md`
- `09_metodologia/faro_model_research/MODEL_BENCHMARK_FINAL.md`
- `09_metodologia/faro_model_research/EXTERNAL_GPU_BENCHMARK_ANALYSIS.md`
- `09_metodologia/faro_model_research/omegaevolve/FINAL_REPORT.md`
- `docs/superpowers/specs/2026-06-22-omegaevolve-design.md`
- `docs/superpowers/specs/2026-06-21-temporal-conflict-atlas-design.md`
- `09_metodologia/faro_omega_narrative/research_protocol.md`
- `09_metodologia/faro_omega_narrative/methodological_audit.md`
- `09_metodologia/faro_omega_narrative/final_validation_report.md`
- `09_metodologia/faro_omega_narrative/temporal_atlas_methodology.md`
- `09_metodologia/tesis_reactivacion_2026_07_09/puente_bibliografico_y_topic_modeling_v2.md`
- `config/faro_omega_narrative.yaml`
- `07_omega_topic_biography/README.md`

### 3.4 Fuente conceptual externa al repositorio

- `C:\Users\felip\.codex\attachments\085755b3-58fc-47b5-9348-e945bcf402c2\pasted-text.txt`

La reunion registrada en esa fuente redefine la ambicion: no basta mejorar una metrica de topic modeling. El articulo debe responder una pregunta sociologica general mediante el caso chileno y reconstruir biografias de conflictos: emergencia, articulacion, expansion, cambios de vocabulario, actores, territorio y objeto de disputa, extincion o reaparicion y relaciones con otros procesos. La recomendacion metodologica central es preferir un metodo simple y valido que responda una pregunta ambiciosa.

## 4. Universo documental actual

### 4.1 Corpus activo

El contrato vigente apunta a `01_bases_de_datos/03_refiltro_api_qwen_y_base_actual/06_base_actual_fusionada_3742_incluidas.csv`, con 3.742 documentos. Este universo se usa para prototipos comparables porque los embeddings y modelos existentes se construyeron sobre el.

### 4.2 Base candidata auditada

Archivo:

`01_bases_de_datos/03_refiltro_api_qwen_y_base_actual/07_auditoria_y_base_candidata_qwen_2026_06_22.xlsx`

SHA-256:

`61D2D01D30F9A92DDA06F5805DA98594D33EEF2EDC795E9CB44D1B46CCED81F9`

| Evidencia | Resultado |
|---|---:|
| Base candidata | 3.909 documentos |
| Base activa preservada | 3.742 documentos |
| Entrarian | 2.791 |
| Saldrian | 2.624 |
| Permanecerian | 1.118 |
| Cambios de membresia | 5.415 |
| Decisiones auditadas | 27.940 |
| Casos sustantivos de revision | 5.262 |
| Insuficientes tecnicos | 1.345 |
| Revision manual requerida | 169 |
| Titulos normalizados duplicados | 69 |
| Fechas ausentes | 17 |

La magnitud de los cambios impide tratar 3.742 y 3.909 como universos intercambiables. La hoja identifica la revision experta como provisional por IA y prohibe promocion sin revision humana, regeneracion de embeddings, reruns comparables y decision FARO. Una adjudicacion posterior de 104 casos tambien permanece provisional mientras no exista validacion humana independiente.

## 5. Inventario de modelos y evidencia

| Modelo | Estado | Evidencia disponible | Fortaleza | Limitacion critica | Confianza |
|---|---|---|---|---|---|
| BERTopic natural | Backbone promovido provisional | Asignaciones, 28-30 topicos raw, 24 familias, metricas y dashboards | Mejor particion semantica general; alta cobertura y cohesion | Topico no equivale a conflicto ni proceso; revision semantica humana pendiente | Alta sobre metricas; media sobre significado |
| RollingBERT R1 | Tracker temporal activo | Asignaciones, consenso, eventos, contratos y dashboard | Online pasado-solamente; continuidad operacional | ARI=1 afectado por semillas internas fijas; margen y diversidad bajos | Media |
| RollingBERT R4 | Comparativo retrospectivo | Corridas y ARI | Permite contraste retrospectivo | ARI .624 y posible fuga de futuro | Media-baja |
| OTVMF O1 esferico | Candidato simplificado, no promovido | Ablaciones, metricas y comparacion | Cobertura y diversidad lexical altas | Estabilidad inferior a BERTopic; asignacion forzada | Alta para descarte |
| OTVMF completo | Descartado | Ablaciones de anclas, OT y entrenamiento | Exploro alineacion temporal | Anclas y OT perjudicaron; mejor epoca fue la inicial | Alta |
| RollingLDA TTTA | Baseline temporal activo | Tres semillas, contrato mapa, eventos y metricas | Linea lexical interpretable y causalmente austera | ARI bajo, margen negativo, 69 exclusiones | Alta |
| OmegaRollingLDA v4 | Degradado/descartado | Corridas, costos, eventos y metricas | Exploro ajuste evolutivo | Menor estabilidad y cohesion, mayor costo | Alta |
| OmegaEvolve E0-E5 | Experimento autonomo rechazado | Reporte final y ablations | Exploro descubrimiento temporal automatico | No supero gates de forma robusta | Alta |
| OmegaEvolve-F/S | Extension BERTopic promovible como experimental | Estados, trayectorias, eventos y workbook de revision | Descubrimiento selectivo con abstencion y buena estabilidad | Opera dentro de familias; no descubre por si solo biografias de conflictos | Media-alta |
| CobwebTM local | Baseline descartado | Corrida local integrada en OmegaEvolve | No requiere K fijo y admite crecimiento | Orden sensible y ARI local muy bajo | Alta |
| FASTopic | Comparativo GPU | Benchmark externo y analisis FARO | Referente neural eficiente | No justifico reemplazo en el universo comparado | Media-alta |
| ECRTM | Comparativo GPU | Benchmark externo y analisis FARO | Referente neural regularizado | No justifico costo ni reemplazo | Media-alta |
| Atlas de biografias | Infraestructura analitica, no modelo validado | 20 topicos, picos, rupturas y relaciones | Inspeccion temporal y espacial rica | Inspecciona contenedores tematicos, no 20 procesos validados | Alta |

## 6. Auditoria cuantitativa de los modelos principales

### 6.1 BERTopic natural

| Metrica | Resultado observado |
|---|---:|
| Cobertura | .9984-.9995 |
| Cohesion | .8647-.8668 |
| Margen | .0297-.0318 |
| Diversidad | .821-.837 |
| ARI | .8366 |

Veredicto: conservar como backbone y baseline. Sus resultados no demuestran identidad temporal de conflictos; demuestran una particion semantica util.

### 6.2 RollingBERT R1

Configuracion confirmada: K=20, cortes anuales, 17 slices, operacion online pasado-solamente, foundation chunk 7 y semillas exteriores 42/123/2024.

| Metrica | Resultado observado |
|---|---:|
| Cobertura | .987707 |
| Cohesion | .85275 |
| Margen | .00837 |
| Diversidad | .296 |
| ARI informado | 1.0 |

Hallazgo critico: el clustering local emplea internamente la lista fija `[42,123,456,789,1024,2024,4096,8192]`. Cambiar la semilla exterior vuelve a ejecutar el mismo consenso. Por ello, ARI=1 no constituye una prueba independiente de sensibilidad a semillas. Ademas, diversidad y margen muestran topicos cercanos y vocabulario repetitivo.

Veredicto: conservar como tracker y baseline, pero recalcular estabilidad con perturbaciones reales del algoritmo, orden, muestra y embeddings antes de usar ARI=1 como afirmacion cientifica.

### 6.3 OTVMF

| Variante/metrica | Resultado |
|---|---:|
| O1 cobertura forzada | 1.0 |
| O1 cohesion | .8592 |
| O1 margen | .03723 |
| O1 diversidad de terminos | .9933 |
| O1 ARI | .67665 |
| Mejor epoca del modelo completo | 0 |

Las anclas perjudicaron resultados, el transporte optimo redujo estabilidad y las ganancias entrenables/temporales fueron cercanas a cero. La revision ciega simulada no fue independiente.

Veredicto: O1 puede mantenerse como comparativo, pero OTVMF completo queda descartado. No existe evidencia de que supere BERTopic ni de que modele trayectorias sociales.

### 6.4 RollingLDA TTTA

Configuracion: K=20; bloques 2000-2012, 2013-2014, 2015-2016 y anos individuales 2017-2026; tres semillas. Ajusta 3.673 de 3.742 documentos: excluye 52 por tokens insuficientes y 17 por fecha ausente.

| Metrica | Resultado observado |
|---|---:|
| Cobertura | .98156 |
| Cohesion | .837-.840 |
| Margen | Negativo |
| Diversidad | ~.72 |
| ARI | .3192 |

Veredicto: conservar como baseline lexical temporal y como contrato del mapa actual. No promover como mejor modelo. La asignacion negativa en margen y la baja estabilidad limitan la interpretacion de eventos.

### 6.5 OmegaRollingLDA v4

| Metrica | Resultado observado |
|---|---:|
| Documentos ajustados | 3.673 |
| ARI | .1745 |
| Cohesion | ~.820 |
| Margen | Negativo |
| Costo | Mas de 2 veces TTTA |

Los eventos resultaron inestables. Algunos runners heredados aceptan CSV v4 y truncan silenciosamente a `min(len(df), len(emb))`; el benchmark formal, correctamente, detiene la ejecucion ante desalineacion.

Veredicto: descartado como candidato principal. La etiqueta v4 pertenece a este experimento y no autoriza FARO_GLOBAL V4.

### 6.6 OmegaEvolve-F/S

OmegaEvolve es la extension de BERTopic que faltaba en el inventario inicial. Su variante util condiciona el descubrimiento a familias BERTopic y busca estados internos selectivos.

| Evidencia | Resultado |
|---|---:|
| Documentos con familia | 3.578 |
| Documentos con familia y fecha validas | 3.561 |
| Cobertura de estados | .677899 (2.414) |
| Estados candidatos | 37 |
| Estados que pasan gates | 20 |
| Estados rechazados | 17 |
| ARI de estados | .83847 |
| Distancia de continuidad | .0956 |
| Eventos de consenso publicables | 50 |
| Costo aproximado | ~5 s por semilla, sin re-embedding |

Fortaleza: no fuerza una asignacion estructural en todos los documentos. Debilidad: suele producir una trayectoria por familia; carbon presenta dos corrientes concurrentes, pero esto no basta para demostrar descubrimiento general de conflictos. El workbook de revision humana esta pendiente.

Veredicto: mejor componente exploratorio existente para estados, no modelo definitivo de biografias.

### 6.7 CobwebTM local

| Metrica | Resultado observado |
|---|---:|
| Cobertura | ~.989 |
| Margen | .0082 |
| ARI entre semillas/ordenes | .222 |
| ARI contra BERTopic | .138 |
| Tiempo | ~42 s |

Veredicto: mantener como baseline de descubrimiento incremental. Su publicacion ACL 2026 no invalida la evidencia local: el propio metodo reconoce sensibilidad al orden y ausencia de optimo global.

## 7. Que logra y que no logra el Atlas actual

La infraestructura `07_omega_topic_biography` permite inspeccionar cobertura, familias, picos, rupturas candidatas, espacio y relaciones no causales. La validacion final registra:

- 19 trayectorias continuas y 1 topico segmentado provisional.
- 37 picos de cobertura.
- 8 candidatos a ruptura: 1 con soporte provisional, 1 en revision y 6 rechazados.
- Cinco dossiers conocidos para inspeccion: Quintero-Puchuncavi, litio/salares, Dominga/Pascua Lama, Bocamina/descarbonizacion e hidrogeno en Magallanes.

Esos cinco casos no deben convertirse en reglas de descubrimiento. Se reservan como conjunto de evaluacion. El defecto conceptual principal es que una familia tematica sigue funcionando como contenedor. Una biografia social necesita identidad de proceso, participantes, localizacion, objeto, transformaciones y periodos de latencia o reaparicion.

## 8. Revision bibliografica local

El puente bibliografico local reviso 30 Markdown. Siete no deben tratarse como fuentes primarias citables: cuatro sintesis de IA, una referencia ANTM mal indexada y dos preprints sin revision. Sus conclusiones utiles son:

1. BERTopic es contingentemente fuerte, no universalmente superior.
2. RollingLDA aplicado a transicion energetica es el referente de dominio mas cercano.
3. La revision sistematica de 789 estudios de Bernhard-Harrer et al. muestra ausencia de convergencia en validacion y necesidad de transparencia y evaluacion cualitativa.
4. Coherencia automatica, diversidad y estabilidad son necesarias pero no suficientes.
5. El juicio humano debe evaluar utilidad, intrusos, interpretabilidad y distincion entre procesos.
6. CoNTM y L-DNTM ya estaban identificados; no son novedades que obliguen a redisenar el proyecto.

## 9. Literatura primaria de los ultimos seis meses

Ventana de busqueda: 2026-01-22 a 2026-07-22. Se priorizaron papers primarios y se separaron publicaciones revisadas de preprints.

| Paper | Aporte verificable | Relevancia local | Decision |
|---|---|---|---|
| [DVI-DTM, ACL 2026](https://aclanthology.org/2026.acl-long.1318/) | Vista dual oracion/termino temporal, alineacion MI/KL, ranking por relevancia y unicidad; modulo LLM GEA | Confirma valor de separar semantica documental y cambio lexical | Vista dual queda como extension; no adoptar reasignacion LLM en el nucleo |
| [CobwebTM, Findings ACL 2026](https://aclanthology.org/2026.findings-acl.1753/) | Jerarquia incremental, bajo numero de parametros, creacion dinamica sin K fijo | Baseline directo de descubrimiento online | Mantener baseline; resultado local debil impide adopcion |
| [L-DNTM, Findings EACL 2026](https://aclanthology.org/2026.findings-eacl.187/) | Destilacion PLM, OT regularizado por entropia, split/merge y metricas TTC/TTS/TTQ | Aporta metricas temporales y baseline GPU | Reusar metricas; no importar arquitectura sin prueba, pues OT local no ayudo |
| [CoNTM, EACL 2026](https://aclanthology.org/2026.eacl-long.312/) | Prior global mas modelo local para aprendizaje continuo | Referencia para olvido y actualizacion por slices | Extension posterior; requiere volumen y puede perder cambios rapidos |
| [Survey of Modern Topic Modeling, Findings ACL 2026](https://aclanthology.org/2026.findings-acl.326/) | Paso de modelos aislados a sistemas, con cobertura, fidelidad, trazabilidad y costos | Respalda evaluacion sistemica y limites a LLM | Adoptar criterios, no una arquitectura LLM-centrica |
| [LLM-XTM, ACL 2026](https://aclanthology.org/2026.acl-long.170/) | Refinamiento multilingue y auto-consistencia como incertidumbre | Util si el proyecto se expande a otros idiomas | Posponer; auto-consistencia no equivale a verdad |
| [Dynamic Topic Modeling with Higher-Order Hypergraphical Representation, arXiv 2026](https://arxiv.org/abs/2605.28269) | Coocurrencia de orden superior y factorizacion temporal regularizada | Idea para relaciones complejas | Preprint y nivel topico; fuera del nucleo |
| [LLM and Formal Concept Analysis, arXiv 2026](https://arxiv.org/abs/2602.01933) | Compara legibilidad LLM con transparencia FCA en conjuntos pequenos | Ilustra tension legibilidad/estabilidad | Contexto, no evidencia para asignacion estructural |

Conclusiones de la literatura reciente:

- No existe un ganador universal ni un benchmark estandar que convierta novedad arquitectonica en validez substantiva.
- La frontera tecnica enfatiza dinamica, aprendizaje continuo, representaciones duales y evaluacion sistemica.
- Los LLM mejoran etiquetas o refinamientos en ciertos benchmarks, pero agregan costo, variacion y riesgo de alucinacion.
- La principal oportunidad local no es copiar el modelo mas nuevo, sino explotar evidencia que el proyecto ya posee y evaluar identidad de procesos, una tarea que esos papers no resuelven directamente.

## 10. Historia de decisiones de diseno

### 10.1 Ambicion inicial

Se propuso un sistema de dos niveles:

1. Biografias de conflictos o procesos concretos.
2. Corrientes narrativas transversales que conectan casos.

Tambien se acordo que el nucleo debia ser generalizable a otros temas, con un adaptador para noticias, y que el descubrimiento automatico debia combinarse con promocion humana.

### 10.2 Limite acordado para LLM

El modelo debe funcionar sin LLM. Un adaptador opcional podria:

- extraer estructuras con cita literal;
- clasificar roles dentro de un esquema cerrado;
- marcar ambiguedad;
- proponer etiquetas revisables.

No puede:

- inventar hechos ausentes;
- decidir la identidad estructural de un proceso;
- fusionar trayectorias;
- afirmar causalidad;
- promover un resultado a canon.

`qwen3.5:9b` solo seria candidato despues de compararlo con una extraccion no generativa y verificar precision, omisiones, costo y estabilidad.

### 10.3 Primer diseno FTD amplio

El documento historico propuso varias capas: vista dual, eventos, entidades, hipergrafo, estados, corrientes narrativas, evaluacion multimetrica, adaptador LLM y transferencia entre dominios. Era tecnicamente defendible y recogia componentes de la literatura reciente.

### 10.4 Objecion del usuario

La pregunta decisiva fue si se estaba repitiendo el error anterior: incluir demasiadas cosas sin saber que hace interesante al modelo. La respuesta metodologica fue afirmativa. La arquitectura amplia acumulaba mecanismos antes de aislar la contribucion.

### 10.5 Reduccion aprobada

Se retiro del nucleo:

- vista dual aprendida;
- hipergrafos;
- CoNTM y L-DNTM internos;
- CobwebTM como componente;
- LLM;
- segundo corpus;
- dashboard nuevo;
- taxonomia extensa de estados;
- corrientes narrativas transversales automaticas.

Estos elementos no se consideran falsos ni inutiles. Se consideran prematuros. Las corrientes narrativas pueden constituir un segundo componente o articulo solo despues de demostrar biografias.

## 11. Diseno vigente reducido

### 11.1 Nombre de trabajo

`FTD-Core`: FARO Trajectory Discovery, nucleo de descubrimiento de trayectorias.

El nombre es provisional y no debe usarse como afirmacion de originalidad bibliografica.

### 11.2 Hipotesis principal

> H1. El enlace temporal de documentos mediante continuidad semantica y firmas observables de entidades/eventos reconstruye procesos mas coherentes, menos mezclados y mas utiles que el seguimiento de topicos de BERTopic, RollingBERT, RollingLDA TTTA u OmegaEvolve-F/S.

### 11.3 Hipotesis nula

> H0. Las trayectorias no superan a los trackers tematicos existentes en precision de identidad, separacion de casos, estabilidad, utilidad temporal o revision ciega.

### 11.4 Preguntas falsables

1. Puede descubrir procesos conocidos sin recibir un catalogo de casos?
2. Mantiene una identidad cuando cambia el vocabulario pero persisten actores, lugares u objetos?
3. Evita fusionar procesos semanticamente parecidos en territorios o redes de actores diferentes?
4. Una trayectoria agrega informacion util que no entrega una secuencia de topicos?
5. Se abstiene cuando no hay evidencia suficiente?
6. Funciona sobre el mismo universo sin requerir re-embedding ni GPU?

### 11.5 Insumos permitidos

- Corpus activo congelado de 3.742 documentos.
- Embeddings canonicos ya alineados por identificador.
- Asignaciones BERTopic existentes como rasgo auxiliar, no verdad objetivo.
- Fecha, titulo, texto y metadatos disponibles.
- Extracciones deterministas o modelos locales congelados para entidades/lugares.

Queda prohibido usar los cinco casos conocidos como reglas, semillas, lexicos dirigidos o anclas de entrenamiento.

### 11.6 Firmas documentales

Cada documento se representa mediante una firma auditable:

`firma(d) = {embedding, fecha, entidades, lugares, acciones, objetos, familia_tematica_auxiliar}`

Cada elemento debe conservar evidencia de origen: span textual, columna o artefacto. Si una dimension no puede extraerse con confianza, queda ausente; no se infiere por relleno generativo.

### 11.7 Generacion de enlaces candidatos

Solo se comparan pares que pasan puertas previas:

1. Ventana temporal configurable.
2. Vecindad semantica aproximada o familia tematica compatible.
3. Al menos una continuidad observable, salvo candidatos de reaparicion sujetos a umbral mas estricto.

Una puntuacion transparente puede tomar la forma:

`S(i,j) = ws*semantica + we*entidades + wl*lugares + wa*acciones_objetos + wt*proximidad_temporal`

Los pesos se fijan con conjunto de desarrollo, no con los cinco casos de prueba. Ningun puntaje unico autoriza enlaces si una incompatibilidad fuerte, como territorios y actores mutuamente excluyentes, activa una regla de abstencion.

### 11.8 Construccion de trayectorias

La primera implementacion debe comparar solo dos mecanismos simples:

- A: componentes temporales con umbrales y restricciones explicitas;
- B: comunidades temporales/multicapa con penalizacion de saltos.

No se entrenara inicialmente un clasificador de pares. Un modelo aprendido solo se justifica si A y B fallan por un patron identificable y existe gold humano suficiente.

### 11.9 Cambios observables dentro de la trayectoria

Una vez enlazados los documentos, se describen, sin decidir causalidad:

- entradas y salidas de actores;
- desplazamientos o expansion territorial;
- cambios del objeto material o regulatorio;
- variacion lexical;
- intensidad y periodos de silencio;
- bifurcaciones candidatas;
- reapariciones candidatas.

Las etiquetas emergencia, expansion, latencia o reaparicion son descripciones operacionales sujetas a reglas, no estados ontologicos universales.

### 11.10 Abstencion

Un documento puede quedar:

- enlazado a una trayectoria;
- ambiguo entre trayectorias;
- aislado/no asignado;
- fuera de evaluacion por evidencia insuficiente.

La cobertura no se maximiza. La abstencion es correcta cuando evita mezclas o asignaciones sin margen.

### 11.11 Salidas minimas

1. Manifest de corpus, embeddings, parametros, semillas y hashes.
2. Tabla de firmas con evidencia textual.
3. Lista de enlaces candidatos, componentes de puntaje y decision.
4. Asignacion documento-trayectoria con margen y estado de abstencion.
5. Resumen temporal de cada trayectoria.
6. Registro de cambios de actores, lugares y objetos.
7. Metricas por semilla/perturbacion.
8. Paquete ciego para revision humana.

No se construye dashboard en la primera prueba.

## 12. Lo novedoso y lo que no lo es

### 12.1 Contribucion propuesta

La contribucion no es un nuevo embedding ni un nuevo topic model neural. Es un cambio de unidad analitica y evaluacion: del topico como agrupacion de vocabulario al proceso como continuidad documentada y temporal, con canales observables, abstencion y falsacion contra trackers tematicos.

### 12.2 Componentes reutilizados

- Embeddings y BERTopic.
- Contratos de IDs, fechas y corpus.
- Infraestructura de evaluacion temporal.
- Experiencia del Atlas sobre picos, rupturas y relaciones.
- Metricas de estabilidad y diversidad existentes.

### 12.3 Componentes pospuestos

| Componente | Condicion para reconsiderarlo |
|---|---|
| LLM extractor/etiquetador | Ganancia demostrada contra baseline determinista y auditoria de citas |
| Vista dual aprendida | Error de identidad causado especificamente por cambio lexical |
| Modelo de pares aprendido | Gold independiente suficiente y fallo sistematico de reglas simples |
| CoNTM/L-DNTM | Necesidad demostrada de actualizacion continua a escala o split/merge |
| Hipergrafo | Relaciones de orden superior no capturables por firmas/enlaces simples |
| Corrientes narrativas | Biografias primero validadas y separables |
| Segundo dominio | Nucleo local supera gates y se congela |
| Dashboard | Salidas estables y contrato promovido |

## 13. Protocolo de evaluacion

### 13.1 Congelamiento

Antes de implementar se congelan:

- IDs y hash del corpus 3.742;
- embeddings y su alineacion;
- particiones desarrollo/prueba;
- cinco casos conocidos solo para evaluacion;
- presupuesto de tiempo y hardware;
- semillas y perturbaciones;
- baselines y versiones;
- rubrica humana.

### 13.2 Baselines obligatorios

- BERTopic natural.
- RollingBERT R1 con estabilidad corregida.
- RollingLDA TTTA.
- OmegaEvolve-F/S.
- CobwebTM local como referencia incremental.
- Regla trivial: BERTopic + continuidad por similitud solamente.

OTVMF y OmegaRollingLDA v4 permanecen como descartes documentados; no requieren rerun salvo que falte una comparacion estrictamente necesaria.

### 13.3 Metricas tecnicas

- ARI/NMI entre perturbaciones reales.
- Precision y recall de enlaces sobre muestra humana.
- Tasa de mezcla de procesos.
- Tasa de fragmentacion de un mismo proceso.
- Cobertura y abstencion, reportadas juntas.
- Margen de asignacion.
- Continuidad temporal y gradualidad, evitando premiar estancamiento.
- Diversidad y redundancia entre trayectorias.
- Costo, memoria y tiempo.
- Reproducibilidad desde manifest.

### 13.4 Revision humana ciega

La unidad principal no sera solo la etiqueta. Revisores ciegos evaluaran pares de documentos y trayectorias completas:

- misma identidad de proceso: si/no/ambiguo;
- mezcla de casos distintos;
- fragmentacion indebida;
- cambio real de actores/lugares/objetos;
- utilidad para explicar una secuencia temporal;
- interpretabilidad sin ver nombre del sistema.

Las muestras deben incluir positivos faciles, negativos cercanos, cambios lexicales, periodos largos y casos sin informacion suficiente.

### 13.5 Gates de promocion

Falla automaticamente si ocurre cualquiera de estos eventos:

1. Desalineacion silenciosa entre documentos y embeddings.
2. Uso de informacion futura en modalidad declarada online.
3. Uso de casos de prueba como reglas de descubrimiento.
4. Perdida de trazabilidad entre firma y texto.
5. Mezclas graves no detectadas por margen/abstencion.
6. Resultado no reproducible con manifest y semillas.
7. Inferencias LLM estructurales sin evidencia literal.

La promocion requiere mejora humana y tecnica, no solo una metrica automatica.

## 14. Protocolo competitivo: GPT 5.6 Sol frente a Fable 5

### 14.1 Identidad operativa

Para evitar afirmar nombres de producto no verificados, el protocolo usa:

- Agente A: Codex, denominado por el usuario `GPT 5.6 Sol`.
- Agente B: denominado por el usuario `Fable 5`.

La competencia evalua artefactos, no reputacion del modelo base.

### 14.2 Regla de independencia

Cada agente recibe el mismo paquete congelado y trabaja en una carpeta separada. Ninguno puede leer el diseno, codigo, resultados o notas privadas del otro antes del cierre. Ambos pueden leer toda la evidencia historica comun incluida en el paquete.

### 14.3 Encargo identico

Cada agente debe entregar:

1. Hipotesis y limites.
2. Diseno tecnico minimo.
3. Implementacion reproducible.
4. Tests de contratos y fuga temporal.
5. Manifest completo.
6. Asignaciones, abstenciones y trayectorias.
7. Evaluacion contra los mismos baselines.
8. Paquete ciego para humanos.
9. Informe de errores y descartes.
10. Declaracion de cualquier componente no ejecutado.

No se premia cantidad de componentes, longitud del informe ni sofisticacion nominal.

### 14.4 Igualdad de condiciones

- Mismo corpus y particiones.
- Mismos embeddings disponibles.
- Mismo catalogo de herramientas permitido.
- Mismo limite de GPU/CPU y tiempo.
- Mismos baselines.
- Mismas semillas y perturbaciones obligatorias.
- Mismos cinco casos ocultos de evaluacion.
- Prohibicion de cambiar la rubrica despues de ver resultados.

Si un agente necesita una dependencia adicional, debe registrarla y cargar su costo al presupuesto. Un agente puede decidir no usar GPU o LLM.

### 14.5 Rubrica

| Dimension | Peso orientativo | Evidencia |
|---|---:|---|
| Correccion de contratos y trazabilidad | Gate + 15 | Tests, hashes, manifests |
| Precision de identidad | 20 | Pares y trayectorias ciegas |
| Control de mezcla y fragmentacion | 15 | Errores humanos y automaticos |
| Identidad bajo cambio lexical | 10 | Casos de prueba reservados |
| Utilidad temporal/sociologica | 15 | Revision ciega de trayectorias |
| Estabilidad real | 10 | Semillas, orden, bootstrap, perturbacion |
| Abstencion calibrada | 5 | Curva precision-cobertura |
| Interpretabilidad | 5 | Evidencia de firmas y decisiones |
| Costo y reproducibilidad | 5 | Tiempo, memoria, instrucciones de corrida |

Los pesos son orientativos hasta congelamiento. Un gate fallido impide declarar ganador global aunque la suma sea superior.

### 14.6 Cegamiento

Las salidas se renombran Sistema A y Sistema B por una persona o script que no participa en la revision. Las etiquetas descriptivas generadas por cada agente se ocultan en tareas de identidad y se muestran solo en la evaluacion de interpretabilidad. El orden de presentacion se aleatoriza.

### 14.7 Resultado permitido

El protocolo admite cuatro conclusiones:

- gana A;
- gana B;
- empate practico;
- ninguno supera el baseline y no hay modelo promovible.

No se fuerza un ganador.

## 15. Cooperacion despues del cierre

Solo despues de congelar resultados y revelar identidades, los agentes pueden apoyarse mutuamente.

### 15.1 Auditoria cruzada

Cada agente revisa del otro:

- supuestos no declarados;
- posibles fugas;
- errores de alineacion;
- casos de mezcla y fragmentacion;
- discrepancias entre reporte y artefactos;
- componentes cuya complejidad no aporta ganancia.

La revision no puede modificar retroactivamente el resultado competitivo.

### 15.2 Matriz de complementariedad

Se comparan errores documento por documento y trayectoria por trayectoria. La combinacion solo se justifica si los errores son complementarios, no si ambos fallan en los mismos casos.

### 15.3 Formas validas de cooperacion

- Un sistema genera candidatos con recall alto y el otro audita precision.
- Un sistema propone enlaces y el otro calibra abstencion.
- Un sistema prioriza consistencia tecnica y el otro revision sociologica estructurada.
- Los desacuerdos alimentan una cola humana ciega.
- Un ensemble conserva un enlace solo por consenso o usa reglas diferenciadas segun tipo de caso.

### 15.4 Condicion para combinar

El sistema combinado se evalua en un holdout que ninguno uso para ajustar. Solo se adopta si supera a ambos sistemas individuales, conserva trazabilidad y no oculta el origen de cada decision. Si la combinacion solo agrega complejidad, se conserva el sistema individual mas simple.

## 16. Prioridades de trabajo

### P0: preregistro y contratos

| Accion | Beneficio | Costo | Riesgo | Verificacion |
|---|---|---|---|---|
| Congelar universo, hashes y particiones | Comparabilidad | Bajo | Filtracion accidental del holdout | Manifest y test de IDs |
| Corregir prueba de estabilidad RollingBERT | Baseline honesto | Bajo-medio | Cambiar conclusiones previas | Perturbaciones reales |
| Definir rubrica ciega | Evita ajuste post hoc | Medio | Muestra humana insuficiente | Formulario y doble codificacion |
| Definir firma minima | Trazabilidad | Bajo | Extracciones incompletas | Spans y tasas de ausencia |

### P1: prototipos independientes

| Accion | Beneficio | Costo | Riesgo | Verificacion |
|---|---|---|---|---|
| Implementar enlace simple A/B | Prueba la hipotesis central | Medio | Umbrales sobreajustados | Desarrollo separado de prueba |
| Medir precision-cobertura-abstencion | No confunde cobertura con calidad | Medio | Gold pequeno | Intervalos y auditoria de errores |
| Comparar con trackers existentes | Estima aporte incremental | Medio | Universos no alineados | Contrato estricto |

### P2: extensiones condicionadas

| Accion | Beneficio | Costo | Riesgo | Verificacion |
|---|---|---|---|---|
| LLM con citas literales | Mejor extraccion/etiquetas | Medio-alto | Alucinacion y variacion | Baseline no generativo y doble corrida |
| Corrientes transversales | Segundo nivel teorico | Alto | Volver a mezclar topico y proceso | Solo sobre biografias validadas |
| Transferencia de dominio | Generalizacion | Alto | Otro universo/semantica | Corpus externo congelado |
| GPU dinamica avanzada | Posible ganancia temporal | Alto | Costo sin aporte | Solo si error local lo justifica |

## 17. Ajustes locales, revision humana y GPU

### 17.1 Reproducibles localmente

- Congelamiento y manifests.
- Auditoria de alineacion.
- Extraccion determinista de firmas.
- Enlaces A/B.
- Perturbaciones y metricas.
- Comparacion de baselines existentes.
- Generacion de paquetes ciegos.

### 17.2 Revision humana ciega

- Identidad de pares.
- Mezcla y fragmentacion.
- Utilidad de trayectorias.
- Cambios reales de actores, lugar y objeto.
- Interpretabilidad y etiquetas.
- Resolucion de desacuerdos entre agentes.

### 17.3 Experimentos que podrian justificar GPU

- Re-embedding del corpus candidato 3.909 una vez promovido.
- Vista dual aprendida si el error dominante es cambio lexical.
- L-DNTM/CoNTM si se prueba necesidad de split/merge o aprendizaje continuo.
- Clasificador de enlaces si existe gold suficiente.

Ninguno esta justificado antes de la prueba minima.

## 18. Riesgos y mitigaciones

| Riesgo | Probabilidad | Impacto | Mitigacion |
|---|---|---|---|
| Reetiquetar topicos y llamarlos procesos | Alta | Critico | Gold de identidad y comparacion con regla trivial |
| Fusionar conflictos similares | Alta | Alto | Lugares/actores, incompatibilidades y abstencion |
| Fragmentar un conflicto con cambio lexical | Media-alta | Alto | Casos reservados y continuidad no lexical |
| Sobreajustar a cinco casos conocidos | Alta | Critico | Ocultarlos hasta evaluacion |
| Inflar estabilidad por semillas nominales | Confirmado en baseline | Alto | Perturbaciones reales |
| Confundir cobertura con calidad | Alta | Alto | Curva precision-cobertura y errores |
| LLM alucina estructura | Media-alta | Alto | Fuera del nucleo; citas y baseline |
| Complejidad sin contribucion | Alta | Alto | Un componente nuevo por vez |
| Fuga temporal | Media | Critico | Tests past-only y timestamps |
| Desalineacion corpus-embedding | Media | Critico | Fallar en vez de truncar |
| Validacion humana insuficiente | Alta | Alto | Muestreo estratificado y desacuerdos |
| Resultado competitivo no comparable | Media | Alto | Paquete y presupuesto congelados |

## 19. Registro de afirmaciones

| Afirmacion | Estado | Evidencia | Que falta |
|---|---|---|---|
| BERTopic es el mejor backbone local actual | Confirmado provisional | Benchmark final y metricas | Revision humana semantica completa |
| RollingBERT ARI=1 prueba estabilidad total | Refutado | Semillas internas fijas | Perturbacion independiente |
| OTVMF mejora BERTopic | Refutado | Ablaciones y ARI | Nada para descarte actual |
| TTTA es baseline temporal util | Confirmado | Contrato, outputs y dashboard | Revision humana independiente |
| OmegaRollingLDA v4 merece promocion | Refutado | ARI, cohesion, costo | Nada para descarte actual |
| OmegaEvolve-F/S descubre estados selectivos | Confirmado | 37 estados, gates, ARI | Revision humana de estados |
| OmegaEvolve-F/S descubre biografias de conflictos | No demostrado | Opera dentro de familias | Gold de procesos |
| Atlas contiene 20 biografias sociales validadas | Refutado | Informe de validacion | Nueva unidad de identidad |
| LLM es necesario | Refutado como requisito | Diseno y riesgos bibliograficos | Benchmark opcional |
| Vista dual es necesaria | Exploratorio | DVI-DTM | Patron local de error |
| FTD-Core supera trackers | Exploratorio | Hipotesis | Implementacion y evaluacion ciega |
| Dos agentes combinados seran mejores | Exploratorio | Ninguna aun | Errores complementarios y holdout |

## 20. Decisiones abiertas

Estas decisiones se congelan antes de implementar, no durante la prueba:

1. Ventana temporal maxima y regla de reaparicion.
2. Extractor determinista de entidades y lugares.
3. Definicion operacional de objeto y accion.
4. Mecanismo A/B exacto.
5. Tamano y seleccion de muestra humana.
6. Pesos definitivos de la rubrica competitiva.
7. Presupuesto identico para ambos agentes.
8. Responsable del cegamiento y custodia del holdout.

## 21. Siguiente paso minimo

Crear un paquete de preregistro de solo lectura que congele corpus 3.742, embeddings, baselines, particiones, casos ocultos, rubrica, semillas y presupuesto. Luego entregar exactamente ese paquete a los dos agentes. No corresponde aun instalar dependencias, reentrenar modelos, promover la base 3.909 ni crear dashboard.

## 22. Criterio de cierre

Este expediente queda completo como registro del razonamiento hasta el corte. No declara que FTD-Core sea el mejor modelo, ni que alguno de los agentes vaya a ganar. Declara una hipotesis mas pequena que el diseno anterior, conserva los descartes, define como podria ser refutada y evita que la cooperacion posterior contamine la comparacion independiente.
