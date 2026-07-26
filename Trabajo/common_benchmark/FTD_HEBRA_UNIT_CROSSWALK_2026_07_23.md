# Correspondencia de unidades FTD-Core y HEBRA

Fecha: 2026-07-23  
Estado: especificacion metodologica; benchmark no ejecutado; FTD-Core K48 congelado.

## 1. Fuentes inspeccionadas

- Especificacion comun de Claude:
  `fable5/hebra_v2_experimental/out_of_sample_benchmark/FTD_HEBRA_COMMON_BENCHMARK_SPEC.md`
  (SHA-256 `f2ebf9d56d972ab2696895bb80109898d9421756f84aa024570514a3f81f9932`).
- Configuracion congelada FTD K48:
  `v1/config/ftd_core_v1_selected.json`
  (SHA-256 `9c06dfabdc7263bb9e8a3c8e97c068f6a885d7dba8e7821ff10733c071073aca`).
- Construccion de trayectorias FTD:
  `v1/src/ftd_core/trajectories.py`
  (SHA-256 `4cd8bc966d9a21c6cf149582b5c8073aae07b692c41505977c845ce42639ca0b`).
- Jerarquia HEBRA:
  `fable5/hebra_v2_experimental/src/build_hierarchy.py`
  (SHA-256 `2fcc14e0576d66ec939b431c219460935ae544f8b7d2a74ffcff3319dd1c723f`).
- Diccionario de subhilos:
  `fable5/hebra_v2_experimental/src/subthread_dictionary.py`
  (SHA-256 `5154dc06fc7c61259c1340f547e7ddbc2a3624d5280c747a3535563895f65737`).

## 2. Correccion principal a la especificacion comun

El tamano medio de los grupos no determina equivalencia conceptual.
`trajectory` de FTD y `macrohilo` de HEBRA comparten una procedencia
estructural basada en grafos, pero no formulan el mismo claim:

| Unidad | Construccion | Claim sustantivo |
|---|---|---|
| FTD `trajectory_id` | comunidad Louvain sobre aristas temporales y semantico-estructurales retenidas; despues aplica abstencion por soporte y margen | trayectoria de un proceso o controversia documental |
| HEBRA `macrohilo_id` | componente conexo del grafo HEBRA v1 | macroproceso amplio que puede contener procesos especificos distintos |
| HEBRA `subhilo_id` | normalizacion determinista del objeto/proyecto/contrato/consulta explicito dentro del macrohilo | proceso especifico dentro del macroproceso |

Por tanto:

1. La correspondencia sustantiva primaria es **FTD trajectory ↔ HEBRA
   subhilo procesual**.
2. La correspondencia secundaria es **FTD trajectory → HEBRA macrohilo**,
   como relacion de contencion, no como identidad uno-a-uno.
3. HEBRA macrohilo no tiene equivalente nativo exacto en la salida K48
   seleccionada. Un componente conexo derivado de las aristas FTD seria una
   vista nueva y deberia declararse separadamente, nunca llamarse
   `trajectory`.

FTD trajectory ocupa una posicion intermedia en la implementacion: es una
comunidad de grafo, como las particiones exploradas dentro de HEBRA, pero su
objetivo declarado es identidad procesual especifica, como el subhilo.

## 3. Correspondencia explicita

Sea `T(d)` la trayectoria FTD, `M(d)` el macrohilo HEBRA y `S(d)` el
subhilo HEBRA para el documento `d`.

| Situacion | Interpretacion permitida |
|---|---|
| `T(a)=T(b)` y `S(a)=S(b)` | acuerdo de coasignacion a proceso especifico; no prueba por si solo que el proceso sea correcto |
| `T(a)=T(b)`, `M(a)=M(b)`, `S(a)≠S(b)` | posible mezcla de procesos especificos por FTD, o sobredimensionamiento del diccionario HEBRA; requiere adjudicacion |
| `T(a)≠T(b)`, `S(a)=S(b)` | posible fragmentacion FTD, o subhilo HEBRA demasiado amplio; requiere adjudicacion |
| `T(a)≠T(b)`, `M(a)=M(b)`, `S(a)≠S(b)` | separacion compatible con ambos niveles; no es falso negativo macroprocesual |
| mismo `T`, distintos `M` | posible mezcla macroprocesual FTD o error de macrohilo HEBRA |
| FTD abstiene y HEBRA usa `SIN_SUBHILO_ESPECIFICO` | acuerdo solo en no asignar proceso especifico; las causas no son equivalentes |
| FTD asigna y HEBRA usa `SIN_SUBHILO_ESPECIFICO` | caso no resuelto en nivel estricto, no error automatico de ninguno |
| HEBRA multiasigna subhilos | no existe equivalente nativo en la particion dura FTD; usar comparacion por conjuntos o sensibilidad con asignacion primaria |

La relacion esperable es muchos-a-muchos en el nivel estricto: una
trayectoria puede mezclar varios subhilos y un subhilo puede fragmentarse
en varias trayectorias. En el nivel amplio se espera que cada trayectoria
quede mayoritariamente contenida en un macrohilo, mientras un macrohilo
puede contener varias trayectorias.

## 4. Universo y abstencion

El denominador principal debe ser el conjunto de IDs compartidos por las
salidas congeladas. Deben publicarse ademas dos coberturas diferentes:

1. **Cobertura macro**: documento asignado a algun macrohilo HEBRA.
2. **Cobertura estricta**: documento con `trajectory_id` FTD o con
   `subhilo_id` HEBRA especifico.

`abstain_low_support` y `abstain_low_margin` de FTD excluyen al documento
de una trayectoria. `SIN_SUBHILO_ESPECIFICO` de HEBRA lo excluye solo del
nivel estricto, pero conserva su pertenencia al macrohilo. Pueden colapsarse
como `sin_asignacion_estricta` para una tabla de decision comun, conservando
siempre la causa original en columnas separadas. No deben compararse como
si fueran el mismo mecanismo.

## 5. Metricas directamente comparables

Solo son directas si usan los mismos IDs, el mismo nivel y el mismo
conjunto ciego de adjudicaciones:

| Metrica | Unidad y condicion |
|---|---|
| Precision, recall y F1 pairwise de identidad estricta | `T` frente a `S`, usando `mismo_proceso_especifico` como unico positivo estricto |
| Precision, recall y F1 macroprocesual | pares dentro de `T` o `M`, usando `mismo_proceso_especifico ∪ mismo_macroproceso` como positivo amplio; reportar aparte del estricto |
| Matriz de coasignacion y Jaccard pairwise | pares compartidos, con positivos estrictos y amplios en paneles separados |
| ARI y NMI | acuerdo descriptivo entre `T` y `S` sobre IDs conjuntamente asignados al nivel estricto; no son exactitud ni validacion |
| B-cubed precision/recall/F1 | IDs conjuntamente evaluables; admite diferencias de numero y tamano de grupos |
| Cobertura estricta y tasa de no asignacion estricta | mismo universo de IDs; causas originales separadas |
| Exactitud de decision y kappa contra adjudicacion | mismo codebook, mismos casos y evaluadores; por sistema, no entre muestras distintas |
| Pureza de contencion `T→M` | fraccion dominante de cada trayectoria dentro de un macrohilo, ponderada y no ponderada |
| Fragmentacion `M→T` y `S→T` | numero efectivo y distribucion de trayectorias por macrohilo/subhilo; descriptiva, no ranking aislado |

Los `indeterminado` se excluyen del denominador principal y se presenta
sensibilidad contandolos como error. `relacionado_tematicamente` nunca se
convierte en identidad positiva.

## 6. Metricas no directamente comparables

| Metrica o resultado | Motivo |
|---|---|
| Numero de grupos y tamano medio | universos, granularidades y abstenciones diferentes |
| Cobertura FTD global vs cobertura de subhilo dentro de H0000 | denominadores y niveles distintos |
| Margen y soporte FTD vs `SIN_SUBHILO_ESPECIFICO` | mecanismos y escalas diferentes |
| Recall KNN, paso de umbral y embudo FTD | HEBRA no publica el mismo universo de candidatos ni las mismas puertas |
| Peso de puente HEBRA vs score de arista FTD | funciones de enlace distintas |
| Cohesion semantica, pureza BERTopic o pureza por familia | diagnosticos con referentes y formulas diferentes |
| 93,6% de pureza HEBRA vs revision interna FTD | muestras, seleccion, codebooks y posible contaminacion diferentes |
| Estabilidad actual | FTD usa semillas y edge-drop; HEBRA v2 prueba determinismo y orden de entrada |
| Tiempo y memoria actuales | hardware, alcance del pipeline y universos no homologados |
| Longitud temporal o continuidad | HEBRA macro/subhilo no optimiza ni reporta la misma funcion temporal |
| Exactitud de etiquetas nominales | los IDs de cluster no tienen correspondencia semantica predefinida |

La estabilidad y el coste solo serian comparables bajo perturbaciones,
hardware, medicion y universo comunes preespecificados.

## 7. Panel comun recomendado

La futura ejecucion debe tener tres paneles, sin fusionarlos:

1. **Identidad estricta**: FTD trajectory frente a HEBRA subhilo.
   Metrica primaria: F1 pairwise estricto con intervalo de confianza.
2. **Continuidad amplia**: contencion de trayectorias y subhilos dentro de
   macrohilos, mas recall macroprocesual. No usar este panel para premiar
   conglomerados amplios indiscriminados.
3. **Decision y cobertura**: asignacion estricta, abstencion estricta y
   causas por sistema sobre el mismo universo.

El conjunto ciego comun debe incluir coasignaciones internas, separaciones,
pares de largo plazo, negativos tematicos dificiles y documentos no
asignados. El codebook comun debe mantener cinco resultados:
`mismo_proceso_especifico`, `mismo_macroproceso`,
`relacionado_tematicamente`, `no_relacionado`, `indeterminado`.

## 8. Decision

Para el benchmark comun, fijar:

- comparacion primaria: `FTD_UNIT=trajectory_id` contra
  `HEBRA_UNIT=subhilo_id`;
- analisis secundario: contencion de `trajectory_id` y `subhilo_id` dentro
  de `macrohilo_id`;
- sin equivalente FTD directo para `macrohilo_id`;
- sin colapsar abstenciones causales ni multiasignacion;
- sin usar ARI/NMI como evidencia de verdad sustantiva;
- sin ejecutar hasta congelar universo, muestra, codebook y adjudicadores.

No se ejecuto el benchmark. No se modificaron K48, margen, soporte, umbral,
Louvain, corpus, embeddings ni artefactos FTD.
