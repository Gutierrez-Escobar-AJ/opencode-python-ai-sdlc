---
name: "python-contract-elicitation-and-triage"
description: "Clasifica campos obligatorios vs opcionales y guia la entrevista de contrato."
---
## name: python-contract-elicitation-and-triage
description: Guía la captura estructurada de requisitos para herramientas CLI en Python 3.9+, separando campos obligatorios de opcionales, proponiendo defaults sensatos para ahorrar turnos y detectando conflictos con las reglas de aislamiento, seguridad y alcance del pipeline.

# Python Contract Elicitation & Triage

Usa esta skill para entrevistar al usuario sin fricciones y completar los insumos necesarios antes de compilar el `CONTRATO DE ENTRADA DEL USUARIO`.

## 1. Taxonomía de Campos: `[OBLIGATORIO]` vs. `[OPCIONAL]`

Clasifica cada elemento que pidas o valides con el usuario usando etiquetas explícitas:

* **Campos `[OBLIGATORIO]` (mantienen el artefacto en `BORRADOR` si faltan):**
  1. **Propósito y audiencia (`TAREA`):** Qué hace la herramienta CLI, qué objetivo principal resuelve, qué tipo de resultado produce y para qué caso de uso o audiencia.
  2. **Entradas principales (`ENTRADAS`):** Al menos un argumento CLI requerido o entrada principal con su tipo de dato, rango o valores permitidos.
  3. **Artefactos de salida (`SALIDAS`):** Qué archivo(s) o salida se genera en disco/consola, en qué formato y ubicación, y sus propiedades mínimas requeridas.
  4. **Ejemplo verificable (`EJEMPLO`):** Al menos un comando real de invocación (`python <script>.py ...`) y su salida esperada concreta.

* **Campos `[OPCIONAL]` (admiten *defaults* explícitos si el usuario no los define):**
  1. **Parámetros y banderas opcionales (`ENTRADAS`):** `--seed`, `--verbose`, `--format`, `--output`, etc., junto con el comportamiento cuantitativo por defecto cuando no se suministran.
  2. **Restricciones operativas (`RESTRICCIONES`):** Si el usuario no especifica escala, se propone un *default* explícito (ej. procesamiento local en memoria/lotes moderados, determinismo cuando se pasa `--seed`, sin acceso a red).
  3. **Condiciones de fallo (`CONDICIONES DE FALLO`):** Se proponen por defecto salidas *fail-closed* con código `!= 0` ante entradas inválidas, rutas no escribibles, parámetros fuera de rango o formatos no soportados, y advertencia no fatal ante restricciones suaves.
  4. **Dependencias (`DEPENDENCIAS`):** Por defecto solo biblioteca estándar de Python 3.9+; cualquier librería de terceros debe declararse explícitamente.

## 2. Reglas de Eficiencia y Detección de Conflictos

* **Una sola ronda de aclaración:** Nunca hagas preguntas sueltas en múltiples turnos. Agrupa en un único mensaje:
  - **Lo que ya tengo claro** (confirmación breve).
  - **Datos `[OBLIGATORIO]` que necesito** (máximo 3–5 puntos concretos).
  - **Valores `[OPCIONAL]` propuestos por defecto** (para que el usuario solo los modifique si desea algo distinto).
* **Alerta de choque de alcance (Regla 5 y Seguridad):** Si el usuario pide acceso a APIs/red, ejecución de subprocesos externos (`subprocess`), `eval`/`exec`, deserialización insegura, autenticación, contenerización o migraciones de BD, indícale explícitamente que eso choca con la cláusula estándar `ALCANCE EXPLÍCITO FUERA DE CONTRATO` y pregúntale si desea habilitarlo explícitamente en el contrato (documentando los controles de seguridad requeridos).