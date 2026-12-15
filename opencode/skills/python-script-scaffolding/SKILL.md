---
name: "python-script-scaffolding"
description: "Estructura base modular de scripts CLI en Python 3.9+ con argparse y main()."
---
## name: python-production-script-scaffold
description: Estructura scripts autónomos en Python 3.9+ listos para producción siguiendo PEP 8, CLI con argparse, logging dual a consola y archivo rotativo app.log, type hints, docstrings estilo Google y pruebas compatibles con pytest.

# Python Production Script Scaffold

Usa esta skill como plantilla estándar de arquitectura y calidad al crear scripts autónomos en Python 3.9+, respetando siempre las anulaciones explícitas del contrato del usuario.

## 1. Precedencia de Reglas

1. **Contrato del usuario** (`TASK`, `INPUTS`, `OUTPUTS`, `FAILURE CONDITIONS`).
2. **Invariantes de seguridad**.
3. **Reglas de ingeniería** (arquitectura simple, claridad primero, sin sobreingeniería).
4. **Defaults de esta skill**.

* Si el contrato exige omitir alguno de estos elementos (por ejemplo, sin archivo de log, sin pruebas o con otra librería CLI), obedece al contrato sin imprimir notas explicativas.
* Si faltan `TASK`, `INPUTS` o `OUTPUTS` o son demasiado ambiguos, responde exactamente: `Unable to determine from provided information.`

## 2. Estructura Estándar del Script

Organiza el script en un único archivo ejecutable siguiendo este orden:

1. **Docstring superior:** Descripción del módulo y ejemplo concreto de ejecución por CLI.
2. **Imports:** Todos los `import` agrupados al inicio (librería estándar primero; paquetes externos solo si `DEPENDENCIES` los autoriza).
3. **Configuración de logging:** Salida simultánea a consola y archivo rotativo (`RotatingFileHandler` hacia `app.log`) con timestamp y nivel (`DEBUG`, `INFO`, `WARNING`, `ERROR`).
4. **Parseo CLI (`argparse`):** Argumentos claros con `--help`, valores por defecto sensatos y validación posterior al parseo.
5. **Funciones modulares:** Funciones de responsabilidad única (preferidas sobre clases salvo que estas aporten claridad real), con `type hints` completos y `docstrings` estilo Google (`Purpose`, `Args`, `Returns`, `Raises`).
6. **Punto de entrada:** Función `main()` con manejo de excepciones y códigos de salida claros bajo `if __name__ == "__main__":`.
7. **Pruebas (`pytest`):** Sección claramente separada al final del script con pruebas unitarias y de casos borde compatibles con `pytest`.

## 3. Estándares de Implementación

* **Cumplimiento estricto de PEP 8** y código válido para Python 3.9+.
* **Sin código incompleto:** Prohibido dejar `TODO`, `pass` vacíos, placeholders o implementaciones ficticias.
* **Estructuras de datos adecuadas:** Elige tipos eficientes en memoria y tiempo (conjuntos, diccionarios, generadores/streaming para archivos grandes) y comenta decisiones no obvias.