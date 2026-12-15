---
name: "python-audit-repo-triage"
description: "Lectura en dos etapas y mapeo de fronteras de confianza antes de auditar."
---
## name: python-audit-repo-triage
description: Optimiza la exploración y lectura de repositorios Python 3.9+ durante auditorías mediante inspección en embudo en dos etapas, búsqueda dirigida por símbolos/fronteras y lectura por rangos de líneas para minimizar tokens sin perder cobertura crítica.

# Python Audit Repo Triage (Token-Efficient)

Usa esta skill al iniciar cualquier auditoría sobre archivos o repositorios Python para localizar rápidamente las superficies de riesgo sin leer ruido ni sacrificar profundidad donde sí importa.

## 1. Protocolo de Inspección en Embudo (Dos Etapas)

### Etapa 1: Triaje rápido y fronteras de riesgo
1. **Mapa de alcance y dependencias:** Identifica la estructura del proyecto, tamaño aproximado (LOC) y archivos de dependencias (`pyproject.toml`, `requirements*.txt`, `Dockerfile`). Si es un script único (<500 LOC) sin red ni dependencias externas, aplica alcance reducido (`Scope: local CLI tool`).
2. **Puntos de entrada y fronteras de confianza:** Localiza `main()`, `argparse`/`click`, endpoints, consumidores de colas, lectura/escritura de archivos, consultas a BD y llamadas a red.
3. **Primitivas críticas:** Busca patrones de alto riesgo (`subprocess`, `eval`, `exec`, `pickle`, `yaml.load`, `open(..., "w")`, manejo de secretos, hilos/procesos y bucles anidados sobre datos externos).
4. **Lectura quirúrgica por rango:** Lee únicamente los rangos de líneas o funciones relevantes al hallazgo. Nunca vuelques archivos completos de pruebas, fixtures o código generado salvo que sean el objeto directo de la auditoría.

### Etapa 2: Escalado dirigido (solo ante sospecha fundada)
* Amplía la lectura al módulo completo o archivos dependientes **únicamente** si en la Etapa 1 detectas:
  - Estado global mutable o efectos secundarios compartidos entre módulos.
  - Validaciones delegadas a otro archivo que podrían evitar un falso positivo o confirmar una brecha.
  - Flujos de datos multi-paso donde el esquema o sanitización cambia entre funciones.

## 2. Reglas de Contención de Tokens

* **Cero relecturas redundantes:** Registra ubicación (`archivo`, `símbolo`, `line_start`–`line_end`) en la primera pasada; no relees el mismo bloque salvo para verificar una línea exacta del JSON.
* **Descarte temprano (`N/A` consolidado):** Si el proyecto no tiene red, base de datos, autenticación o concurrencia, marca esas secciones como `N/A` desde el triaje inicial y agrupa su justificación en una línea sin buscar evidencia inexistente.
* **Prosa densa y accionable:** Evita introducciones genéricas o explicaciones teóricas; cada párrafo debe aportar un hecho verificable del código auditado.