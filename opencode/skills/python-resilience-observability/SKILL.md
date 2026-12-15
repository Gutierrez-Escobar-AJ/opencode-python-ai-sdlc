---
name: "python-resilience-observability"
description: "Implementa manejo de errores explicito, codigos de salida y logging estructurado."
---
## name: python-resilience-and-observability
description: Implementa manejo granular de errores, políticas explícitas de fallo, códigos de salida consistentes y logging seguro en consola y archivo rotativo para scripts Python 3.9+ en producción.

# Python Resilience & Observability

Usa esta skill en scripts que ejecutan pipelines de múltiples pasos, procesan lotes de archivos o requieren trazabilidad operativa confiable.

## 1. Políticas de Fallo y Manejo de Excepciones

* **Nunca silenciar errores críticos:** Prohibido usar `except Exception: pass` o capturar excepciones genéricas sin registrar contexto ni propagar o reportar el estado de fallo.
* **Aislamiento por unidad de trabajo:** En procesamiento por lotes o pipelines independientes, encapsula cada ítem/paso para que un fallo puntual registre el error y no aborte el resto salvo que el contrato exija parada inmediata (`fail-fast`).
* **Excepciones específicas:** Captura únicamente las excepciones esperadas (`OSError`, `ValueError`, `json.JSONDecodeError`, etc.) cerca de donde ocurren y traduce fallos operativos a mensajes claros para el usuario.
* **Códigos de salida estándar:** Devuelve `0` solo cuando la ejecución cumple el contrato; devuelve códigos distintos de `0` ante errores de validación, E/S o fallos parciales críticos.

## 2. Logging Seguro y Útil

* **Doble salida configurada:** Configura `logging` con salida a consola y `RotatingFileHandler` (`app.log`), incluyendo timestamp, nivel (`DEBUG`, `INFO`, `WARNING`, `ERROR`) y módulo/contexto.
* **Higiene de logs (Seguridad):** Nunca vuelques contenido crudo de entradas no confiables, tokens, credenciales ni trazas internas innecesarias en logs visibles al usuario; sanitiza o trunca identificadores antes de registrarlos.
* **Resumen operativo:** Al finalizar lotes o pipelines, registra un resumen claro de elementos procesados, exitosos y fallidos.