# Reestructuracion FARO De FTD - Plan De Implementacion

**Objetivo:** Migrar todos los arboles `gpt5.6*` a un proyecto FARO V4
autonomo, deduplicado, trazable y verificable.

**Arquitectura:** La migracion usa un manifiesto SHA-256 previo, una tabla de
clasificacion determinista y una copia por fases. Las unidades ejecutables se
preservan; las copias de publicacion se convierten en aliases auditables.

**Tecnologias:** PowerShell, Python estandar, Git, pytest y JSON/CSV/Markdown.

## Tarea 1: Congelar Origen

- [ ] Enumerar archivos de los cuatro origenes, excluyendo contenido interno de
  `.git` del inventario documental.
- [ ] Registrar rutas, tamanos, SHA-256, raiz de origen y condicion cache.
- [ ] Exportar cada repositorio Git anidado a un bundle `--all`.
- [ ] Registrar HEAD, ramas y remotos sin cambiar ni publicar nada.

## Tarea 2: Construir Estructura

- [ ] Crear las cinco zonas FARO y sus READMEs.
- [ ] Clasificar unidades de trabajo por fase metodologica.
- [ ] Copiar una sola instancia canonica por hash.
- [ ] Registrar aliases para cada copia omitida.

## Tarea 3: Gobierno Y Continuidad

- [ ] Crear `START_HERE.md`, `AGENTS.md`, `FARO.md` y mapa de carpetas.
- [ ] Crear `project.yaml`, registro de artefactos, DAG y estados.
- [ ] Crear logs de decisiones, trabajo, experimentos y riesgos.
- [ ] Crear skills locales de gobierno y evaluacion ciega de FTD.

## Tarea 4: Compatibilidad

- [ ] Identificar rutas operativas antiguas.
- [ ] Anadir resolucion de rutas o wrappers sin reescribir locks historicos.
- [ ] Documentar las rutas historicas que no deben interpretarse como actuales.

## Tarea 5: Verificacion

- [ ] Validar cobertura exacta del inventario y aliases.
- [ ] Verificar hashes canonicos y bundles Git.
- [ ] Ejecutar suites de v1, M0/M1, recall y benchmark comun.
- [ ] Confirmar que el benchmark comun sigue bloqueado y no ejecutado.
- [ ] Generar informe, manifest y lock final de migracion.

## Tarea 6: Corte

- [ ] Retirar los cuatro arboles originales solo despues de pasar los gates.
- [ ] Inicializar y comprobar el Git autonomo de FTD.
- [ ] Registrar FTD en FARO Global y enlazarlo desde Universidad.
- [ ] Ejecutar gates FARO y crear checkpoint final.

