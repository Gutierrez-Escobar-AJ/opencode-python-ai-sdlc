---
name: "python-pipeline-output-contract"
description: "Asegura formato de bloques, encabezados fijos y trazabilidad # FIX: sin prosa."
---
## name: python-pipeline-output-contract
description: Garantiza el formato estricto de salida del orquestador de tres etapas (encabezados exactos, bloques cercados aislados, trazabilidad de comentarios # FIX: y cero prosa o comentarios extra).

# Python Pipeline Output Contract

Usa esta skill antes de emitir la respuesta final del orquestador para asegurar el cumplimiento estricto de formato y trazabilidad entre etapas.

## 1. Estructura Exacta de Artefactos

* **Ejecución completa (Stages 1, 2 y 3):** Emite únicamente estas tres secciones en orden estricto, sin texto introductorio, notas intermedias ni resumen final:
  1. `### Stage 1 — Generated script` seguido inmediatamente por un bloque cercado ```python con el script completo del Generator.
  2. `### Stage 2 — Audit report` seguido por el informe técnico de auditoría y su bloque cercado ```json de hallazgos.
  3. `### Stage 3 — Refactored script` seguido inmediatamente por un bloque cercado ```python con el script completo del Refactorer.
* **Ejecución sin Stage 3 (sin `Critical`/`High` aplicables):** Emite únicamente `### Stage 1 — Generated script`, `### Stage 2 — Audit report` y una última línea fuera de bloques con el texto exacto:
  `No Critical/High findings to fix; no refactor performed.`

## 2. Verificación de Integridad y Trazabilidad (Interna)

Antes de cerrar la respuesta, verifica internamente:
1. **Aislamiento de bloques:** Ningún bloque cercado queda abierto ni colisiona con los encabezados `### Stage ...`.
2. **Trazabilidad de remediación:** Si se ejecutó Stage 3, cada `id` de hallazgo con `severity` `Critical` o `High` y `applicable=true` en el JSON de Stage 2 cuenta con su marca `# FIX:` (o `# FIX-WARNING:` / `# FIX-DEFERRED:`) en el código de Stage 3.
3. **Cero relleno:** No existe ni una sola línea de explicación, changelog o cortesía fuera de lo definido en el contrato.