# opencode-python-ai-sdlc

[![OpenCode](https://img.shields.io/badge/Orchestrator-OpenCode-111827?style=flat-square)](https://opencode.ai)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![MCP Context7](https://img.shields.io/badge/MCP-Context7-10B981?style=flat-square)](https://github.com/upstash/context7)
[![Architecture](https://img.shields.io/badge/Architecture-Zero--Trust%20Multi--Agent-6366F1?style=flat-square)](#pipeline-architecture)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=flat-square)](LICENSE)

<p align="center">
  <img src="assets/logo.jpeg" alt="opencode-python-ai-sdlc logo" width="240">
</p>

**A complete, deterministic AI-SDLC system for OpenCode that enables rapid, reliable Python 3.9+ prototyping and production development with structured Human-in-the-Loop (HITL) evaluation.**

`opencode-python-ai-sdlc` bridges the speed of AI-assisted prototyping with the rigor of production software engineering. Instead of relying on fragile single-prompt generation or unbounded autonomous loops, it combines formal input contracts, zero-trust role isolation, adversarial static auditing, and surgical remediation—keeping the human engineer in control at every critical decision gate.

---

## Table of Contents

- [Why This Architecture?](#why-this-architecture)
- [Human-in-the-Loop (HITL) Governance](#human-in-the-loop-hitl-governance)
- [Pipeline Architecture](#pipeline-architecture)
- [Agents & Zero-Trust Permission Matrix](#agents--zero-trust-permission-matrix)
- [Modular Skill Registry (21 Skills)](#modular-skill-registry-21-skills)
- [MCP Integration (`Context7`)](#mcp-integration-context7)
- [Prerequisites & Installation](#prerequisites--installation)
- [Usage Workflow](#usage-workflow)
- [Output Contract & Traceability](#output-contract--traceability)
- [End-to-End Sample Run](#end-to-end-sample-run)
- [Repository Structure](#repository-structure)
- [License](#license)

---

## Why This Architecture?

Building Python tools with AI usually forces a false trade-off between **speed** and **trust**: fast prototypes cut corners on error handling and security, while manual hardening slows delivery down.

`opencode-python-ai-sdlc` eliminates that trade-off by structuring the full Software Development Life Cycle (SDLC) into isolated, deterministic stages:

1. **Rapid Prototyping Without Silent Assumptions:** You start from a rough idea; the primary planner agent resolves ambiguities, security boundaries, and `[REQUIRED]` vs. `[OPTIONAL]` defaults in a single structured pass before a single line of code is written.
2. **Reliable Execution from Day One:** Every generated script enforces fail-closed input validation, PEP 8 modularity, type hints, bounded resource usage, and a `pytest` suite—turning initial prototypes into production-ready baselines immediately.
3. **Zero Context Degradation ("Telephone Effect"):** The orchestrator transfers code literally (`verbatim`) across stages and connects the auditor to the refactorer through a 1-to-1 synchronized JSON findings contract rather than lossy prose summaries.
4. **Surgical Hardening & Token Economy:** Instead of rewriting working code or bloating context windows, the refactorer patches **only** `Critical` and `High` (`applicable=true`) findings, leaving intact functions untouched and tagging every behavioral fix with `# FIX:` or `# FIX-WARNING:`.

---

## Human-in-the-Loop (HITL) Governance

Automation is valuable only when humans can audit, steer, and trust its outcomes. This system embeds **two explicit HITL evaluation checkpoints** so you never have to blindly review hundreds of lines of generated code:

* **HITL Gate 1 — Contract Sign-Off (Pre-Execution):**
  `python-contract-planner` operates in strict read-only mode (`write: false`, `bash: false`) and cannot trigger code generation on its own. It presents a consolidated `USER INPUT CONTRACT` (`STATUS: CONTRACT READY FOR ORCHESTRATOR.`), allowing you to verify scope, CLI flags, dependencies, and failure modes before committing compute tokens.
* **HITL Gate 2 — Audit & Surgical Diff Review (Post-Execution):**
  Once the pipeline finishes, you receive an executive risk score, a machine-readable JSON findings report, and inline `# FIX:` / `# FIX-WARNING:` annotations on the exact lines modified for security or contract compliance—letting you evaluate trade-offs and approve deployment in minutes.

---

## Pipeline Architecture

```text
+-------------------------------------------------------------------------+
|                           USER REQUIREMENTS                             |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|  PRIMARY AGENT: python-contract-planner                                 |
|  • Read-only elicitation & triage (write/edit/bash/context7: DENIED)    |
|  • Resolves [REQUIRED] vs [OPTIONAL] requirements in a single pass      |
|  • Output: STATUS: CONTRACT READY FOR ORCHESTRATOR.                     |
+------------------------------------+------------------------------------+
                                     |
                        [ HITL GATE 1: USER APPROVAL ]
                                     |
                                     v
+-------------------------------------------------------------------------+
|  SUBAGENT: python-pipeline-orchestrator                                 |
|  • Governs deterministic 3-stage execution, verbatim handoffs & QA gates|
+----+-------------------------------+-------------------------------+----+
     |                               |                               |
     v                               v                               v
+-----------------------+   +-----------------------+   +-----------------------+
| STAGE 1: GENERATOR    |   | STAGE 2: AUDITOR      |   | STAGE 3: REFACTORER   |
| python-script-        |-->| python-code-          |-->| python-code-          |
| engineer              |   | auditor               |   | refactorer            |
|                       |   |                       |   |                       |
| • Fail-closed CLI     |   | • Read-only static &  |   | • Runs ONLY if        |
| • Type hints & PEP 8  |   |   adversarial audit   |   |   Critical/High > 0   |
| • Rotating logs       |   | • Human report +      |   | • Preserves CLI &     |
| • Pytest edge suite   |   |   machine JSON block  |   |   benign behavior     |
| • Context7 (3rd-party)|   | • Context7 (API check)|   | • Tags # FIX: patches |
+-----------------------+   +-----------------------+   +-----------------------+
                                     |                               |
                                     +---------------+---------------+
                                                     |
                                                     v
                                    +---------------------------------+
                                    |  INTERNAL QA GATE & HITL GATE 2 |
                                    |  • Python 3.9+ syntax check     |
                                    |  • CLI signature preservation   |
                                    |  • Finding-to-#FIX traceability |
                                    +---------------------------------+
```

---

## Agents & Zero-Trust Permission Matrix

All permissions are centrally enforced in `opencode.json`:

| Agent | Mode | `write` / `edit` | `bash` | `context7_*` | `task` | Core Responsibility |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`python-contract-planner`** | `primary` | `false` | `false` | `false` | — | Interviews the user and compiles a validated `USER INPUT CONTRACT`. |
| **`python-pipeline-orchestrator`** | `subagent` | `true` | `true` | `false` | `engineer`, `auditor`, `refactorer` | Executes Stage 1 → Stage 2 → Stage 3 with literal handoffs and early-stop gates. |
| **`python-script-engineer`** | `subagent` | `true` | `true` | `true` | — | Builds standalone, PEP 8 compliant Python 3.9+ scripts and `pytest` suites from contract. |
| **`python-code-auditor`** | `subagent` | `false` | `false` | `true` | — | Performs two-stage static & adversarial security auditing; outputs report + JSON. |
| **`python-code-refactorer`** | `subagent` | `true` | `true` | `true` | — | Applies minimal, non-cosmetic patches for `Critical`/`High` issues without breaking contracts. |

---

## Modular Skill Registry (21 Skills)

Each agent has `"*": "deny"` configured in `opencode.json` and loads only the exact skills bound to its lifecycle phase:

### 1. Contract Elicitation & Compilation (`python-contract-planner`)
- `python-contract-elicitation-and-triage` — Separates `[REQUIRED]` blocking inputs from `[OPTIONAL]` defaults in a single grouped interview round.
- `python-contract-compiler-and-handoff` — Validates cross-section consistency (`INPUTS`, `OUTPUTS`, `FAILURE CONDITIONS`, `DEPENDENCIES`) before emitting `CONTRACT READY`.

### 2. Pipeline Orchestration & QA Gates (`python-pipeline-orchestrator`)
- `python-pipeline-handoff-and-gates` — Enforces verbatim artifact transfers and canonical stop messages.
- `python-pipeline-context-and-qa-gate` — Passes operational scope metadata to Stage 2 and validates syntax/traceability post-Stage 3.
- `python-pipeline-output-contract` — Guarantees deterministic output formatting across 2-stage (clean audit) and 3-stage (remediated) runs.

### 3. Code Generation & Hardening (`python-script-engineer`)
- `python-script-scaffolding` — Enforces `main()`, `argparse`, modular functions, `type hints`, and structured docstrings.
- `python-cli-security-hardening` — Implements fail-closed boundary validation, safe path handling, and injection prevention.
- `python-contract-schema-validation` — Validates input/output schemas strictly against contract definitions.
- `python-resilience-observability` — Configures structured console and rotating file logging (`app.log`) without log injection.
- `python-streaming-resource-control` — Bounds memory, file size, and batch processing resources.
- `python-pytest-suite` — Generates deterministic `pytest` unit and edge-case tests alongside the script.
- `concise-token-efficient-coding` — Eliminates structural duplication (Rule of Three) without omitting safety checks.

### 4. Adversarial & Production Auditing (`python-code-auditor`)
- `python-audit-repo-triage` — Performs funnel-based two-stage code inspection to minimize token consumption.
- `python-threat-security-audit` — Evaluates trust boundaries, attack surfaces, deserialization, execution primitives, and DoS vectors.
- `python-production-readiness-audit` — Assesses operability, observability, error handling, and reproducibility.
- `python-performance-scale-audit` — Identifies algorithmic bottlenecks and unbounded I/O operations.
- `python-audit-evidence-verification` — Eliminates false positives, enforces `N/A` consolidation for local CLI scripts, and synchronizes JSON findings 1-to-1.

### 5. Surgical Remediation (`python-code-refactorer`)
- `python-audit-fix-triage` — Filters strictly for `severity` in `["Critical", "High"]` with `applicable=true`.
- `python-surgical-security-remediation` — Replaces vulnerable patterns with fail-closed defenses while banning cosmetic `try/except pass` patches.
- `python-contract-preserving-patch-verification` — Verifies `--help`, CLI flags, public signatures, and benign behavior remain intact.
- `python-regression-and-fix-testing` — Updates affected fail-closed tests and verifies exploit payloads are blocked.
- `concise-token-efficient-coding` — Applied exclusively to newly written `# FIX:` lines without rewriting untouched functions.

---

## MCP Integration (`Context7`)

To prevent hallucinated or deprecated third-party library signatures without polluting planner/orchestrator context windows, [`@upstash/context7-mcp`](https://github.com/upstash/context7) is wired selectively:

- **Disabled (`false`)** in `python-contract-planner` and `python-pipeline-orchestrator`.
- **Enabled (`true`)** in `python-script-engineer`, `python-code-auditor`, and `python-code-refactorer`, with explicit guardrails:
  - Queried **only** for third-party packages authorized in `DEPENDENCIES` (never for the Python standard library).
  - Used by the **Auditor** to verify whether flagged third-party APIs are genuinely deprecated or unsafe before reporting.
  - Used by the **Refactorer** to locate safe replacement methods within existing dependencies without introducing new packages.

---

## Prerequisites & Installation

### Prerequisites
- **[OpenCode CLI](https://opencode.ai)** installed and configured with your preferred LLM provider.
- **Python 3.9+** with `pytest` available in your environment.
- **Node.js & `npx`** (used automatically by OpenCode to launch `@upstash/context7-mcp@latest`).

### Setup in Any Project

1. Clone this repository:
   ```bash
   git clone [https://github.com/Gutierrez-Escobar-AJ/opencode-python-ai-sdlc.git](https://github.com/Gutierrez-Escobar-AJ/opencode-python-ai-sdlc.git)
   ```

2. Copy `opencode.json` and the `.opencode/` directory into the root of your target Python workspace (or merge into `~/.config/opencode/` for global availability):
   ```bash
   cp -r opencode-python-ai-sdlc/opencode.json opencode-python-ai-sdlc/.opencode /path/to/your-project/
   ```

3. Launch OpenCode in your project directory:
   ```bash
   cd /path/to/your-project
   opencode
   ```

---

## Usage Workflow

1. **Select the Primary Agent:** Start your session with `python-contract-planner` (default `primary` mode).
2. **Describe Your Prototype or Tool:** State the task, inputs, expected outputs, error conditions, and any external libraries (e.g., `pydantic`, `httpx`, `typer`).
3. **Complete the Single-Round Interview:** If any `[REQUIRED]` parameter is missing or conflicts with default security boundaries, the planner presents a single consolidated `DRAFT` summary (`STATUS: DRAFT`). Provide the missing details.
4. **HITL Gate 1 — Approve the Ready Contract:** Review the `USER INPUT CONTRACT` (`STATUS: CONTRACT READY FOR ORCHESTRATOR.`) and confirm handoff.
5. **Deterministic Execution:** `python-pipeline-orchestrator` automatically runs:
   - **Stage 1 (`python-script-engineer`)** → Generates the Python 3.9+ script + `pytest` suite.
   - **Stage 2 (`python-code-auditor`)** → Produces the technical audit report and synchronized JSON findings.
   - **Stage 3 (`python-code-refactorer`)** → Executes **only** if `Critical` or `High` findings exist; otherwise, Stage 3 is skipped cleanly.
6. **HITL Gate 2 — Evaluate Findings & Ship:** Inspect the audit summary and inline `# FIX:` annotations to validate behavior before merging or deploying.

---

## Output Contract & Traceability

### When Stage 3 Runs (`Critical` or `High` Findings Detected)
The pipeline returns three strictly delimited artifacts with zero conversational filler:

```markdown
### Stage 1 — Generated script
```python
# Initial contract-compliant implementation
```

### Stage 2 — Audit report
# Executive Summary, Technical Report, Action Plan & Synchronized JSON block

### Stage 3 — Refactored script
```python
# Surgically hardened code with inline audit traceability:
# FIX: [SEC-001] behavior changed from fail-open to fail-closed (required by Critical/High)
```
```

### When Stage 2 Finds Zero `Critical`/`High` Issues
Stage 3 is bypassed to save tokens and preserve verified code, ending with the canonical gate message:

```text
No Critical/High findings to fix; no refactor performed.
```

---

## End-to-End Sample Run

See [`examples/sample-run/`](examples/sample-run/README.md) for a complete, unmodified execution building **`secret_log_redactor.py`** (a streaming credential & PII log sanitizer):

- [`01-input-contract.md`](examples/sample-run/01-input-contract.md) — Approved contract compiled by `python-contract-planner`.
- [`02-stage1-generated.py`](examples/sample-run/02-stage1-generated.py) — Initial 385-line stdlib implementation.
- [`03-stage2-audit-report.md`](examples/sample-run/03-stage2-audit-report.md) — Adversarial audit catching CRLF terminator loss (`F-001`, `Critical`) and symlink/hardlink overwrite bypass (`F-002`, `High`).
- [`04-stage3-refactored.py`](examples/sample-run/04-stage3-refactored.py) — Surgically patched script with `# FIX:` traceability.

---

## Repository Structure

```text
opencode-python-ai-sdlc/
├── .gitignore
├── LICENSE
├── README.md
├── opencode.json                  # MCP config + strict agent tool/skill permissions
├── .opencode/
│   ├── agents/                    # 5 role-isolated agent system prompts
│   └── skills/                    # 21 modular domain & gatekeeper skills
└── examples/
    └── sample-run/                # End-to-end walkthrough, contract, audit JSON & patched script
```

---

## License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for more information.
