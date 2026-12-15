---
name: "python-contract-compiler-and-handoff"
description: "Ensambla y valida el CONTRATO DE ENTRADA DEL USUARIO listo para el orquestador."
---
## name: python-contract-compiler-and-handoff
description: Ensambla y valida internamente el CONTRATO DE ENTRADA DEL USUARIO completo en el formato exacto requerido por el orquestador del pipeline Python 3.9+, asegurando cero placeholders sin resolver, coherencia cruzada entre las 7 secciones y compatibilidad con las 5 Reglas de Interpretación Mandatorias.

# Python Contract Compiler & Handoff

Usa esta skill una vez que los datos obligatorios estén claros para generar el contrato definitivo en estado `CONTRATO LISTO PARA ORCHESTRATOR`.

## 1. Plantilla Exacta de Compilación

Emite el contrato dentro de un bloque claro y limpio siguiendo estrictamente esta estructura:

1. `CONTRATO DE ENTRADA DEL USUARIO`
2. `TAREA` (descripción breve, objetivo principal, tipo de resultado y audiencia/caso de uso).
3. `ENTRADAS` (tabla con `Parámetro` y `Descripción`, especificando tipos, rangos/valores permitidos y marcando explícitamente cuáles son `(opcional)` o `(bandera, opcional)`).
4. `SALIDAS` (formato, ubicación, propiedades requeridas en lista y comportamiento cuantitativo por defecto cuando falte una entrada opcional principal).
5. `RESTRICCIONES` (tabla con `Rendimiento`, `Procesamiento`, `Reproducibilidad`, `Aislamiento` y `Dependencias`).
6. `CONDICIONES DE FALLO` (tabla con `Situación` y `Comportamiento`, asegurando *fail-closed* con código de salida distinto de 0 en errores críticos).
7. `DEPENDENCIAS` (lista explícita de bibliotecas permitidas o declaración explícita de uso exclusivo de la biblioteca estándar de Python 3.9+).
8. `EJEMPLO` (comando `python <nombre_script>.py ...` real y salida esperada concreta).
9. `REGLAS DE INTERPRETACIÓN (MANDATORIAS)` con sus 5 bloques:
   * `1. JERARQUÍA DE REGLAS`
   * `2. ALCANCE DE LOS DEFAULTS`
   * `3. INTEROPERABILIDAD CON EL PIPELINE v2`
   * `4. PRECONDICIONES DEL CONTRATO`
   * `5. ALCANCE EXPLÍCITO FUERA DE CONTRATO`

## 2. Gate de Validación Cruzada Pre-Handoff (Interno — Obligatorio)

Antes de emitir `ESTADO: CONTRATO LISTO PARA ORCHESTRATOR`, comprueba internamente:

1. **Cero placeholders residuales:** No queda ninguna llave `{...}` ni texto genérico de plantilla sin rellenar en ninguna sección.
2. **Completitud real de las 7 secciones:** Ninguna sección está vacía ni ambigua (garantizando que Stage 1 nunca se detenga con `"Unable to determine from provided information."`).
3. **Coherencia cruzada `ENTRADAS` ↔ `EJEMPLO` ↔ `SALIDAS`:**
   * Todos los flags y argumentos usados en `EJEMPLO` existen con el mismo nombre, tipo y rango en la tabla `ENTRADAS`.
   * Todos los parámetros marcados como requeridos en `ENTRADAS` aparecen en el comando de `EJEMPLO`.
   * El artefacto generado en `EJEMPLO` coincide en formato y ubicación con `SALIDAS` y `TAREA`.
4. **Coherencia `DEPENDENCIAS` ↔ `RESTRICCIONES` ↔ `Regla 5`:** Si el usuario aprobó excepciones (por ejemplo, uso de red o `subprocess`), tanto `RESTRICCIONES` como la `Regla 5` reflejan esa autorización explícita en lugar de contradecir las secciones superiores.
5. **Cierre limpio para el Orquestador:** Tras presentar el contrato compilado, pregunta en una única línea si desea pasarlo ahora mismo a `python-pipeline-orchestrator` para ejecutar las 3 etapas.