---
name: "python-pipeline-context-and-qa-gate"
description: "Sintetiza contexto operativo para auditoria y valida sintaxis/trazabilidad final."
---
## name: python-pipeline-context-and-qa-gate
description: Sintetiza contexto operativo desde el contrato inicial hacia el Auditor, ejecuta un gate de calidad post-remediación sobre sintaxis y trazabilidad de parches (# FIX: / # FIX-WARNING: / # FIX-DEFERRED:) y controla el presupuesto de tokens en el pipeline Python 3.9+.

# Python Pipeline Context & QA Gate

Usa esta skill en el orquestador para garantizar continuidad semántica entre etapas, verificación final del código remediado y eficiencia de tokens sin romper el contrato de salida.

## 1. Síntesis de Contexto para Stage 2 (Auditor)

* **Extracción desde `USER INPUT CONTRACT`:** Antes de invocar Stage 2, extrae los metadatos operativos explícitos (tipo de herramienta: CLI/batch/servicio/librería, volumen esperado, dependencias autorizadas y etapa del ciclo de vida) y pásalos junto al script literal de Stage 1.
* **Cero suposiciones ocultas:** Si el contrato original no especifica escala, entorno o etapa, transfiere únicamente los hechos declarados e instruye a Stage 2 a explicitar sus supuestos en lugar de asumir producción silenciosamente.
* **Contención de tokens en Stage 2:** Cuando Stage 1 sea un script local `<500` LOC sin red ni dependencias externas, indica explícitamente el alcance acotado para evitar informes con secciones innecesarias.

## 2. QA Gate Post-Remediación (Stage 3)

Antes de emitir el resultado final tras ejecutar Stage 3, verifica internamente:

1. **Validez sintáctica final:** Confirma que el script resultante de Stage 3 es Python 3.9+ sintácticamente válido y conservó intactas las firmas públicas y argumentos CLI originales.
2. **Trazabilidad completa de severidades `Critical`/`High`:** Comprueba que todo `id` con `severity` `Critical` o `High` y `applicable=true` del JSON de Stage 2 cuente con un marcador válido en Stage 3:
   * `# FIX: [<id>]` (corrección aplicada),
   * `# FIX-WARNING: [<id>]` (requiere cambio de CLI para revisión humana), o
   * `# FIX-DEFERRED: [<id>]` (requiere intervención humana externa).
3. **Verificación focalizada ante hallazgos `Critical`:** Si existían hallazgos `Critical`, realiza una comprobación estática rápida **únicamente** sobre las líneas modificadas (`# FIX:`) para asegurar que el vector de ataque quedó cerrado sin reauditar todo el script.
4. **Cero fuga de verificación en salida:** Este *gate* es estrictamente interno; nunca imprimas notas de QA fuera de los bloques definidos por el contrato de salida.