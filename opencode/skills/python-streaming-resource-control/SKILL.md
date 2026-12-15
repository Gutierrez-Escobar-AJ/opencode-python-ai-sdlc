---
name: "python-streaming-resource-control"
description: "Controla memoria y procesamiento en streaming/lotes bajo limites seguros."
---
## name: python-streaming-resource-bounds
description: Optimiza el uso de memoria, CPU e I/O en scripts Python 3.9+ mediante procesamiento en streaming, generadores, estructuras de datos eficientes y límites explícitos de recursos sin sobreingeniería.

# Python Streaming & Resource Bounds

Usa esta skill cuando un script pueda recibir archivos grandes, volúmenes altos de registros o parámetros que puedan provocar agotamiento de memoria, disco o tiempo de ejecución.

## 1. Control de Memoria y Streaming

* **Streaming por defecto en archivos grandes:** Prefiere iterar línea a línea, usar generadores (`yield`) o lectura por bloques (`chunks`) en lugar de cargar archivos completos en memoria (`read()`, `readlines()`, listas completas) cuando no se requiera acceso aleatorio global.
* **Estructuras de datos adecuadas:** Usa `set` o `dict` para búsquedas de pertenencia $O(1)$, `collections.Counter` o `defaultdict` para agregaciones, y evita copiar colecciones o DataFrames innecesariamente.
* **Escritura incremental:** Escribe resultados a disco de forma progresiva o mediante buffers controlados en lugar de acumular millones de filas en memoria antes de volcar.

## 2. Límites Explícitos y Complejidad Acotada

* **Cotas de seguridad en parámetros:** Valida límites máximos razonables en tamaños de lote, profundidad de recursión, longitud de campos y número de archivos a procesar para evitar amplificación de recursos.
* **Evita complejidad cuadrática ($O(n^2)$):** Reemplaza búsquedas anidadas sobre listas por índices o mapas precalculados antes de iterar.
* **Simplicidad primero:** No introduzcas `multiprocessing`, hilos ni cachés complejos salvo que el contrato o el volumen de datos lo justifiquen mediblemente.