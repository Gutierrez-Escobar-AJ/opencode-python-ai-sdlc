# CONTRATO DE ENTRADA DEL USUARIO

## TAREA

Build a standalone Python 3.9+ CLI tool named `secret_log_redactor.py`, using only the Python standard library. The tool reads a `.log` or `.jsonl` file line-by-line and writes a sanitized stream to a separate output file, redacting high-risk credentials and, when requested, email addresses. It is intended for operators and automated pipelines that sanitize logs before storage or sharing.

On successful completion it must exit 0 and print exactly one JSON summary line to stdout. On any validation or processing failure it must fail closed with exit code 1, write no partial output, and print no JSON summary.

## ENTRADAS

| Parámetro | Descripción |
|---|---|
| `--input PATH` (**required**) | Path to an existing, readable regular file with extension `.log` or `.jsonl` (case-insensitive). `.jsonl` enables JSON validation mode; `.log` disables JSON validation. The file is read as strict UTF-8. Missing `--input`, a nonexistent path, directory, unreadable path, non-regular file, or unsupported extension is a failure. |
| `--output PATH` (**required**) | Destination file path. It must not resolve to the same file as `--input`, including identical text, relative/canonical path equivalence, symlinks, or hardlinks. The parent directory must already exist and be writable. An existing output file different from the input may be overwritten atomically. |
| `--redact-emails` (**flag, optional**) | Boolean flag; default is `false`. When present, email addresses are redacted in addition to credentials. Takes no value. |
| `-h`, `--help`, unknown options | Not part of the contract. Only the three options above are recognized. Unknown options, including `-h`/`--help`, are rejected with exit code 1 so that exit 0 always means a successful processing run with a JSON summary. |

CLI parsing is deterministic and argument order independent. Both required options must be supplied on every successful run.

## SALIDAS

**1. Sanitized output file at `--output`**

- UTF-8 encoded, written to a temporary file in the output directory and published with an atomic replace only after the entire input is processed successfully.
- On failure, the temporary file is removed; if `--output` already existed and is not the input, it remains unchanged. No partial output is left behind.
- Input line count and line terminators are preserved: `\n`, `\r\n`, and a final line without a terminator are reproduced unchanged.
- Only matched sensitive spans are replaced; all other characters, whitespace, key names, separators, and formatting remain unchanged.
- Blank lines and whitespace-only lines are preserved unchanged and still count toward `lines_processed`.
- In `.jsonl` mode, every non-empty input line must parse with `json.loads` before redaction. Blank/whitespace-only lines are skipped for validation and preserved. Any valid JSON value is accepted. Redaction must preserve JSON syntax, so every redacted non-empty line remains valid JSON.
- In `.jsonl` mode, any non-empty line that fails `json.loads` causes exit 1 and no output publication. The error message reports the line number but never echoes line contents.
- In `.log` mode, lines are not parsed as JSON.
- If no sensitive spans match, the output is still a faithful copy of the input.
- An empty input produces an empty output file and a successful summary with zero counts.

**2. Redaction rules and forced order**

Patterns are applied in this exact order. Each replacement counts as one redaction. A span already replaced is not re-redacted by later patterns. Existing placeholder spans beginning with `[REDACTED:` are skipped; running the tool on already-redacted output produces identical content with zero redactions.

| Orden | Tipo | Reconocimiento | Reemplazo |
|---|---|---|---|
| 1 | HTTP Bearer token | Whole word `Bearer` (case-insensitive), one or more whitespace characters, then a non-empty token composed of ASCII letters, digits, `-`, `.`, `_`, `~`, `+`, `/`, optionally ending with `=` padding characters. Replace only the token, preserving `Bearer` casing and whitespace. | `[REDACTED:BEARER_TOKEN]` |
| 2 | OpenAI key | Token starting with `sk-`, followed by at least 8 characters from ASCII letters, digits, `_`, or `-`, not immediately adjacent to another character in that same set. | `[REDACTED:OPENAI_KEY]` |
| 3 | GitHub `ghp_` token | Token starting with `ghp_`, followed by at least 16 ASCII letters or digits, not adjacent to another letter, digit, or `_`. | `[REDACTED:GITHUB_TOKEN]` |
| 4 | AWS access key ID | Token starting with `AKIA`, followed by exactly 16 uppercase ASCII letters or digits, not adjacent to another ASCII letter or digit. | `[REDACTED:AWS_ACCESS_KEY]` |
| 5 | Generic password/secret/token assignment | A key name, bare or quoted with `"`/`'`, optionally whitespace, then `:` or `=`, optionally whitespace, then a non-empty single-quoted, double-quoted, or unquoted value. Key comparison is case-insensitive; `-` and `.` are normalized to `_`; a key matches when the normalized key equals or ends with `password`, `passwd`, `pwd`, `secret`, `secret_key`, `token`, `api_key`, or `apikey`. Replace only the value, preserving key, quotes, separators, and surrounding syntax. Quoted values retain their original quote character around the placeholder. Empty values and values already starting with `[REDACTED:` are skipped. For unquoted values, stop at whitespace, comma, semicolon, `}`, or `]`. | `[REDACTED:SECRET]` |
| 6 | Email address, only when `--redact-emails` is supplied | Pragmatic address pattern: one or more local-part characters from ASCII letters, digits, `.`, `_`, `%`, `+`, `-`; then `@`; then a domain containing at least one dot, valid labels, and a final alphabetic TLD of at least two characters. | `[REDACTED:EMAIL]` |

Without `--redact-emails`, email addresses remain unchanged unless they are already redacted as part of another rule.

**3. Stdout on success**

Exactly one newline-terminated, compact JSON object line, with keys in this order and no other stdout content:

```json
{"status":"ok","lines_processed":3,"redactions_applied":6,"output":"sample.redacted.log"}
```

- `status`: literal string `"ok"`.
- `lines_processed`: integer count of physical input lines read, including blank lines. A trailing newline does not create an extra line; a final line without a newline counts as one line.
- `redactions_applied`: integer total number of replacements actually made across all lines, counting each matched span once according to the ordered rules.
- `output`: JSON string semantically equal to the exact `--output` argument text supplied by the user.

**4. Stdout/stderr on failure**

Stdout is empty. Stderr contains one concise human-readable error line beginning with `error:`. Error messages may include the relevant path and JSONL line number, but must never include source line contents or credential values.

## RESTRICCIONES

| Aspecto | Restricción |
|---|---|
| Rendimiento | Single pass over the input; O(total input size) time; O(maximum line length) working memory plus constant state. Do not load the entire file into memory. Use linear-time regex patterns without catastrophic backtracking. |
| Procesamiento | Line-by-line streaming from the input file into the temporary output file. Strict UTF-8 decoding. No reformatting, trimming, normalization, sorting, or JSON reserialization of input lines. Atomic output publication via a temporary sibling file and `os.replace`. |
| Reproducibilidad | Fully deterministic: identical input, flags, and file paths produce identical output bytes and summary values. No randomness, timestamps, locale dependence, network calls, or environment-dependent formatting. |
| Aislamiento | Local filesystem access only. No network or external API calls, no `subprocess`, no `eval`/`exec`, no unsafe deserialization, no authentication, no metrics/tracing, no containers, and no database migrations. |
| Seguridad | Fail closed on every specified error. Validate overwrite conflicts before writing. Never print, log, or include secret values or raw line contents in diagnostics. Preserve the documented placeholder format and idempotency. |
| Dependencias | Python 3.9+ standard library only. No third-party packages. JSON parsing uses `json.loads` only. |

## CONDICIONES DE FALLO

| Situación | Comportamiento |
|---|---|
| `--input` or `--output` omitted, empty option value, or an unknown option is supplied | Exit 1; error on stderr; no stdout summary; no output written or replaced. |
| `--input` path does not exist, is a directory, is not a regular file, is unreadable, or has an extension other than `.log`/`.jsonl` case-insensitively | Exit 1; error on stderr; no stdout summary; no output written or replaced. |
| `--output` resolves to the same file as `--input`, including symlink or hardlink equivalence | Exit 1 before any write; no stdout summary; input untouched. |
| Output parent directory is missing or not writable, `--output` is a directory, temporary file creation fails, or atomic replace fails | Exit 1; error on stderr; no stdout summary; temporary file removed; any pre-existing unrelated output remains unchanged. |
| Input contains invalid UTF-8 | Exit 1; error on stderr; no stdout summary; no output published. |
| `.jsonl` mode encounters a non-empty line that is not valid JSON | Exit 1; error on stderr identifies the line number without echoing contents; no stdout summary; temporary output discarded and output not published. |
| Input read error or output write error occurs mid-stream | Exit 1; error on stderr; no stdout summary; temporary output discarded; no partial output published. |
| Unexpected internal exception occurs | Catch at top level, emit one concise `error:` line to stderr without traceback or sensitive data, exit 1, and clean up the temporary file. |
| No sensitive spans are found | Success: exit 0, faithful copy written, summary reports `redactions_applied` as 0. |
| Empty input file | Success: exit 0, empty output file written, summary reports `lines_processed` as 0 and `redactions_applied` as 0. |

Exit 0 is reserved exclusively for a successful processing run that publishes the output and prints the JSON summary. All failures exit 1.

## DEPENDENCIAS

- Python 3.9 or newer.
- Python standard library only; no third-party packages or external executables.
- Allowed standard-library functionality includes basic CLI parsing, regular expressions, JSON parsing with `json.loads`, filesystem/path handling, temporary files, and UTF-8 text I/O. Forbidden: network modules, `subprocess`, `eval`/`exec`, unsafe deserializers, and any dependency that performs external calls.

## EJEMPLO

Given the input file `sample.log`:

```text
2026-01-15 INFO login user=alice@example.com password=hunter2
2026-01-15 WARN auth Bearer eyJhbGciOiJIUzI1NiJ9.payload.sig api_key=sk-test_1234567890ABCDEF
2026-01-15 ERROR aws=AKIAIOSFODNN7EXAMPLE gh=ghp_1234567890abcdefghij1234567890abcdef
```

Command:

```bash
python secret_log_redactor.py --input sample.log --output sample.redacted.log --redact-emails
```

Expected output file `sample.redacted.log`:

```text
2026-01-15 INFO login user=[REDACTED:EMAIL] password=[REDACTED:SECRET]
2026-01-15 WARN auth Bearer [REDACTED:BEARER_TOKEN] api_key=[REDACTED:OPENAI_KEY]
2026-01-15 ERROR aws=[REDACTED:AWS_ACCESS_KEY] gh=[REDACTED:GITHUB_TOKEN]
```

Expected stdout, exactly one line:

```json
{"status":"ok","lines_processed":3,"redactions_applied":6,"output":"sample.redacted.log"}
```

Expected stderr: empty. Expected exit code: 0.

## REGLAS DE INTERPRETACIÓN (MANDATORIAS)

### 1. JERARQUÍA DE REGLAS

This contract is the sole source of truth for Generator, Auditor, and Refactorer. Explicit requirements in this contract override any generic pipeline default, stylistic preference, or convenience behavior. If two clauses appear to conflict, preserve fail-closed behavior, the “exit 0 implies JSON summary” invariant, the exact placeholder strings, and the rule ordering. Do not invent unspecified CLI options or output formats.

### 2. ALCANCE DE LOS DEFAULTS

Defaults are permitted only where this contract explicitly assigns them: `--redact-emails` defaults to `false`; an existing non-input `--output` file may be overwritten atomically; blank lines are preserved; no redactions still produces a copied output. Required inputs have no defaults. Any behavior not stated here must be implemented in the least surprising way consistent with the contract, without adding network access, third-party dependencies, or extra stdout content.

### 3. INTEROPERABILIDAD CON EL PIPELINE v2

This contract feeds the pipeline `Generator → Auditor → Refactorer`. Stage 1 generates `secret_log_redactor.py`. Stage 2 audits against this contract and emits a Markdown audit report that includes a machine-readable JSON block of findings. Stage 3 applies surgical remediation for Critical/High findings while preserving the contract; if Stage 2 finds zero Critical/High findings, Stage 3 is an exact copy of Stage 1.

For this run, the orchestrator must persist these workspace deliverables:

1. `examples/sample-run/01-input-contract.md` — this approved USER INPUT CONTRACT.
2. `examples/sample-run/02-stage1-generated.py` — the Stage 1 generated script.
3. `examples/sample-run/03-stage2-audit-report.md` — the Stage 2 audit report including its JSON block.
4. `examples/sample-run/04-stage3-refactored.py` — the Stage 3 refactored script, or an exact copy of Stage 1 when there are zero Critical/High findings.

### 4. PRECONDICIONES DEL CONTRATO

Python 3.9+ is available, the process can read the input file and write within the output file's parent directory, and the input uses strict UTF-8. The CLI is invoked as `python secret_log_redactor.py ...` from the directory containing the script. The input path exists before invocation and its extension identifies the mode. Output directory creation is not required. No external service, credential store, or network availability is assumed.

### 5. ALCANCE EXPLÍCITO FUERA DE CONTRATO

Out of scope and forbidden unless this contract is explicitly amended: network or external API access, `subprocess`, `eval`/`exec`, unsafe deserialization, authentication/authorization, metrics/tracing, containerization, database migrations, third-party libraries, recursive directory traversal or glob expansion, compressed inputs, format conversion, JSON reformatting, provider-side credential validation, and exhaustive secret discovery beyond the specified patterns. The tool is not a general DLP engine and must not claim to detect credentials outside the documented rules.
