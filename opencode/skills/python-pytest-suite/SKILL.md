---
name: "python-pytest-suite"
description: "Genera pruebas unitarias y de borde con pytest sin alterar la interfaz CLI."
---
## name: python-pytest-edge-testing
description: Diseña suites de pruebas deterministas y aisladas con pytest para scripts Python 3.9+, cubriendo el flujo nominal, casos borde, entradas malformadas/adversarias y condiciones de fallo del contrato.

# Python Pytest Edge Testing

Usa esta skill al construir o auditar la sección de pruebas `pytest` de un script o módulo Python 3.9+.

## 1. Principios de Diseño de Pruebas

* **Determinismo y aislamiento total:** Las pruebas nunca deben depender de archivos reales del sistema, rutas absolutas, red ni reloj del sistema sin controlar. Usa siempre `tmp_path` y `monkeypatch`.
* **Cobertura guiada por el contrato:** Cada requisito de `OUTPUTS` y cada regla de `FAILURE CONDITIONS` debe tener al menos una prueba explícita que verifique su cumplimiento.
* **Pruebas pequeñas y legibles:** Nombra cada test siguiendo el patrón `test_<unidad>_<escenario>_<resultado_esperado>` y mantén cada prueba enfocada en una única aserción lógica.

## 2. Escenarios Obligatorios a Cubrir

1. **Camino nominal (Happy Path):** Verifica que una entrada válida produce exactamente el formato, esquema, tipos y contenido esperados en la salida.
2. **Casos borde y límites:** Entradas vacías, registros únicos, valores límite (0, negativos, máximos permitidos), caracteres especiales/Unicode y nombres de rutas con espacios.
3. **Entradas malformadas y adversarias:** Archivos inexistentes, formatos corruptos, columnas/claves faltantes, tipos inválidos e intentos de inyección en campos de texto o CSV.
4. **CLI y códigos de salida:** Prueba el parseo de argumentos y `main()` verificando códigos de retorno (`0` en éxito, distinto de `0` ante fallo controlado) y mensajes de error claros.