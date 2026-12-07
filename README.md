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

---

## Quick Start

### Requirements
- **Python 3.12+** (standard library only — zero pip dependencies for the 4 gates)
- **Node.js 18+** (standard library only — zero npm dependencies for the KazaLabs setup CLI)

### Run the KazaLabs Interactive Setup Wizard
```bash
# 1. Read-only environment diagnostic (runtimes, ecosystems, plugins, stack signals)
node onboard/scripts/kazalabs-setup.mjs --diagnose --workspace /path/to/your/project

# 2. Launch the interactive step-by-step terminal wizard
node onboard/scripts/kazalabs-setup.mjs --interactive --workspace /path/to/your/project

# 3. Or generate a fillable Markdown intake form instead
node onboard/scripts/kazalabs-setup.mjs --emit-form harness-intake.md --workspace /path/to/your/project
```

### Run Local Verification Gates
```bash
# Unit test suite (52 tests)
python -m unittest discover -s tests -v

# Plan gate mutation tests (verifies every check catches deliberate breaks)
python tests/mutate_plan_gate.py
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

## Pre-Release Status & Roadmap (`v0.1.0-alpha`)

This repository is currently in **pre-release (`v0.1.0-alpha`)**. All four guardrail gates and the global onboarding kit are tested and live; the **Request Miner** is intentionally held back for a future release:

- **Coming next — Request Miner v2:**
  - Native extractor for both **Google Antigravity** (`transcript_full.jsonl`) and **Claude Code** (JSONL) transcripts.
  - Self-contained training & evaluation pipeline with no hardcoded private audit paths.
  - Quality gate before shipping: held-out accuracy `>= 0.90` (last measured `0.85` on `N=40`, so held back until it clears the bar).
  - Interactive labelling and review flow aligned with the `D119` HITL plan gate.

## License

[MIT](LICENSE) © 2026 kazaxlabs
