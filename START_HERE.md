# FTD - Start Here

Entrada oficial al proyecto **FTD-Core**. El chat no es memoria canonica.

## Apertura Austera

1. Leer `AGENTS.md` y `FARO.md`.
2. Leer `_FARO/memory-bank/current-handoff.md`.
3. Consultar `_FARO/repo_index/status_matrix.json` y
   `_FARO/repo_index/artifact_catalog.csv` antes de abrir outputs grandes.
4. Leer la skill local correspondiente en `_FARO/skills/`.
5. Ejecutar:

```powershell
python _FARO/tools/audit_ftd.py --root . `
  --transformations Auditoria/migracion/PATH_COMPATIBILITY_TRANSFORMATIONS.json
python -m pytest _FARO/tools/tests -q
```

## Estado Vigente

- FTD-Core v1: congelado; no modificar parametros ni outputs.
- M1: correccion formal experimental, no configuracion productiva.
- Recall de candidatos: cerrado; K48 permanece recomendado.
- Benchmark comun FTD-HEBRA: codigo listo y bloqueado; no existe gold final
  consensuado de 52 pares y `benchmark_executed=false`.
- No existe ganador empirico FTD-HEBRA.

## Proximo Paso

Esperar el gold final consensuado de 52 pares. Antes de activarlo, registrar su
SHA-256 en un lock nuevo. No derivar clases mediante cierre transitivo.

