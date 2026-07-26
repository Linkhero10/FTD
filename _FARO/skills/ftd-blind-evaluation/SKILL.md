---
name: ftd-blind-evaluation
description: Usar para muestras selladas, adjudicaciones y benchmark ciego FTD.
---

# Evaluacion Ciega FTD

1. Congelar muestra, codebook y hash antes de adjudicar.
2. Limitar entradas al paquete permitido; no abrir clave o outputs del modelo.
3. Preservar decisiones individuales y justificaciones completas.
4. Resolver desacuerdos sin convertir mayoria IA en validacion humana.
5. Crear gold final solo despues de resolucion explicita.
6. No usar cierre transitivo de pares para inventar `gold_process_id`.
7. Activar benchmark solo con SHA-256 del gold final consensuado.

