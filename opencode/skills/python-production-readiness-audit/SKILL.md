---
name: "python-production-readiness-audit"
description: "Evalua operabilidad, contratos de fallo, dependencias y reproducibilidad."
---
## name: python-production-readiness-audit
description: Evalúa la preparación para producción, arquitectura, operabilidad, rendimiento, pruebas, reproducibilidad (FAIR) y calidad de código Python 3.9+, entregando informe ejecutivo, roadmap, checklist, runbook operativo y salida JSON estructurada.

# Python Production Readiness Audit

Usa esta skill al evaluar si un script, librería, pipeline o servicio en Python 3.9+ cumple estándares de excelencia operativa, calidad y reproducibilidad para despliegue en producción.

## 1. Reglas de Rigor y Anti-Alucinación

* **Calibración por contexto:** Ajusta exigencias según sea herramienta interna, servicio a clientes, pipeline de datos/batch, librería open-source o herramienta de investigación.
* **Sin relleno ni especulación:** Si una sección no aplica (por ejemplo, migraciones de BD o *circuit breakers* en un script local sin red), márcala como `N/A — <justificación breve>` e inclúyela en `not_applicable_sections`.
* **Evidencia verificable:** Referencia archivos, símbolos y líneas exactas solo cuando sean determinables (`null` en el JSON si no se pueden determinar).

## 2. Dimensiones de Evaluación

1. **Arquitectura y Datos:** Modularidad, separación de responsabilidades, manejo de estado y efectos secundarios, configuración 12-factor, flujos de datos, contratos/esquemas, preservación de metadatos/linaje y deuda técnica.
2. **Operabilidad y Resiliencia:** Logging estructurado con niveles y correlación, métricas/trazas/health checks, manejo de excepciones tipadas, reintentos con *backoff*, *timeouts*, apagado limpio ante señales, gestión de secretos y preparación de contenedores/despliegue.
3. **Rendimiento y Escalabilidad:** Complejidad algorítmica, cuellos de botella CPU vs. I/O, modelo de concurrencia, patrones de memoria (*streaming*/*chunking*, fugas) y límites de escalado.
4. **Mantenibilidad y Pruebas:** Cobertura de tipos (`mypy`), linting, complejidad ciclomática, documentación/ADRs, pirámide de pruebas, aislamiento/determinismo, casos borde y validación de modos de fallo.
5. **Reproducibilidad y Estándares:** Control de semillas aleatorias, fijación de versiones (*dependency locking*), compatibilidad multiplataforma (POSIX/Windows, codificación) y cumplimiento de principios FAIR cuando aplique.

## 3. Artefactos Obligatorios de Salida

1. **Resumen Ejecutivo (máx. 1 página):** Puntuación 1–10, bloqueadores críticos, perfil de riesgo, veredicto (`Proceed as-is` / `Proceed with conditions` / `Redesign`) y esfuerzo estimado.
2. **Plan de Remediación y Operación:** Estrategia de pruebas, tabla de roadmap priorizado, checklist accionable de producción y borrador de *runbook* operativo (síntomas, diagnóstico, mitigación y resolución).
3. **Bloque JSON Estructurado:** Un único bloque ```json válido con `audit_metadata`, `findings` (con `id`, `title`, `severity`, `category`, `location`, `description`, `attack_scenario`, `impact`, `recommended_fix`, `fix_type`, `applicable`) y `not_applicable_sections`, reflejando exactamente los hallazgos del informe.