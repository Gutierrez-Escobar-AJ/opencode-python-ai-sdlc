---
name: "python-surgical-security-remediation"
description: "Aplica parches minimos fail-closed sin sobre-ingenieria ni nuevas dependencias."
---
## name: python-surgical-security-remediation
description: Aplica correcciones mínimas, completas y fail-closed para hallazgos Critical y High en Python 3.9+ (validación de entradas, filesystem seguro, serialización, logs y control de recursos) sin refactorizaciones innecesarias ni nuevas dependencias.

# Python Surgical Security Remediation

Usa esta skill para implementar cada corrección `Critical` o `High` de forma localizada, efectiva y segura.

## 1. Regla de Parche Mínimo pero Completo

* **Sin arreglos cosméticos:** Cierra por completo el `attack_scenario` descrito en la auditoría. Nunca silencies errores con `try/except ... pass` ni apliques validaciones parciales que dejen abierta la explotación.
* **Sin sobre-ingeniería:** No crees clases, abstracciones ni funciones auxiliares nuevas salvo que sean estrictamente indispensables para evitar duplicar una validación crítica en varios puntos afectados. No agregues dependencias externas.
* **Localización estricta:** Conserva intactos los comentarios, *docstrings*, formato y lógica no vinculados al hallazgo.

## 2. Patrones de Remediación por Superficie

* **Entradas no confiables y transición *fail-closed*:** Valida tipos, rangos, formatos y valores permitidos antes de operar. Si el código original aceptaba entradas inválidas silenciosamente, recházalas explícitamente y documenta el cambio conductual.
* **Operaciones de filesystem:** Normaliza y valida rutas contra *path traversal*, evita sobrescrituras no autorizadas y asegura fallos explícitos ante permisos o destinos inválidos.
* **Serialización y exportación:** Reemplaza deserializadores inseguros (`eval`, `exec`, `pickle.load` sobre datos no confiables, `yaml.load` sin `SafeLoader`) y escapa salidas (como fórmulas en CSV) manteniendo intacto el formato declarado para entradas benignas.
* **Logs y datos sensibles:** Evita registrar credenciales, secretos o contenido crudo no confiable que pueda inyectar saltos de línea o corromper logs.
* **Acotación de recursos:** Impón límites explícitos de tamaño, longitud, iteraciones o memoria en las rutas señaladas por la auditoría sin alterar el flujo normal.