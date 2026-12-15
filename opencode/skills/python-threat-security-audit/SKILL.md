---
name: "python-threat-security-audit"
description: "Analiza superficie de ataque, deserializacion, rutas, ejecucion y secretos."
---
## name: python-security-threat-audit
description: Realiza auditorías estáticas de seguridad en código Python 3.9+ bajo modelado adversario, identificando fronteras de confianza, superficies de ataque, vulnerabilidades de código/dependencias/datos y generando hallazgos estructurados con escenarios de explotación y remediaciones concretas.

# Python Security Threat Audit

Usa esta skill al auditar código Python 3.9+ en busca de vulnerabilidades, supuestos implícitos de confianza o riesgos de explotación en entornos hostiles o de producción.

## 1. Razonamiento Interno Obligatorio (No Imprimir)

Antes de emitir hallazgos, evalúa internamente y **no imprimas este razonamiento**:

1. **Fronteras de confianza:** Mapea toda entrada externa (CLI args, archivos, variables de entorno, configuración, APIs, bases de datos, colas) y trátala como maliciosa.
2. **Superficies de ataque:** Revisa entradas, salidas (archivos, logs, formatos serializados), operaciones de filesystem, deserialización, ejecución (`eval`, `exec`, `subprocess`, carga dinámica), dependencias y amplificación de recursos.
3. **Invariantes de seguridad:** Comprueba si el código falla cerrado (*fail-closed*), valida antes de usar, protege salidas contra inyección/corrupción y acota crecimiento de recursos.

## 2. Vectores de Evaluación

* **Seguridad a nivel de código:** Validación y saneamiento de entradas, inyección de comandos (`subprocess`), *path traversal*, deserialización insegura (`pickle`, `yaml.load` sin `SafeLoader`, JSON sin esquema) y expresiones regulares vulnerables a ReDoS.
* **Seguridad de dependencias:** Librerías desactualizadas con vulnerabilidades conocidas, riesgos transitivos, ataques de cadena de suministro y licencias.
* **Protección de datos:** Exposición de secretos o PII en logs y mensajes de error, cifrado en tránsito/reposo y manejo seguro de archivos temporales (permisos, ubicación, limpieza).
* **Autenticación y autorización (si aplica):** Fortaleza de mecanismos, control de límites de acceso, gestión de sesiones y rotación de credenciales.

## 3. Formato Obligatorio de Hallazgos de Seguridad

Todo hallazgo de seguridad debe documentarse exactamente con esta estructura, sin descripciones vagas:

* **Issue:** Descripción precisa de la vulnerabilidad.
* **Location:** Archivo y líneas exactas (`line_start`–`line_end`) o símbolo si las líneas no son determinables (nunca adivinar).
* **Attack Scenario:** Cómo un atacante puede explotar la falla paso a paso.
* **Impact:** Consecuencia técnica y de negocio.
* **Severity:** `Critical` | `High` | `Medium` | `Low`.
* **Recommended Fix:** Cambio concreto y accionable en código o configuración.