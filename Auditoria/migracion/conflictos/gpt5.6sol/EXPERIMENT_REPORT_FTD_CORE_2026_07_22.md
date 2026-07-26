# FTD-Core: informe de experimento aislado

Fecha: 2026-07-22  
Estado FARO: candidato exploratorio; no promovido; Atlas temporal y fases `00-10` intactos.

## 1. Pregunta y alcance

FTD-Core prueba una hipotesis deliberadamente estrecha: descubrir trayectorias de procesos a partir de enlaces documentales temporales, en vez de volver a agregar componentes a un modelo de topicos. No usa LLM, no reentrena embeddings y no usa familias BERTopic para construir la particion seleccionada.

Todo el codigo, configuracion y evidencia derivada vive en `09_metodologia/faro_model_research/competition/gpt5.6sol/`. Los insumos canonicos son de solo lectura.

## 2. Contrato congelado

| Insumo | Contrato | SHA-256 |
|---|---:|---|
| `01_bases_de_datos/03_refiltro_api_qwen_y_base_actual/06_base_actual_fusionada_3742_incluidas.csv` | 3.742 IDs unicos | `1caf340dfd44622df0998d7e94090a84c534587d1440d7002325f8e519e7ca2f` |
| `04_embeddings/01_embeddings_canonicos/active_corpus_embeddings_3742.npz` | 3.742 x 1.024, orden alineado | `04ea88ee67b6aaa3c76ebf1f913d41e097c52c160491e025e721fca018d0a2a5` |
| `09_metodologia/faro_model_research/promoted_family_assignments.csv` | 3.742, solo diagnostico externo | `713ab29d4a2a176c9daaa89a4a134b0b6ba05677192297fdd3321d64a0ca0b8e` |

Las 3.742 fechas se resolvieron mediante columnas existentes y reglas deterministas. No se sobrescribio corpus, embeddings, familias ni resultados previos.

## 3. Modelo

1. Construye firmas observables por documento: frases capitalizadas literales, lugares por gazetteer literal y terminos TF-IDF.
2. Recupera hasta 48 vecinos semanticos y restringe enlaces a una ventana de 1.095 dias.
3. Puntua por similitud semantica, coincidencia nominal, lugar, vocabulario y proximidad temporal.
4. Conserva enlaces sobre umbral y particiona el grafo con Louvain.
5. Abstiene documentos con soporte menor a 5 o margen menor a `.02`.

Configuracion congelada: `config/ftd_core_v1_selected.json`; umbral de enlace `.58`; semilla `123`; `family_gate=false`.

## 4. Ablaciones

| Variante | Cobertura | Trayectorias | Cohesion | Margen | Lectura |
|---|---:|---:|---:|---:|---|
| Semantica + tiempo, sin firmas | .805 | 13 | .867 | .046 | Mezcla procesos en conglomerados amplios |
| Semantica + tiempo + nombres | .794 | 15 | .865 | .046 | Poca separacion adicional |
| Semantica + tiempo + lugares | .840 | 16 | .862 | .045 | Cobertura alta, menor granularidad |
| Componentes completos | .586 | 31 | .825 | -.005 | Componentes conectados mezclan y reducen margen |
| Completo + Louvain `.59` | .556 | 53 | .893 | .031 | Separa subprocesos con abstencion alta |
| Louvain + gate BERTopic | .521 | 64 | .910 | .040 | Mejor metrica interna, pero deja de ser descubrimiento independiente |

La familia BERTopic fue descartada como gate y conservada unicamente como diagnostico externo. Estas son ablaciones de configuracion: al variar pesos y umbrales no identifican causalmente el aporte aislado de cada firma. La ventana y el decaimiento temporal son estructurales, por lo que no existe una corrida atemporal presentada como comparable.

## 5. Seleccion de umbral

El barrido preregistrado comparo `.56`, `.59`, `.62` y `.65`; tambien se inspecciono `.58` antes de congelar. `.56` retuvo mas documentos, pero unio Bocamina con una trayectoria carbonera amplia. `.59` separo mejor, con cobertura `.556`. `.58` mantuvo las 53 trayectorias y recupero cobertura hasta `.599` sin volver a esa mezcla sustantiva observada.

No se ajusto el umbral despues de la revision ciega provisional.

## 6. Resultado seleccionado

| Metrica | Resultado |
|---|---:|
| Documentos | 3.742 |
| Asignados / abstenciones | 2.241 / 1.501 |
| Cobertura | .59888 |
| Trayectorias | 53 |
| Cohesion | .89084 |
| Margen | .02939 |
| Enlaces aceptados | 48.077 |
| Pureza ponderada contra familia BERTopic | .71352 |
| ARI / NMI contra familia BERTopic | .47419 / .66718 |

ARI, NMI y pureza contra BERTopic son diagnosticos de diferencia y alineacion, no objetivos de entrenamiento ni evidencia de verdad sustantiva.

## 7. Estabilidad real

Se variaron semillas `42/123/2024` y se eliminaron aleatoriamente 5% de los enlaces con tres semillas. En 15 comparaciones por pares:

| Metrica | Minimo | Media | Maximo |
|---|---:|---:|---:|
| ARI | .8682 | .9367 | .9858 |
| NMI | .8937 | .9433 | .9860 |

Esto es mas informativo que repetir una envoltura con semillas internas fijas. No demuestra por si solo identidad social valida.

## 8. Lectura sustantiva

Entre las trayectorias grandes aparecen separadas Bocamina/Coronel (203), hidrogeno en Magallanes (185), salmuera-Albemarle-Salar (170), Fundicion Ventanas (165), alertas Quintero-Puchuncavi-Concon (158), consulta indigena-SQM (149), acuerdo Codelco-SQM (140), Dominga (129) y carbon Tocopilla-Mejillones-Huasco (102).

La separacion de Fundicion Ventanas, alertas territoriales y otras actuaciones industriales es una mejora conceptual respecto de un unico topico territorial. Sin gold, los nombres son descriptores auditables, no etiquetas finales.

## 9. Revision ciega provisional

La codificacion se congelo antes de revelar la clave: `PROVISIONAL_BLIND_REVIEW_REPORT.md`.

| Estrato | Resultado provisional |
|---|---|
| 20 pares internos | 19 mismo proceso, 1 distinto |
| 20 pares de frontera | 6 mismo, 13 distintos, 1 ambiguo |
| 20 pares abstinentes | 15 mismo, 4 distintos, 1 ambiguo |

La precision interna parece alta, pero la abstencion es demasiado agresiva y existe fragmentacion. Esta revision fue hecha por el mismo agente desarrollador y no puede presentarse como validacion humana independiente.

## 10. Contraste con evidencia previa

| Modelo | Cobertura | Cohesion | Estabilidad | Unidad principal | Veredicto relativo |
|---|---:|---:|---:|---|---|
| BERTopic natural | .998-.999 | .865-.867 | ARI .837 | Topico/familia | Mejor backbone semantico; no biografia |
| RollingBERT R1 | .988 | .853 | ARI 1.0 invalido como prueba independiente | Topico temporal K=20 | Tracker util; margen .008 y diversidad .296 |
| RollingLDA TTTA | .982 | .837-.840 | ARI .319 | Topico lexical K=20 | Baseline interpretable; margen negativo |
| OmegaRollingLDA v4 | .982 ajustada | ~.820 | ARI .175 | Topico temporal | Descartado; costo >2x TTTA |
| OmegaEvolve-F/S | .678 en estados | No comparable | ARI .838 | Estado dentro de familia | Avance selectivo, condicionado a BERTopic |
| FTD-Core | .599 | .891 | ARI perturbado .868-.986 | Trayectoria documental | Mejor precision de proceso provisional; cobertura baja |

Las metricas no son totalmente conmensurables porque cambia la unidad analitica. Conforme a `MODEL_BENCHMARK_FINAL.md` y `EXTERNAL_GPU_BENCHMARK_ANALYSIS.md`, FASTopic y ECRTM tampoco justificaron reembedding, GPU ni reemplazo del backbone.

## 11. Fallas y evidencia negativa

- Cobertura nominal `.9995` y cobertura de lugares `.9591` prueban que el extractor literal es demasiado permisivo; no prueban calidad de entidades.
- 1.501 abstenciones son una perdida sustantiva, no una virtud automatica.
- La muestra ciega sugiere sobreabstencion y fragmentacion.
- Persisten residuos editoriales y documentos fuera de dominio.
- Algunas trayectorias de larga duracion pueden seguir representando campos de conflicto, no un proceso unico.
- La seleccion sustantiva de `.58` uso inspeccion local y necesita confirmacion en holdout.

## 12. Veredicto FARO y siguiente paso minimo

FTD-Core demuestra una alternativa diferente y tecnicamente viable: precision primero, enlaces auditables y trayectorias de procesos sin LLM ni GPU. Supera claramente a TTTA y v4 en estabilidad y cohesion, y evita depender de BERTopic para construir la particion. Todavia no demuestra ser el mejor modelo general porque sacrifica 40% de cobertura y carece de gold humano independiente.

Siguiente paso minimo: dos revisores humanos ciegos codifican exactamente los 60 pares congelados; se calcula acuerdo y se adjudican discrepancias. Solo si se confirma la sobreabstencion, se prueba una unica modificacion: recuperar pares abstinentes de alta similitud con una regla de duplicado/continuidad, manteniendo inalterada la particion actual como baseline.

GPU, LLM, reembedding, transferencia de dominio y nuevas capas dinamicas quedan pospuestos hasta que un error humano medido los justifique.

## 13. Artefactos

- Codigo: `src/ftd_core/` y `run_ftd_core.py`
- Configuracion: `config/ftd_core_v1_selected.json`
- Resultado: `outputs/selected/`
- Perturbaciones: `outputs/perturbations_edge_0p58/`
- Revision: `outputs/human_review_blind.csv`, `outputs/provisional_ai_pair_review.csv`
- Dashboard: `dashboard/index.html`
- Pruebas: `tests/`
