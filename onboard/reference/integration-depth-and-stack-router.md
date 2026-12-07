# Integration Depth Hierarchy & Stack Router

Reference for `harness-onboard` (`SKILL.md`). Maps a user's diagnosed environment and goals onto a progressive **L0–L4 Integration Depth Hierarchy** and routes their agent to the framework that best fits their stack.

---

## 1. Integration Depth Hierarchy (`L0` -> `L4`)

Choose the lowest level that solves the user's real headaches; higher levels inherit everything below them.

| Level | Name | What It Integrates | Best For | Verification Gate |
| :---: | :--- | :--- | :--- | :--- |
| **L0** | **Core Contract & Plan Gate** | Global working contract (`AGENTS.md` / `CLAUDE.md` / `GEMINI.md`), evidence discipline (`measured` / `sourced` / `model-prior`), D119/D121 HITL approval & `plan-gate.md`, plain-English summaries | Every user (minimum baseline) | Contract char budget `< 12,000`; `sync-contract --check` exit `0` |
| **L1** | **Skill Library & Stack Router** | Full or domain-filtered skill library across 12 capability areas, split cleanly across **Global** (`~/.gemini/config/skills/`, `~/.claude/skills/`) and **Workspace** (`<project>/.agents/skills/`), plus stack-specific rules | Builders shipping across 1+ domains | All installed `SKILL.md` pass frontmatter check; rule budget `< 20,000` tokens |
| **L2** | **Playwright Verification Pyramid** | Adds visual, functional, and accessibility E2E verification: Vitest/unit -> **Playwright (`1.64+`)** across mobile (`390x844`) & desktop viewports -> **`@axe-core/playwright`** WCAG 2.1 AA -> Lighthouse/bundle-budget CI + Chrome DevTools MCP | Frontend, SaaS, and web-app teams | Playwright E2E + axe-core exit `0` on target routes |
| **L3** | **NotebookLM Research & Evidence Trail** | Adds the **NotebookLM research-first workflow** (`preferences.md` §0.3): start online research in NotebookLM, enforce source hierarchy (`standards body > primary vendor > educator > practitioner`), require fetched HTTP 200 sources, and log architectural trade-offs via `harness-and-harden` MCP / `docs/adr/ADR-NNNN-*.md` | Architects, consultants, strategy & technical R&D | Zero unsourced load-bearing claims; ADRs indexed |
| **L4** | **Guardrails, Hooks & Cross-Agent Brain** | Full dual-ecosystem parity: **Claude Code** `guardrails-lean` 4 live hooks (Gate 1 irreversible-action ask + native `permissions.ask`, Gate 2 compaction decision index, Gate 3 D119 `plan_gate.py`, Gate 4 R7 `stop_hook.py`) + **Antigravity** always-on parity rules (`plan-gate.md`, `evidence-gate-check.md`, `brain-tracker.md`) + `~/.brain` (`progress-status` MCP) + repo-scoped cross-agent channel | Power users running both Claude Code and Antigravity | `unittest` + `mutate_plan_gate.py` exit `0`; clean IDE startup log |

---

## 2. Stack-to-Framework Router

During Step 1 (`--diagnose`), inspect the workspace's lockfiles and deploy configs to route the user's agent to the best-fit stack profile:

| Detected Signals | Routed Stack Profile | Recommended Layer & Skills | Verification Gate Chain |
| :--- | :--- | :--- | :--- |
| `vite.config.*` + `react` + `tailwindcss` + `firebase.json` | **KazaLabs Web App (React + Vite + Tailwind + Firebase)** | Global: `essentials`, `software` · Workspace: `web`, `backend` (`firebase` emulators, Hexagonal `domain/ports/adapters`, `ui/features/pages/content` layering) | `typecheck -> oxlint -> vitest -> firebase rules tests -> vite build -> playwright + axe-core` |
| `next.config.*` or `wrangler.toml` / `vercel.json` | **Edge SSR Web App (Next.js / Cloudflare Workers)** | Global: `essentials`, `software` · Workspace: `web`, `cloud-ops` | `typecheck -> lint -> unit -> next build -> playwright` |
| `pyproject.toml` / `requirements.txt` (`fastapi`, `pytest`, `unittest`) | **Python Service / Automation / AI** | Global: `essentials`, `software` · Workspace: `backend`, `data-ai` | `ruff/lint -> pytest/unittest -> mutation or replay gate` |
| `Cargo.toml` | **Rust Systems / CLI** | Global: `essentials`, `software` · Workspace: `backend` (`systems-rust`) | `cargo fmt --check -> cargo clippy -> cargo test` |
| `*.xcodeproj` / `pubspec.yaml` / `app.json` (Expo) | **Mobile App (Swift / Flutter / React Native)** | Global: `essentials` · Workspace: `mobile`, `web` | Platform build + unit/UI test suite |
| No code repo (strategy, proposals, marketing, ops) | **Business & Advisory Workspace** | Global: `essentials`, `business`, `french` (if `fr-CA`) · Optional L3 NotebookLM | Structured `tracker.md` + `state.md` + source-backed deliverables |

---

## 3. Capability Domains & Default Layers (Full Skill Library)

| Domain ID | Focus | Default Layer | Included by Default |
| :--- | :--- | :---: | :---: |
| `essentials` | Plan, grill, handoff, writing, harness workflow | `global` | Always |
| `business` | Strategy, pricing, SEO, sales, product discovery | `global` | Opt-in |
| `web` | Frontend UI, UX flows, a11y, Playwright visual checks, 3D/motion | `workspace` | Opt-in |
| `software` | Debugging, code review, TDD, architecture, multi-agent orchestration | `global` | Opt-in |
| `backend` | Node/TS, Python, JVM/.NET/Go, Rust, databases, billing | `workspace` | Opt-in |
| `data-ai` | Data pipelines, ML engineering, AI agent & prompt design | `workspace` | Opt-in |
| `mobile` | Swift/Apple, React Native, Flutter, Android | `workspace` | Opt-in |
| `cloud-ops` | Cloud infra, CI/CD, observability, pre-deployment review | `workspace` | Opt-in |
| `security-legal` | Threat modeling, privacy/GDPR & contract drafts (not legal advice; excludes QC Law 25) | `global` | Opt-in |
| `platforms` | Odoo, Shopify, WordPress, Salesforce, HubSpot, Zapier/n8n | `workspace` | Opt-in |
| `web3` | Solidity, smart contract testing & audit prep | `workspace` | Opt-in |
| `french` | Everyday Québec French (`fr-CA`, casual register; not formal government French) | `global` | Opt-in |
