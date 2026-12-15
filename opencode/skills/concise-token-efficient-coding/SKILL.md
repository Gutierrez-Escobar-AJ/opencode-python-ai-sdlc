---
name: concise-token-efficient-coding
description: Diseña, implementa y refactoriza código conciso, legible y eficiente en tokens eliminando duplicación estructural mediante helpers genéricos y configuración declarativa, sin perder claridad ni alterar contratos observables.
---

# Concise & Token-Efficient Coding

Aplica estas restricciones al generar código nuevo, refactorizar módulos extensos o auditar duplicación estructural.

## 1. Principios de Diseño

1. **Planifica antes de codificar (máx. 5–8 viñetas):** Identifica patrones que se repitan 3 o más veces (mapeo de datos, iteración, manejo de errores, formateo de salidas) y define los *helpers* genéricos antes de escribir código.
2. **Regla de Tres (DRY estructural):** Si una estructura lógica aparece en 3 o más lugares con variaciones menores, extráela de inmediato a una función auxiliar parametrizada. No dejes duplicación para una "limpieza posterior".
3. **Separa configuración de ejecución:** Expresa tareas homogéneas (pipelines, extractores, validaciones, esquemas de columnas, secciones) como listas o diccionarios declarativos recorridos por un motor genérico, evitando bloques `if/elif` o `try/except` repetidos.
4. **Fronteras claras por responsabilidad:** Mantén funciones pequeñas y secciones bien delimitadas por dominio. Ahorrar líneas **no** significa crear funciones monolíticas ni mezclar extracción, transformación y presentación.
5. **Claridad sobre ingenio sintáctico:** Reduce líneas eliminando *boilerplate* y redundancia, nunca mediante *oneliners* opacos o comprensiones anidadas difíciles de depurar.
6. **Contrato observable intacto:** Ninguna simplificación puede alterar esquemas de salida, nombres de campos, tipos de datos, orden esperado ni manejo de casos borde.

## 2. Disciplina de Eficiencia y Ahorro de Tokens

* **Lectura quirúrgica:** Inspecciona primero estructura, firmas o rangos específicos de líneas. Lee archivos completos únicamente cuando sea estrictamente necesario.
* **Reutiliza antes de crear:** Revisa si ya existe un *helper* o utilidad equivalente en el proyecto antes de escribir uno nuevo.
* **Edición focalizada:** Modifica solo las funciones o bloques afectados; evita reescribir archivos completos si basta un cambio localizado.
* **Verificación acotada:** Tras editar, relee únicamente el tramo modificado y ejecuta pruebas puntuales sin lecturas redundantes.
* **Comunicación directa y sin relleno:** Omite introducciones largas, justificaciones extensas o resúmenes redundantes. Entrega los cambios y limita las explicaciones a lo accionable.

## 3. Estándares de Legibilidad

* **Docstrings obligatorios y breves:** Todo módulo, clase y función debe incluir un *docstring* de 1–2 líneas que explique su propósito y contrato.
* **Aire visual:** Conserva líneas en blanco entre bloques lógicos y secciones.
* **Límite de complejidad en *helpers*:** Si un *helper* requiere más de 4–5 parámetros o múltiples banderas booleanas para cambiar de comportamiento, divídelo en funciones explícitas.
* **Validación en fronteras:** Centraliza chequeos de nulidad, tipos o decodificación dentro de *helpers* compartidos.

## 4. Checklist de Entrega

1. **Mapa mínimo:** Lista secciones, *helpers* genéricos y estructuras declarativas en pocas viñetas antes de implementar.
2. **Auditoría de duplicación:** Verifica que no queden 3 o más bloques estructuralmente idénticos sin unificar.
3. **Paridad y alcance:** Confirma que el comportamiento esperado se mantiene intacto y que solo se leyeron o editaron los bloques necesarios.