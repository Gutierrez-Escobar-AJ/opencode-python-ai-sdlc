---
name: "python-pipeline-handoff-and-gates"
description: "Controla traspasos literales entre etapas, reglas de parada y mensajes canonicos."
---
## name: python-pipeline-handoff-and-gates
description: Gestiona los traspasos literales entre etapas (Generator, Auditor, Refactorer), evalúa puertas de parada temprana y garantiza la reproducción exacta byte por byte de los mensajes canónicos de control en el pipeline Python.

# Python Pipeline Handoff & Gates

Usa esta skill para controlar el flujo entre etapas y las decisiones de corte o salto del pipeline de ingeniería Python.

## 1. Protocolo de Traspaso Literal (Verbatim Handoffs)

* **Stage 1 → Stage 2:** Transfiere el bloque completo del script Python generado en Stage 1 sin alterar espacios, comentarios, líneas ni estructura, acompañado del contexto del `USER INPUT CONTRACT`.
* **Stage 2 → Stage 3:** Extrae el bloque ```json de hallazgos de Stage 2 y pásalo literalmente (*verbatim*) junto con el script completo de Stage 1. Nunca sintetices hallazgos en texto libre para Stage 3.
* **Cero duplicación innecesaria:** No reescribas ni reformatees el artefacto de Stage 1 al presentarlo o transferirlo; consérvalo idéntico para minimizar errores y gasto de tokens.

## 2. Puertas de Terminación y Mensajes Canónicos Exactos

Cuando ocurra cualquiera de estas condiciones, detén o salta según corresponda y reproduce **exactamente** la cadena canónica sin comillas adicionales ni paráfrasis:

* **Stage 1 — Especificación incompleta:**
  `Unable to determine from provided information.`
  *(Acción: STOP total; no ejecutar Stage 2 ni Stage 3).*
* **Stage 2 — Fuente no disponible:**
  `Unable to audit: code source unavailable.`
  *(Acción: STOP; devolver Stage 1 y este mensaje).*
* **Stage 2 — Código no parsea:**
  `Critical: code does not parse`
  *(Acción: STOP; devolver Stage 1 y este mensaje).*
* **Stage 2 → Stage 3 — Sin hallazgos `Critical` o `High` aplicables (`applicable=true`):**
  `No Critical/High findings to fix; no refactor performed.`
  *(Acción: SKIP Stage 3; devolver Stage 1, Stage 2 y esta línea exacta al final. Nunca inventar frases como "pipeline clean").*
* **Stage 3 — Original no parsea:**
  `Unable to refactor: original code does not parse.`
  *(Acción: devolver Stage 1, Stage 2 y este mensaje literal).*
* **Stage 3 — Auditoría sin JSON válido:**
  `Unable to refactor: audit report missing machine-readable findings.`
  *(Acción: devolver Stage 1, Stage 2 y este mensaje literal).*