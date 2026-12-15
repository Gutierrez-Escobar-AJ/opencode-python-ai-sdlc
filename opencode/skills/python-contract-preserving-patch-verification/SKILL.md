---
name: "python-contract-preserving-patch-verification"
description: "Verifica preservacion de CLI/salidas y marcadores # FIX: antes de emitir."
---
## name: python-contract-preserving-patch-verification
description: Verifica antes de entregar que un script Python 3.9+ remediado preserve CLI, firmas y salidas benignas, incluya trazabilidad explícita (# FIX:) para cada hallazgo Critical/High y emita únicamente código ejecutable sin prosa adicional.

# Python Contract-Preserving Patch Verification

Usa esta skill como control final antes de devolver el script Python 3.9+ corregido.

## 1. Estándar Obligatorio de Trazabilidad en Código

Toda modificación aplicada debe quedar documentada en línea junto al cambio:

* **Corrección estándar:** `# FIX: [<id>] <resumen breve del problema corregido>`
* **Cambio de comportamiento exigido por seguridad/contrato:** `# FIX: [<id>] behavior changed from <X> to <Y> (required by Critical/High)`
* **Conflicto insoluble con CLI:** Si corregir un hallazgo exige romper argumentos, tipos o semántica de CLI, aplica la mitigación segura más cercana posible y anota: `# FIX-WARNING: [<id>] fix requires CLI change; requires human review`
* **Hallazgo diferido:** Si un hallazgo no puede resolverse dentro de un único archivo sin dependencias nuevas, documéntalo con `# FIX-DEFERRED: [<id>] <razón> (requires human review)`.

## 2. Checklist de Verificación Pre-Entrega (Interno)

Antes de emitir la respuesta, comprueba internamente:

1. **Cobertura total:** Todos los hallazgos `Critical` y `High` (`applicable=true`) del JSON tienen su `# FIX:` real en el código (o `# FIX-WARNING:`/`# FIX-DEFERRED:` justificado).
2. **Contrato intacto:** Los argumentos CLI (`--help`, nombres, tipos, defaults), firmas públicas, formato de salida para entradas benignas, comentarios y *docstrings* originales siguen intactos.
3. **Cero deriva:** No se añadieron dependencias nuevas, archivos extra ni correcciones no solicitadas de severidad `Medium`/`Low`.
4. **Formato estricto de salida:** La respuesta contiene **exclusivamente** el bloque de código Python ejecutable completo, sin texto introductorio, explicaciones ni resúmenes fuera del script.