# Instrucciones Para Agentes

## Prioridad

1. Seguir `START_HERE.md`.
2. Recuperar continuidad desde `_FARO/memory-bank/`, no desde el chat.
3. Usar indices, manifests, locks y Markdown antes de CSV/JSON pesados.
4. Trabajar solo dentro de `FTD/` salvo que una dependencia externa declarada
   deba leerse en modo solo lectura.

## Fronteras Duras

- No abrir carpetas HEBRA/Fable salvo autorizacion explicita para comparacion.
- No ejecutar el benchmark comun sin gold final, hash de activacion y orden
  expreso del usuario.
- No modificar v1, M0/M1, recall K ni crosswalk como parte de mantenimiento.
- No promover M1 con `min_margin=.02`.
- No recalibrar margen, soporte, score o clustering simultaneamente.
- No llamar validacion humana a una adjudicacion IA.
- No sobrescribir evidencia; toda correccion crea version, manifest y lock.

## Cambios De Rutas

Los nueve cambios registrados en
`Auditoria/migracion/PATH_COMPATIBILITY_TRANSFORMATIONS.json` son adaptaciones
de rutas. No autorizan cambios cientificos. Los bytes previos estan en los
bundles Git y en el manifiesto de migracion.

## Cierre

Ejecutar pruebas afectadas, auditor SHA-256, actualizar logs FARO y crear un
lock cuando cambie el estado metodologico.

