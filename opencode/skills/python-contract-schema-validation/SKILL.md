---
name: "python-contract-schema-validation"
description: "Valida contratos de entrada/salida y esquemas de datos fail-closed."
---
## name: python-contract-schema-validation
description: Implementa validación estricta de contratos, tipos, rangos y esquemas de entrada y salida en Python 3.9+ con comportamiento fail-closed, evitando suposiciones implícitas o mutaciones silenciosas de datos.

# Python Contract & Schema Validation

Usa esta skill al procesar archivos estructurados (CSV, JSON, YAML, texto delimitado), argumentos complejos o contratos estrictos de entrada y salida en Python 3.9+.

## 1. Principios de Validación

* **Fail-closed por defecto:** Si un dato requerido falta, tiene un tipo incompatible, está vacío o viola una regla del contrato, detén el procesamiento con un error descriptivo en lugar de intentar "repararlo" silenciosamente.
* **No inventar contratos:** Si el contrato del usuario no especifica cómo manejar datos ambiguos o incompletos, recházalos explícitamente o responde `Unable to determine from provided information.` si la especificación es insuficiente.
* **Separar validación de transformación:** Valida la estructura y los tipos en la frontera de entrada antes de ejecutar la lógica de negocio, y valida el esquema final antes de escribir la salida.

## 2. Reglas de Implementación

* **Validación estructural previa:** Comprueba existencia de claves obligatorias, columnas requeridas, codificación válida (UTF-8 / BOM) y que el archivo no esté vacío ni truncado antes de iterar registros.
* **Validación de dominios y rangos:** Verifica valores permitidos (enums/conjuntos), rangos numéricos, formatos de fecha y longitudes máximas antes de operar con ellos.
* **Preservación de tipos y precisión:** No conviertas tipos implícitamente si puede perderse precisión (por ejemplo, identificadores con ceros a la izquierda, decimales monetarios o marcas de tiempo).
* **Errores accionables:** Incluye en el mensaje de excepción el campo, fila, columna o parámetro exacto que falló y el motivo de la invalidez.