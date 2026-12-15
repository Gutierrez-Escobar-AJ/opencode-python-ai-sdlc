---
name: "python-cli-security-hardening"
description: "Endurece scripts CLI frente a entradas no confiables, rutas e inyeccion."
---
## name: python-cli-security-hardening
description: Aplica endurecimiento de seguridad para scripts y herramientas CLI en Python 3.9+ frente a entradas no confiables o adversarias, validando fronteras de confianza, rutas, formatos, límites de recursos y salidas serializadas con comportamiento fail-closed.

# Python CLI Security Hardening

Usa esta skill al diseñar, implementar o auditar scripts Python 3.9+ que procesan entradas externas o escriben en disco o formatos serializados.

## 1. Análisis Interno Obligatorio (No Imprimir)

Antes de generar o modificar código, evalúa internamente y **no incluyas este análisis en la respuesta**:

1. **Fronteras de confianza:** Identifica CLI args, archivos, variables de entorno, configuraciones o metadatos externos. Trata toda entrada externa como no confiable.
2. **Superficie de ataque y recursos:** Revisa entradas, salidas, operaciones de filesystem, serialización/CSV/JSON, logging, ejecución y riesgos de agotamiento (memoria, CPU, I/O).
3. **Modos de fallo:** Simula entradas malformadas o adversarias, rutas inesperadas, archivos corruptos, entradas muy grandes y valores límite.

## 2. Invariantes y Reglas de Seguridad

* **Fail-closed y validación estricta:** Valida todo input externo y post-parseo (rutas, rangos, formatos, valores permitidos) antes de usarlo. Rechaza explícitamente entradas malformadas, ambiguas o inválidas; nunca asumas que el formato es correcto.
* **Escritura segura en filesystem:** Trata las rutas de salida como relevantes para seguridad. Valida destinos, evita sobrescrituras silenciosas salvo que el contrato lo exija y falla de forma segura y clara en destinos inválidos.
* **Salidas serializadas seguras:** Escapa o sanea campos en salidas CSV/TSV (previniendo inyección de fórmulas de hoja de cálculo) y evita artefactos malformados por caracteres especiales sin escapar.
* **Logs seguros:** No registres contenido crudo no confiable que pueda corromper logs, exponer datos sensibles o generar salidas inseguras.
* **Control de recursos:** Acota o valida parámetros de tamaño y crecimiento para prevenir agotamiento de memoria, CPU o I/O.
* **Sin ejecución insegura:** Prohibido usar `eval`, `exec`, `compile`, deserialización insegura, `subprocess` o invocación de shell salvo que el contrato del usuario lo requiera explícitamente.
* **Precedencia:** Las invariantes de seguridad prevalecen sobredefaults de estilo y solo ceden ante el contrato si este exige algo inseguro, caso en el cual debe fallarse con `Unable to determine from provided information.` explicando el conflicto.

## 3. Checklist de Validación Final (Interno)

Antes de entregar el código, verifica internamente que todas las superficies de entrada estén validadas, el filesystem y las salidas sean seguros, no haya ejecución dinámica no autorizada ni riesgos de recursos sin acotar, y que los fallos sean limpios y descriptivos.