# Walkthrough Transcript — Global Harness Onboarding (Reference Script)

Pre-written back-and-forth Q&A script modeled after `smb-onboard`'s happy path and `setup-matt-pocock-skills`, adapted for **global harness customization** across Claude Code and Antigravity. Agents follow this pacing: **diagnose read-only -> ask one focused group at a time -> recommend first -> preview exact diff -> apply only on "yes" -> verify with a machine gate.**

---

### Turn 1 — User kicks off onboarding
> **User:** Set up my global harness and diagnose my current setup.

> **Agent:** I ran a read-only check of your environment first (`node onboard/scripts/kazalabs-setup.mjs --diagnose`):
> - **Runtimes:** Node `v24.15`, Python `3.14`, Git `2.54`, `gh` authenticated, `gcloud` active.
> - **Ecosystems:** Both Claude Code (`~/.claude/`) and Antigravity (`~/.gemini/config/`) detected.
> - **Detected stack signals in your workspace:** `vite.config.ts`, `react`, `tailwindcss`, `firebase.json`, `playwright.config.ts`.
> - **Gaps spotted:** No workspace `.agents/rules/`, Playwright verification not wired into your harness rules, and no cross-agent plan gate in Antigravity.
>
> **Question 1 of 4 — Language & setup interface:**
> 1. **Language:** English or French (`fr-CA`: everyday Québec French for guides, technical French for engineer docs)?
> 2. **Setup mode:** KazaLabs interactive terminal wizard (Recommended) or a fillable Markdown form (`harness-intake.md`)?

---

### Turn 2 — User picks language & interface
> **User:** English, and give me the KazaLabs terminal wizard.

> **Agent:** Got it — English + KazaLabs terminal wizard (`node onboard/scripts/kazalabs-setup.mjs --interactive`).
>
> **Question 2 of 4 — Integration Depth (`L0`–`L4`):**
> Based on your detected stack (React/Vite/Firebase + Playwright + both Claude Code and Antigravity), I recommend **L4 (Full Guardrails, Playwright E2E, NotebookLM Research & Cross-Agent Brain)**.
> - **L0:** Core contract + D119 plan gate only.
> - **L1:** L0 + skill library & stack routing.
> - **L2:** L1 + Playwright E2E (`390x844` + desktop) & `@axe-core/playwright` WCAG 2.1 AA verification.
> - **L3:** L2 + NotebookLM research-first workflow & `harness-and-harden` ADR trail.
> - **L4 (Recommended):** L3 + `guardrails-lean` 4 hooks (Claude Code) + Antigravity parity rules + `~/.brain` monitors.
>
> Which integration depth do you want?

---

### Turn 3 — User picks depth & confirms stack routing
> **User:** L4 — include Playwright and NotebookLM research.

> **Agent:** Locked in **L4**.
>
> **Question 3 of 4 — Stack Router & Skill Domains:**
> Your lockfiles match the **KazaLabs Web App (React + Vite + Tailwind + Firebase)** profile (`typecheck -> lint -> vitest -> firebase rules -> build -> playwright + axe-core`).
>
> For your skill library (`essentials` is always installed globally), I recommend:
> - **Global (`~/.gemini/config/skills/` & `~/.claude/skills/`):** `essentials`, `software`, `business`, `security-legal`
> - **Workspace (`<project>/.agents/skills/`):** `web`, `backend`, `cloud-ops`
>
> Want this curated split (keeps your ~20,000-token skill budget clean), or do you want the **full 12-domain library** with on-demand search routing?

---

### Turn 4 — User chooses library scope & layers
> **User:** Curated split, and keep Playwright + NotebookLM habits in my standing rules.

> **Agent:** Here is the exact **dry-run preview** (`--preview` — nothing written yet):
> - **Profile:** `lang=en`, `depth=L4`, `stack=react-vite-firebase`, `playwright=on`, `notebooklm=on`
> - **Global files:** `ADD ~/.gemini/config/rules/plan-gate.md`, `ADD ~/.gemini/config/rules/evidence-gate-check.md`, `UPDATE ~/.claude/settings.json` (4 lean gates; backup written first)
> - **Workspace files:** `ADD <project>/.agents/skills/{web,backend,cloud-ops}`, `ADD <project>/tracker.md`, `ADD <project>/state.md`
> - **Always-on rule budget:** ~4,200 / 20,000 tokens (OK)
> - **Rollback:** `restore.json` written before any file changes.
>
> **Question 4 of 4 (Approval Gate — D121):** Shall I apply these exact changes and run the verification gate?

---

### Turn 5 — Owner approves; agent applies & verifies
> **User:** Yes, apply it.

> **Agent:** Applied and verified:
> - Backups written (`restore.json` saved).
> - `--check`: `24/24` items present and unchanged (exit `0`).
> - `guardrails-lean`: `52/52` unit tests + `5/5` mutation checks pass (exit `0`).
> - Saved persistent `## Harness profile` (future runs will only update deltas).
>
> **Upkeep cadence:** Once a month, say **"refresh my harness"** to re-check runtimes, skill budgets, and guardrail logs.
> **Try right now:** `/planner` to spec your next feature, or run your Playwright mobile+desktop E2E gate.
>
> **In plain English:** I diagnosed your machine, routed your agent to your React and Firebase stack, enabled Playwright browser checks, NotebookLM research discipline, and all four safety guardrails, and verified every installed file with automated checks.
