# Revision ciega provisional de FTD-Core

Fecha: 2026-07-22  
Estado: evidencia exploratoria; no sustituye doble codificacion humana independiente.

## Congelamiento

La planilla ciega fue leida y codificada antes de abrir la clave privada. La codificacion fue realizada por GPT como sustituto provisional del revisor solicitado por el usuario. No se modificaron configuracion ni asignaciones despues de revelar los estratos.

| Artefacto | SHA-256 |
|---|---|
| `outputs/human_review_blind.csv` | `3eae0f8180d081b5a9be7ece59f322a0bea7296e16201bc0562ba0d7e0db61b9` |
| `outputs/provisional_ai_pair_review.csv` | `615f56798c8367703ca1daf57e63a9a172cecc8a7261aef1c4e9e899ed6cda4b` |
| `outputs/private/human_review_answer_key.csv` | `8c6dce40a129446ff775cbbd7a7e8877b2a2e4579e86c9d824491921122c3713` |

## Rubrica aplicada

`yes` exige continuidad del mismo proceso trazable. Compartir territorio, industria o topico no basta. `no` indica episodios, proyectos, empresas o actuaciones institucionales distintas. `ambiguous` se reserva para evidencia textual insuficiente.

## Resultados

| Estrato oculto | Yes | No | Ambiguous | Lectura |
|---|---:|---:|---:|---|
| Interno, misma trayectoria | 19 | 1 | 0 | Precision provisional de enlaces internos: 95% |
| Frontera, trayectorias distintas | 6 | 13 | 1 | Separacion correcta aparente: 65%; existe fragmentacion |
| Abstencion | 15 | 4 | 1 | La abstencion parece demasiado conservadora |

Estos porcentajes no son estimaciones poblacionales: son una auditoria dirigida de 20 pares por estrato. Los pares tampoco son un gold independiente porque el mismo agente que desarrollo el prototipo actuo como revisor provisional.

## Errores dominantes

1. Sobreabstencion de duplicados o continuidades claras.
2. Fragmentacion de etapas de un mismo programa o conflicto.
3. Riesgo de mezcla por etiquetas amplias como Quintero, Ventanas o litio.
4. Residuo editorial fuera de dominio, incluido un caso espanol sobre Llanos de La Higuera.

## Consecuencia metodologica

No se recalibra el modelo con esta muestra. El siguiente paso valido es repetir el paquete congelado con dos revisores humanos ciegos y adjudicar desacuerdos. Solo despues se puede decidir si reducir abstencion sin degradar la precision interna.
