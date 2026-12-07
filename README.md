# Kazalabs Guardrails

Lean, evidence-gated AI agent guardrails, human-in-the-loop (HITL) plan checks, and a global harness onboarding kit for **Claude Code** and **Google Antigravity**.

## What Is Included

### 1. Four Lean Guardrail Gates (`guardrails_lean/`)
| Gate | Hook / Event | Purpose |
| :--- | :--- | :--- |
| **Gate 1 — Irreversible-Action Ask** | `ask_hook.py` (`PreToolUse`, `*`) + `proposals/native-ask-rules.json` | Prompts before destructive or outward-facing commands (`rm`/`Remove-Item`, `git push`/`reset --hard`/`clean`/`branch -D`, `npm publish`, `firebase deploy`, `gh` writes, `gcloud`/`databricks` writes, encoded PowerShell, shell wrappers). Fails closed (`exit 2`) on malformed input. |
| **Gate 2 — Compaction Decision Index** | `context_hook.py` (`SessionStart`, `PreCompact`, `PostCompact`) | Indexes decisions from `decision-log.md`, `ADR-nnnn` files, and `~/.brain/projects/<repo>/decisions` (capped at 4,000 chars) so owner rulings survive context compaction. |
| **Gate 3 — D119 Plan Gate** | `plan_gate.py` (`PreToolUse`, `ExitPlanMode`) | Blocks leaving plan mode if a plan contains `[MISSING]`/`[OPEN]` markers, lacks `## Owner decisions`, lists `## Accepted risks` without quoting the owner's words (or `- none`), lacks `## Steps` with `Check:` lines, or fails the audit header (`## Task prompt`, `## Verdict: PASS\|CONDITIONAL`, empty `## Blockers`). |
| **Gate 4 — Evidence Stop Check** | `stop_hook.py` (`Stop`) | Blocks unverified completion claims (`done`, `verified`, `fixed`, etc.) when no checking tool ran in the turn. |

### 2. Global Harness Onboarding Kit (`onboard/`)
Adapted from interactive onboarding workflows for **global harness customization** across Claude Code and Google Antigravity:

- **`onboard/SKILL.md` (`harness-onboard`):** Agent trainer that diagnoses your environment read-only, walks through a structured Q&A, previews exact diffs before touching disk, and verifies with machine gates.
- **`onboard/scripts/kazalabs-setup.mjs`:** KazaLabs-branded interactive terminal CLI (Node 18+, zero dependencies).
- **`onboard/reference/integration-depth-and-stack-router.md`:** Progressive **L0–L4 Integration Depth Hierarchy** (Core Contract → 12-Domain Skill Library & Stack Router → **Playwright** E2E + `@axe-core/playwright` WCAG 2.1 AA → **NotebookLM** research-first workflow & ADR trail → Full 4-Gate Guardrails + `~/.brain` monitors).
- **`onboard/reference/walkthrough-transcript.md`:** Pre-written back-and-forth Q&A walkthrough script.
- **`onboard/reference/harness-intake-template.md`:** Fillable Markdown intake form for users who prefer editing Markdown over the terminal wizard.

### 3. Modular AI Engineer Toolkit (`ADR-0002`)
Core hooks stay 100% Python stdlib (`< 100 ms`). Install optional engineering stacks only when needed via [pyproject.toml](pyproject.toml):

```bash
pip install -e .              # Core 4 guardrail hooks only (zero third-party deps)
pip install -e ".[ml]"        # Keras 3 (PyTorch/JAX/TF), torch, scikit-learn, optuna, cleanlab, duckdb
pip install -e ".[rag]"       # FastEmbed, FAISS, Qdrant, DuckDB (local-first retrieval)
pip install -e ".[evals]"     # Inspect AI, pytest (+ stdlib golden runner in evals/run_evals.py)
pip install -e ".[security]"  # detect-secrets (+ zero-plaintext-token security/gcp-secret-mcp-wrapper.mjs)
```

- **[stacks/](stacks/README.md):** Curated blueprints for `ml-keras` (Keras 3 multi-backend + held-out accuracy gate `starter_gate.py`), `rag-local` (FastEmbed/FAISS/DuckDB), and `spec-driven` (Kiro-style `requirements.md` -> `design.md` -> `tracker.md`).
- **[evals/](evals/README.md):** Deterministic golden-fixture eval runner (`python evals/run_evals.py`) wired into CI.
- **[security/](security/README.md):** Zero-plaintext-token `gcp-secret-mcp-wrapper.mjs` for Google Cloud Secret Manager-backed MCP servers.
- **[docs/adr/ADR-0002-ai-engineer-toolkit-architecture.md](docs/adr/ADR-0002-ai-engineer-toolkit-architecture.md):** Architecture Decision Record for the modular core + opt-in extras design.

---

## Quick Start

### Requirements
- **Python 3.12+** (standard library only — zero pip dependencies for the 4 gates)
- **Node.js 18+** (standard library only — zero npm dependencies for the KazaLabs setup CLI)

### Run the KazaLabs Interactive Setup Wizard
```bash
# 1. Read-only environment diagnostic (runtimes, ecosystems, plugins, stack signals)
node onboard/scripts/kazalabs-setup.mjs --diagnose --workspace /path/to/your/project

# 2. Launch the interactive step-by-step terminal wizard (preview -> apply -> verify)
node onboard/scripts/kazalabs-setup.mjs --interactive --workspace /path/to/your/project

# 3. Non-interactive preview -> apply -> check -> restore
node onboard/scripts/kazalabs-setup.mjs --preview --lang en --depth L4 --workspace /path/to/your/project
node onboard/scripts/kazalabs-setup.mjs --apply   --lang en --depth L4 --workspace /path/to/your/project
node onboard/scripts/kazalabs-setup.mjs --check   --workspace /path/to/your/project

# 4. Or generate a fillable Markdown intake form instead
node onboard/scripts/kazalabs-setup.mjs --emit-form harness-intake.md --workspace /path/to/your/project
```

### Wire the 4 Hooks into Claude Code (`~/.claude/settings.json`)
After cloning (or `pip install -e .`), merge the following into `~/.claude/settings.json` (back up `settings.json` first, and merge `proposals/native-ask-rules.json` into `permissions.ask`):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "*",
        "hooks": [{ "type": "command", "command": "python -I \"/path/to/kazalabs-guardrails/guardrails_lean/ask_hook.py\"", "timeout": 10, "onFailure": "block" }]
      },
      {
        "matcher": "ExitPlanMode",
        "hooks": [{ "type": "command", "command": "python -I \"/path/to/kazalabs-guardrails/guardrails_lean/plan_gate.py\"", "timeout": 10 }]
      }
    ],
    "SessionStart": [
      { "hooks": [{ "type": "command", "command": "python -I \"/path/to/kazalabs-guardrails/guardrails_lean/context_hook.py\"", "timeout": 10 }] }
    ],
    "PreCompact": [
      { "hooks": [{ "type": "command", "command": "python -I \"/path/to/kazalabs-guardrails/guardrails_lean/context_hook.py\"", "timeout": 10 }] }
    ],
    "PostCompact": [
      { "hooks": [{ "type": "command", "command": "python -I \"/path/to/kazalabs-guardrails/guardrails_lean/context_hook.py\"", "timeout": 10 }] }
    ],
    "Stop": [
      { "hooks": [{ "type": "command", "command": "python -I \"/path/to/kazalabs-guardrails/guardrails_lean/stop_hook.py\"", "timeout": 10 }] }
    ]
  }
}
```

### Run Local Verification Gates
```bash
# Python unit tests (52 tests), plan_gate mutation tests, and deterministic golden evals
python -m unittest discover -s tests -v
python tests/mutate_plan_gate.py
python evals/run_evals.py

# Node CLI & Secret Manager wrapper tests
node --test tests/test_secret_wrapper.mjs tests/test_setup_cli.mjs
```

---

## Repository Layout

```text
.
├── .github/workflows/ci.yml        # GitHub Actions CI (Ubuntu + Windows, Python 3.12 & 3.13)
├── guardrails_lean/                # Four standalone Python hook gates (stdlib only)
│   ├── ask_hook.py                 # Gate 1: irreversible-action ask (R8/R12/R14)
│   ├── context_hook.py             # Gate 2: decision index across compaction (R9)
│   ├── plan_gate.py                # Gate 3: D119 plan-exit gate
│   ├── stop_hook.py                # Gate 4: unverified-claim stop check (R7)
│   ├── detect.py                   # Shared claim/pattern detectors
│   └── shellparse.py               # Shell command tokenizer for Bash/PowerShell
├── onboard/                        # Global harness onboarding skill & KazaLabs CLI
│   ├── SKILL.md
│   ├── reference/
│   └── scripts/kazalabs-setup.mjs
├── plans/                          # Architecture & monitor migration plans
├── proposals/                      # Native permissions.ask rules proposal
├── tests/                          # Unit tests, mutation tests, and replay runners
├── tracker.md                      # Step-by-step gate tracker
├── state.md                        # Current status snapshot
└── LICENSE                         # MIT License
```

## Skill Library Branches (Licence-Cleared Only)

`main` stays lean (the 4 guardrail gates + `onboard/` kit + `NOTICE.md` + `LICENSE-CONTENT`). The open-licensed skill library is published on dedicated branches so you can pull only the domains you need or the full catalogue.

### 12 Consolidated Domain Branches (54 Cleared Skills)
| Branch | Domain | Default Layer | Skills |
| :--- | :--- | :---: | :--- |
| `skills/essentials` | Essentials (plan, grill, handoff, writing, harness) | `global` | 8 |
| `skills/business` | Business, marketing & sales | `global` | 8 |
| `skills/web` | Websites & user interfaces | `workspace` | 8 |
| `skills/software` | Software quality (debug, review, test, architecture) | `global` | 8 |
| `skills/backend` | Servers, databases & payments | `workspace` | 6 |
| `skills/data-ai` | Data engineering, ML & AI agents | `workspace` | 3 |
| `skills/mobile` | Mobile apps (Apple & cross-platform) | `workspace` | 2 |
| `skills/cloud-ops` | Cloud, CI/CD, observability & pre-deploy review | `workspace` | 5 |
| `skills/security-legal` | Security & privacy drafts (not legal advice; excludes QC Law 25) | `global` | 2 |
| `skills/platforms` | Business platforms & SaaS connectors | `workspace` | 2 |
| `skills/web3` | Blockchain & smart contracts | `workspace` | 1 |
| `skills/french` | Everyday Québec French (`fr-CA`, casual register) | `global` | 1 |

### Full Cleared Catalogue & Governance Branches
| Branch | Contents |
| :--- | :--- |
| `skills/full-cleared` | All **1,286** licence-cleared skills from the upstream ledger (`status: cleared`, mergeable open licences only). |
| `governance/guides` | Engineering guides on **AI Governance**, **Security & Privacy Compliance** (NIST CSF 2.0, NIST SSDF, ISO/IEC 27001, MITRE ATLAS, OWASP LLM Top 10 & ASVS, SLSA, CIS Controls, GDPR, CCPA/CPRA, PIPEDA, Québec Law 25), **Ethics & Responsible AI** (NIST AI RMF, ISO/IEC 42001, EU AI Act, OECD, W3C WCAG 2.1), **Copyright & Open-Source Licensing** (SPDX, OSI, CC BY 4.0), and **AI Engineering Best Practices** (`docs/governance/`). |

```bash
# Example: fetch one domain branch or the full cleared library
git fetch origin skills/essentials
git checkout origin/skills/essentials -- skills/
```

---

## Upstream Providers & Attribution

This repository redistributes and adapts open-licensed skills authored by upstream maintainers. Full per-skill notices live in [NOTICE.md](NOTICE.md) and [LICENSE-CONTENT](LICENSE-CONTENT). Every upstream provider below is cited with its repository and licence:

| Upstream Provider / Repo | Licence | Role in This Library |
| :--- | :--- | :--- |
| [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) | MIT (code) / CC BY 4.0 (content) | Primary community catalogue (1,036 cleared skills) |
| [mattpocock/skills](https://github.com/mattpocock/skills) | MIT | Planning, grilling, handoff, prototyping & interactive setup patterns (`grill-me`, `grill-with-docs`, `handoff`, `setup-matt-pocock-skills`, `prototype`, `improve-codebase-architecture`) |
| [obra/superpowers](https://github.com/obra/superpowers) | MIT | Verification-before-completion, TDD, systematic debugging, and brainstorming workflows |
| [anthropics/skills](https://github.com/anthropics/skills) | Apache-2.0 | Reference skills & plugin conventions |
| [expo/skills](https://github.com/expo/skills) | MIT | Cross-platform React Native / Expo mobile skills |
| [huggingface/skills](https://github.com/huggingface/skills/tree/main/skills/transformers-js) | Apache-2.0 | Transformers.js skill |
| [antonbabenko/terraform-skill](https://github.com/antonbabenko/terraform-skill) | Apache-2.0 | Terraform infrastructure skill |
| [olgasafonova/SkillCheck-Free](https://github.com/olgasafonova/SkillCheck-Free) | MIT | Skill auditing skill |
| [astropy/astropy](https://github.com/astropy/astropy) & [networkx/networkx](https://github.com/networkx/networkx) | BSD-3-Clause | Scientific Python domain skills |

---

## Formal Upstream Contributions & Branch Requests

Where KazaLabs adapted or extended upstream skills (such as Windows PowerShell compatibility, dual-ecosystem Claude Code + Antigravity parity, D119 HITL approval gates, or bilingual `fr-CA` support), we publish our edits cleanly on dedicated branches and welcome upstream review or pull requests:

| Adapted Skill / Feature | KazaLabs Branch & Path | Upstream Repo & Path | Summary of KazaLabs Edits |
| :--- | :--- | :--- | :--- |
| **`harness-onboard`** (adapted from interactive onboarding & setup patterns) | `main` -> `onboard/SKILL.md` & `onboard/scripts/kazalabs-setup.mjs` | [mattpocock/skills](https://github.com/mattpocock/skills) (`skills/engineering/setup-matt-pocock-skills`) & [obra/superpowers](https://github.com/obra/superpowers) | Generalized from single-repo setup to global dual-ecosystem harness customization (read-only diagnostic, L0–L4 depth hierarchy with Playwright & NotebookLM, stack router, fillable Markdown form + Node 18+ interactive CLI). |
| **Verification & Plan Gate Parity (`D119`)** | `main` -> `guardrails_lean/plan_gate.py`, `guardrails_lean/stop_hook.py` | [obra/superpowers](https://github.com/obra/superpowers) (`verification-before-completion`) | Added machine-enforced `ExitPlanMode` gate (blocks `[MISSING]`/`[OPEN]`, requires `## Owner decisions` and quoted `## Accepted risks`) plus mutation tests (`tests/mutate_plan_gate.py`) and Windows PowerShell tokenizer (`shellparse.py`). |
| **Consolidated Domain Packs (54 skills)** | `skills/essentials` .. `skills/french` -> `skills/<name>/` | [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) | Deduplicated into 12 domain branches with verified `---` frontmatter and preserved upstream attribution in `NOTICE.md`. |

**For upstream maintainers:** If you would like any of these adaptations opened as a formal PR against your repository (or want an attribution line adjusted or a skill removed), please open an issue on `kazaxlabs/kazalabs-guardrails` referencing the branch and skill path above.

---

## Pre-Release Status & Roadmap (`v0.1.0-alpha`)

This repository is currently in **pre-release (`v0.1.0-alpha`)**. All four guardrail gates and the global onboarding kit are tested and live; the **Request Miner** is intentionally held back for a future release:

- **Coming next — Request Miner v2:**
  - Native extractor for both **Google Antigravity** (`transcript_full.jsonl`) and **Claude Code** (JSONL) transcripts.
  - Self-contained training & evaluation pipeline with no hardcoded private audit paths.
  - Quality gate before shipping: held-out accuracy `>= 0.90` (last measured `0.85` on `N=40`, so held back until it clears the bar).
  - Interactive labelling and review flow aligned with the `D119` HITL plan gate.

## License

[MIT](LICENSE) © 2026 kazaxlabs
