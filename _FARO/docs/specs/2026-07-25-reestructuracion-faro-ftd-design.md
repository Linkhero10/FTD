# Diseno De Reestructuracion FARO De FTD

Fecha: 2026-07-25  
Estado: aprobado por el usuario  
Alcance: exclusivamente los directorios `competition/gpt5.6*`

## Objetivo

Convertir FTD en un proyecto FARO V4 autonomo y comprensible, con Git propio,
sin modificar HEBRA/Fable, sin borrar el remoto GitHub y sin alterar los bytes
de artefactos historicos o congelados.

## Frontera

Origenes incluidos:

- `gpt5.6sol/`
- `gpt5.6sol_github_public/`
- `gpt5.6sol_v1_postcompetition/`
- `gpt5.6sol_v2_m1_experimental/`

El repositorio publico se considera procedencia historica. Sus historiales Git
se conservan como bundles locales, pero el nuevo repositorio FTD no depende de
su remoto.

## Arquitectura

La raiz contiene solo `Fuentes/`, `Trabajo/`, `Productos/`, `Auditoria/`,
`_FARO/` y los entrypoints FARO.

- `Fuentes/`: adjudicaciones recibidas, especificaciones externas y bundles de
  repositorios historicos.
- `Trabajo/`: unidades ejecutables preservadas: FTD-Core v1, replica de fase 2,
  M0/M1, recall de candidatos y benchmark comun.
- `Productos/`: catalogo de informes, dashboards y paquetes de revision. Los
  duplicados de productos ya presentes en unidades ejecutables se representan
  mediante indices, no mediante una segunda copia.
- `Auditoria/`: locks, manifiestos, decisiones, claims, estados, inventario de
  migracion y equivalencia de hashes.
- `_FARO/`: configuracion, memoria, indices, evaluaciones, skills, contexto y
  documentacion de gobierno.

## Deduplicacion

Cada archivo de origen se registra antes de migrar con ruta, tamano y SHA-256.
Un hash tiene una sola ruta canonica. Todas las rutas historicas adicionales
quedan en `path_aliases.csv`. La deduplicacion nunca mezcla archivos con bytes
distintos aunque compartan nombre.

La precedencia canonica es:

1. unidades originales de desarrollo;
2. componentes nuevos existentes solo en el repositorio publico;
3. artefactos postcompetencia;
4. copias de entrega/publicacion.

## Preservacion Y Compatibilidad

- Los Git anidados se exportan con `git bundle create --all` y se documentan
  con HEAD, ramas y remotos.
- Los archivos congelados no se reescriben para corregir rutas.
- Las rutas operativas se resuelven mediante configuracion nueva o wrappers de
  compatibilidad fuera de los artefactos congelados.
- Las rutas absolutas historicas permanecen como evidencia, marcadas como
  `historical_path`.
- Los caches se inventarian, pero no se promueven como evidencia ni se
  versionan en el nuevo Git.

## Verificacion

La migracion solo puede retirar los origenes cuando:

1. cada archivo no-cache tenga ruta canonica o alias;
2. el SHA-256 canonico coincida con el origen;
3. los bundles Git sean verificables;
4. las suites ejecutables pasen desde la nueva estructura;
5. los artefactos congelados seleccionados mantengan hash;
6. el lock de migracion declare explicitamente cualquier excepcion.

## Rollback

La migracion se construye primero por copia en `FTD`. Los cuatro origenes se
retiran solo despues de la verificacion. Hasta ese punto, borrar `FTD` revierte
la operacion. Despues, `source_to_canonical.csv`, los bundles y el primer commit
del repositorio permiten reconstruir procedencia y contenido.

## Claims Permitidos

- FTD queda reorganizado y trazable si pasan los gates documentados.
- La reorganizacion no mejora empiricamente el modelo.
- No se ejecuta el benchmark comun ni se modifica una configuracion cientifica.

