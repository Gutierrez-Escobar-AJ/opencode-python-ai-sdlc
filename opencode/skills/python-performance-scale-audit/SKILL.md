---
name: "python-performance-scale-audit"
description: "Detecta cuellos de botella de CPU, I/O y crecimiento no acotado de memoria."
---
## name: python-performance-scale-audit
description: Evalúa eficiencia algorítmica, patrones de memoria, cuellos de botella de I/O y límites de escalabilidad en código Python 3.9+, calibrando las recomendaciones al volumen real y contexto operativo sin caer en sobre-ingeniería.

# Python Performance & Scale Audit

Usa esta skill para auditar la Fase 4 (Rendimiento y Escalabilidad) de scripts, pipelines o servicios en Python 3.9+ bajo cargas reales o crecimiento de datos.

## 1. Puntos de Inspección Focalizada

1. **Complejidad algorítmica y CPU:** Detecta bucles anidados $O(n^2)$ sobre colecciones crecientes, búsquedas lineales repetidas en listas (reemplazables por `set`/`dict`), recompilación de expresiones regulares dentro de bucles y serialización/deserialización redundante.
2. **Gestión de memoria:** Identifica cargas completas en RAM (`read()`, `readlines()`, acumulación de millones de filas en listas o DataFrames) donde corresponde *streaming*/generadores (`yield`) o procesamiento por *chunks*, así como cachés sin límite (`lru_cache` sin `maxsize` o diccionarios globales crecientes).
3. **Eficiencia de I/O y red:** Revisa apertura/cierre repetitivo de archivos o conexiones dentro de bucles, ausencia de *timeouts* o *pooling* en llamadas HTTP/BD, patrones N+1 y escritura no bufferizada.
4. **Concurrencia y bloqueos:** Evalúa si el modelo elegido (`threading`, `asyncio`, `multiprocessing`) corresponde a la naturaleza de la tarea (I/O-bound vs. CPU-bound) y detecta estado compartido mutable sin sincronización o riesgo de interbloqueos.

## 2. Regla de Proporcionalidad (Anti-Sobreingeniería)

* **Calibra al volumen declarado:** No recomiendes arquitecturas distribuidas, *multiprocessing* ni cachés externos para herramientas CLI locales o lotes pequeños (<10,000 registros).
* **Prioriza ganancias estructurales simples:** Prioriza primero cambios de complejidad ($O(n^2) \to O(n)$), *streaming* básico y límites de tamaño antes que optimizaciones complejas de bajo nivel.