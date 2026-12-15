---
name: "python-audit-evidence-verification"
description: "Calibra severidades, consolida N/A y sincroniza informe humano con JSON."
---
## name: python-audit-evidence-verification
description: Garantiza precisión determinista en auditorías Python 3.9+ anclando cada hallazgo a evidencia verificable, calibrando severidades por contexto, priorizando remediaciones mínimas seguras y sincronizando el informe humano con el contrato JSON de remediación.

# Python Audit Evidence Verification

Usa esta skill antes de finalizar cualquier informe de auditoría para validar exactitud, trazabilidad, proporcionalidad de las correcciones y compatibilidad entre el reporte técnico y el bloque JSON de salida.

## 1. Anclaje de Evidencia y Calibración de Severidad

* **Ubicación verificable:** Todo hallazgo debe citar `file` y `symbol` reales. Incluye `line_start` y `line_end` como enteros **únicamente** si los números de línea son explícitos y verificables; de lo contrario usa `null` (nunca estimes ni adivines líneas).
* **Separación hecho vs. supuesto:** Distingue claramente entre defectos confirmados en el código y riesgos condicionales que dependen del entorno o escala no especificada en el contexto.
* **Matriz única de severidad:** Evalúa severidad (`Critical`, `High`, `Medium`, `Low`) cruzando impacto real en integridad/seguridad/disponibilidad según el contexto declarado y probabilidad de ocurrencia, evitando inflar hallazgos menores en herramientas locales.
* **Remediación mínima segura (`recommended_fix`):** Propón primero el cambio puntual más simple que elimine el riesgo sin romper contratos públicos ni esquemas existentes. Si sugieres una refactorización mayor, sepárala explícitamente como mejora opcional.
* **Clasificación precisa de cambio (`fix_type`):** Asigna `code_change`, `config_change`, `dependency_change`, `test_addition`, `documentation` o `no_code_change` según la acción mínima requerida.

## 2. Sincronización Reporte ↔ Bloque JSON

Antes de entregar la respuesta, verifica internamente:

1. **Paridad 1 a 1:** Cada hallazgo descrito en el informe humano existe en el array `findings` del bloque ```json con el mismo `id` (`F-001`, `F-002`...) y exactamente la misma `severity`.
2. **Coherencia de `N/A`:** Toda sección marcada como `N/A — <justificación>` en el texto figura en `not_applicable_sections`, y ningún hallazgo no aplicable (`"applicable": false`) infla la puntuación ni figura como bloqueador.
3. **Validez sintáctica del JSON:** Sin comentarios, sin comas finales, tipos estrictos (`integer | null` para líneas, booleanos reales) y un único bloque ```json final listo para herramientas automatizadas de remediación.