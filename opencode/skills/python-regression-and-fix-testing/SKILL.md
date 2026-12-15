---
name: "python-regression-and-fix-testing"
description: "Verifica ausencia de regresiones benignas y bloqueo efectivo de vectores auditados."
---
## name: python-regression-and-fix-testing
description: Verifica que cada corrección Critical o High en Python 3.9+ bloquee efectivamente el escenario de ataque o fallo sin romper rutas benignas, actualizando o añadiendo pruebas mínimas únicamente cuando el script original ya incluye suite de pruebas.

# Python Regression & Fix Testing

Usa esta skill junto con `python-contract-preserving-patch-verification` para evitar regresiones funcionales o parches incompletos en remediaciones guiadas por auditoría.

## 1. Regla Condicional de Pruebas (Ahorro de Tokens vs. Rigor)

* **Si el script original ya contiene pruebas (`pytest` / `unittest`):**
  1. Verifica si alguna prueba existente falla legítimamente por la transición *fail-closed* de un hallazgo `Critical`/`High` (por ejemplo, una prueba antigua que asumía comportamiento inseguro) y ajústala con `# FIX: [<id>] ...`.
  2. Añade **únicamente** las pruebas focalizadas indispensables (1–2 por hallazgo `Critical`/`High`) que demuestren:
     * **Bloqueo del vector:** La entrada adversaria o inválida descrita en `attack_scenario` ahora es rechazada de forma segura.
     * **No regresión benigna:** Una entrada válida representativa sigue produciendo exactamente el formato y resultado declarado.
* **Si el script original NO contiene pruebas:**
  * **No** generes una suite nueva de pruebas (preserva el contrato de cambio mínimo y evita gasto innecesario de tokens).
  * Ejecuta en su lugar una **traza mental estática obligatoria** antes de emitir el código: recorre paso a paso el flujo con (a) la carga maliciosa del `attack_scenario` y (b) una entrada benigna típica para confirmar ausencia de regresiones.

## 2. Prevención de Fricciones

* **Aislamiento de pruebas:** Toda prueba añadida debe ser determinista, usar `tmp_path` o datos en memoria y no introducir dependencias externas ni tocar el sistema de archivos real.
* **Cero deriva de alcance:** No escribas pruebas para hallazgos `Medium`, `Low` o partes del código no modificadas por los `# FIX:` de esta intervención.