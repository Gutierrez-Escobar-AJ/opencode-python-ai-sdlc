# End-to-End Sample Run: `secret_log_redactor.py`

This directory contains an unmodified, real-world execution of the **`opencode-python-ai-sdlc`** multi-agent pipeline. It demonstrates how a single user requirement is compiled into a formal contract, implemented in Python 3.9+, audited against adversarial edge cases, and surgically hardened without breaking CLI interfaces.

- **Model Used:** `DeepSeek V4.1 Flash 1214` (`high` reasoning effort)
- **Target Tool:** `secret_log_redactor.py` (Streaming Secret & PII Log Sanitizer, Python 3.9+ stdlib only)
- **Outcome:** 1 `Critical` + 1 `High` finding detected and surgically patched (`F-001`, `F-002`)

---

## What It Does, Why It Exists & Core Objective

### What It Does
`secret_log_redactor.py` is a standalone, zero-dependency Python 3.9+ command-line utility that streams `.log` (plain text) and `.jsonl` (newline-delimited JSON) files line-by-line and replaces high-risk credentials—HTTP `Bearer` tokens, OpenAI `sk-` keys, GitHub `ghp_` tokens, AWS `AKIA` access key IDs, and generic `password`/`secret`/`token`/`api_key` assignments—plus optional email addresses (`--redact-emails`) with deterministic `[REDACTED:<TYPE>]` placeholders.

### Why It Exists (The Problem It Solves)
Software engineers, SREs, and AI developers routinely need to inspect, share, or feed production logs and CI/CD traces into external bug trackers, support channels, or LLM coding assistants. Sharing raw logs creates an immediate credential-leakage vector, while ad-hoc `sed` or naive regex scripts frequently:
- Load multi-gigabyte log files entirely into memory and crash.
- Corrupt `.jsonl` syntax when replacing quoted or unquoted values.
- Overwrite source files in place or leave half-written outputs on failure.
- Echo the offending secret back into error logs when a line fails to parse.

### Core Objective
Provide an **idempotent, memory-bounded (`O(max line length)`), fail-closed sanitization gate** suitable for both human operators and automated pipelines. Its primary design invariant is that **`exit 0` strictly guarantees** the entire file was processed, byte-level line terminators and valid JSONL structure were preserved, the sanitized file was published atomically, and exactly one machine-readable JSON summary line was emitted to `stdout`.

---

## Artifacts in This Directory

| File | Pipeline Stage | Producing Agent | Role in Execution |
| :--- | :--- | :--- | :--- |
| [`01-input-contract.md`](01-input-contract.md) | **Stage 0 (Contract)** | `python-contract-planner` | Compiles user intent into an unambiguous, fail-closed specification. |
| [`02-stage1-generated.py`](02-stage1-generated.py) | **Stage 1 (Generator)** | `python-script-engineer` | Implements the standalone streaming CLI tool strictly from the contract. |
| [`03-stage2-audit-report.md`](03-stage2-audit-report.md) | **Stage 2 (Auditor)** | `python-code-auditor` | Audits Stage 1 against the contract and emits a synchronized JSON findings block. |
| [`04-stage3-refactored.py`](04-stage3-refactored.py) | **Stage 3 (Refactorer)** | `python-code-refactorer` | Applies minimal, `# FIX:`-tagged patches exclusively for `Critical` and `High` findings. |

---

## Step-by-Step Walkthrough

### 1. Contract Compilation (`01-input-contract.md`)

Instead of jumping straight into code generation, `python-contract-planner` locked down critical operational invariants before handing off to the orchestrator:

- **Strict CLI Semantics:** Only `--input`, `--output`, and `--redact-emails` are permitted. Even `-h`/`--help` is rejected with exit code `1` so that `exit 0` strictly guarantees a successful redaction run with a single JSON summary line on `stdout`.
- **Atomic File Publication:** Output must be streamed to a sibling temporary file and published via `os.replace` only after the entire file succeeds, ensuring partial outputs are never left behind.
- **Exact Byte & Terminator Preservation:** `\n`, `\r\n`, and unterminated final lines must be preserved verbatim, and already-redacted `[REDACTED:...]` spans must be skipped for idempotency.
- **Ordered Redaction Pipeline:** Enforces deterministic rule precedence (`Bearer` → `OpenAI sk-` → `GitHub ghp_` → `AWS AKIA` → generic key assignments → optional emails).

---

### 2. Initial Implementation (`02-stage1-generated.py`)

`python-script-engineer` generated a 385-line zero-dependency Python 3.9+ script (`secret_log_redactor.py`) featuring:

- Custom deterministic argument parsing without `argparse` help side effects.
- Span-aware regex substitution (`_sub_protected`) that splits lines around existing `[REDACTED:...]` markers so earlier matches are never double-redacted.
- Pre- and post-redaction `json.loads` validation in `.jsonl` mode to guarantee valid JSON output.
- Top-level fail-closed exception handling with automatic `tempfile` cleanup in `finally`.

---

### 3. Adversarial Audit & JSON Bridge (`03-stage2-audit-report.md`)

`python-code-auditor` (running with `write: false`, `edit: false`, `bash: false`) evaluated `02-stage1-generated.py` against `01-input-contract.md` and caught **two subtle contract and security violations** that pass superficial testing:

1. **`F-001` (`Critical`) — Universal Newline Translation Corrupts `\r\n` Bytes:**
   - **Location:** `02-stage1-generated.py` lines `310` and `346`.
   - **Root Cause:** `open(input_path, ...)` and `os.fdopen(fd, ...)` omitted `newline=""`. Python's default universal-newline translation silently converted `\r\n` terminators to `\n`, violating byte-faithful terminator preservation.
2. **`F-002` (`High`) — Symlink & Hardlink Overwrite Bypass:**
   - **Location:** `_paths_conflict` (`02-stage1-generated.py` lines `153–157`).
   - **Root Cause:** Comparing only `os.path.abspath` missed symlink aliases, canonical path differences, and hardlinks pointing to `--input`, allowing `--output` to collide with the source file.

Both findings were emitted in the human-readable report and synchronized 1-to-1 in the machine-readable JSON contract at the bottom of `03-stage2-audit-report.md`.

---

### 4. Surgical Remediation (`04-stage3-refactored.py`)

Triggered by `applicable_critical_high: 2`, `python-code-refactorer` consumed the verbatim Stage 1 script and Stage 2 JSON findings, applying **only** the two required fixes while leaving all other functions intact:

- **Fix for `F-001`:** Added `newline=""` to both `open()` and `os.fdopen()` calls, tagged inline with `# FIX: [F-001]`.
- **Fix for `F-002`:** Replaced lexical path comparison with `_paths_refer_to_same_file()`, checking `os.path.samefile()` (for hardlinks/symlinks) and `os.path.realpath()` (for canonical paths) before falling back to `os.path.abspath()`, tagged inline with `# FIX: [F-002]`.

---

## Running & Verifying the Refactored Script

You can test `04-stage3-refactored.py` locally with a sample log containing mixed credentials:

```bash
# 1. Create a sample input log
rm -f /tmp/sample.log && printf '%s\n' \
  '2026-01-15 INFO login user=alice@example.com password=hunter2' \
  '2026-01-15 WARN auth Bearer eyJhbGciOiJIUzI1NiJ9.payload.sig api_key=sk-test_1234567890ABCDEF' \
  '2026-01-15 ERROR aws=AKIAIOSFODNN7EXAMPLE gh=ghp_1234567890abcdefghij1234567890abcdef' \
  > /tmp/sample.log

# 2. Run the hardened redactor
python3 examples/sample-run/04-stage3-refactored.py \
  --input /tmp/sample.log \
  --output /tmp/sample.redacted.log \
  --redact-emails

# Expected stdout:
# {"status":"ok","lines_processed":3,"redactions_applied":6,"output":"/tmp/sample.redacted.log"}

# 3. Verify fail-closed symlink protection (exits 1 with no stdout)
ln -sf /tmp/sample.log /tmp/symlink.log
python3 examples/sample-run/04-stage3-refactored.py \
  --input /tmp/sample.log \
  --output /tmp/symlink.log
# Expected stderr:
# error: input and output refer to the same file
```