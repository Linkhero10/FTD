# Informe De Migracion FARO De FTD

Fecha de cierre: 2026-07-25  
Alcance: cuatro directorios `competition/gpt5.6*`  
Destino: `competition/FTD/`

## Resultado

FTD funciona como proyecto FARO V4 autonomo con Git propio. Los cuatro
directorios de origen fueron retirados despues de la verificacion. El
repositorio remoto de GitHub no fue borrado ni modificado.

## Cobertura Y Deduplicacion

| Concepto | Cantidad |
|---|---:|
| Rutas de origen inventariadas | 600 |
| Archivos canonicos | 239 |
| Copias representadas como aliases SHA-256 | 242 |
| Caches regenerables excluidos | 119 |
| Conflictos byte-a-byte preservados | 29 |
| Adaptaciones autorizadas solo de rutas | 10 |

Los 29 conflictos son parte de los 239 archivos canonicos. Conservan variantes
que no eran identicas por bytes, incluidas diferencias LF/CRLF; no se
fusionaron silenciosamente.

## Historial Git

- Repositorio publico: bundle `--all`, HEAD
  `4b92cc548acebf55697e60686d4023b56af37712`.
- M0/M1 experimental: bundle `--all`, HEAD
  `ccb5b906577a1a6247bdcff1e8461ecc96ee383d`.
- Ambos bundles pasaron `git bundle verify` y tienen SHA-256 en
  `Fuentes/repositorios_historicos/REPOSITORY_BUNDLES_MANIFEST.json`.

## Compatibilidad

La nueva profundidad FARO rompia inferencias basadas en `parents[n]` y rutas
absolutas incluidas en locks historicos. Se incorporo
`Trabajo/shared/ftd_paths.py`. Diez cambios de codigo o tests se limitan a
resolver rutas; sus hashes antes/despues estan en
`PATH_COMPATIBILITY_TRANSFORMATIONS.json`. No se modificaron parametros,
scores, comunidades, adjudicaciones ni resultados cientificos.

## Verificacion Posterior Al Corte

- FTD v1: 29 pruebas.
- M0/M1: 9 pruebas.
- Recall de candidatos: 23 pruebas.
- Benchmark comun: 25 pruebas sinteticas.
- Herramientas FARO: 16 pruebas.
- Total: 102 pruebas aprobadas.
- Contrato v1: 3.742 IDs, embeddings 3.742 x 1.024 y hashes canonicos validos.
- Auditor SHA-256: 600 registros, 239 rutas canonicas, cero errores.
- Benchmark comun: `benchmark_executed=false`, sin gold activado.

Evidencia completa: `FINAL_TESTS_POST_CUTOVER.txt` y
`MIGRATION_HASH_AUDIT_POST_CUTOVER.json`.

## Estado Metodologico Preservado

- v1 y K48 permanecen recomendados y congelados.
- M1 no fue promovido.
- El benchmark comun sigue bloqueado hasta un gold final consensuado de 52
  pares y su SHA-256.
- No existe ganador empirico FTD-HEBRA.

