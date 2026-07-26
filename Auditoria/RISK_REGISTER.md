# Registro De Riesgos

| Riesgo | Estado | Mitigacion |
|---|---|---|
| Rutas absolutas historicas quedan obsoletas | activo controlado | resolver con `Trabajo/shared/ftd_paths.py`; no reescribir locks |
| Variantes LF/CRLF tienen hashes distintos | activo controlado | snapshot publicado canonico; variantes preservadas como conflictos |
| Paquete comun multi-IA es dependencia externa | activo | ruta declarada y validacion al ejecutar |
| Gold HEBRA de 52 pares aun no resuelto | bloqueador | mantener benchmark bloqueado |
| Caches fueron excluidos | aceptado | inventariados como `excluded_cache`; regenerables |
| Bundle Git puede quedar sin remoto futuro | aceptado | bundle `--all`, hash y verificacion local |

