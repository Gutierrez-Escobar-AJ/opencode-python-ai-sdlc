---
name: "python-audit-fix-triage"
description: "Valida precondiciones de refactorizacion y filtra hallazgos Critical/High aplicables."
---
## name: python-audit-fix-triage
description: Valida precondiciones de parada, filtra exclusivamente hallazgos Critical y High aplicables en reportes JSON de auditoría y mapea cada defecto a su ubicación exacta y superficie de riesgo antes de parchear código Python 3.9+.

# Python Audit Fix Triage

Usa esta skill como primer paso antes de modificar código Python a partir de un informe de auditoría.

## 1. Puertas de Precondición (Fallo Rápido)

Verifica en orden antes de iniciar cualquier remediación:
1. **Validez sintáctica:** Comprueba que el script original sea Python 3.9+ válido; si falla, detente y responde exactamente: `Unable to refactor: original code does not parse.`
2. **Esquema de auditoría:** Comprueba que exista un bloque ```json válido con `findings`; si falta o está corrupto, responde exactamente: `Unable to refactor: audit report missing machine-readable findings.`
3. **Filtro de severidad aplicable:** Filtra únicamente ítems donde `severity` sea `"Critical"` o `"High"` **y** `applicable` sea `true`. Si el resultado está vacío, responde exactamente: `No Critical/High findings to fix; no refactor performed.`

## 2. Mapeo Quirúrgico de Hallazgos

Para cada hallazgo `Critical` o `High` filtrado:
* **Localización exacta:** Ubica el símbolo y rango de líneas (`line_start`–`line_end`) en el código original sin leer ni alterar bloques no relacionados. Si `line_start` es `null`, localiza el símbolo exacto por nombre o patrón estructural.
* **Clasificación de riesgo:** Identifica si el defecto afecta entradas no confiables, operaciones de archivo, serialización/exportación, ejecución dinámica/subprocesos, consumo de recursos o exposición en logs.
* **Frontera de intervención:** Delimita estrictamente las líneas afectadas. Descarta hallazgos `Medium` y `Low` salvo que compartan exactamente la misma validación o línea crítica necesaria para cerrar el defecto `Critical`/`High`.