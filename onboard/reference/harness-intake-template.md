# KazaLabs Global Harness — Interactive Intake Form

Fill out this Markdown form in your editor, save it, and tell your agent:
**"Read this intake form, preview the setup plan, and wait for my approval before applying."**

---

## 1. Identity & Language
- **Preferred language:** `[ ] en`  `[ ] fr-CA` (everyday Québec French for guides; professional technical French for engineer docs)
- **Ecosystems you use:** `[ ] Claude Code (CLI/Desktop)`  `[ ] Google Antigravity (IDE)`  `[ ] Both`

## 2. Integration Depth Hierarchy (Pick One)
- `[ ] L0` — Core working contract + evidence gate + D119/D121 HITL plan gate only
- `[ ] L1` — L0 + Skill library & automatic Stack-to-Framework router
- `[ ] L2` — L1 + **Playwright** E2E (`390x844` mobile + desktop) & `@axe-core/playwright` WCAG 2.1 AA verification
- `[ ] L3` — L2 + **NotebookLM** research-first workflow & `harness-and-harden` ADR trail
- `[ ] L4` — L3 + `guardrails-lean` 4-gate hooks (Claude Code) + Antigravity parity rules + `~/.brain` monitors

## 3. Primary Stack & Deployment Habits (Check All That Apply)
- **Frontend:** `[ ] React + Vite + Tailwind`  `[ ] Next.js`  `[ ] Mobile (Swift/RN/Flutter)`  `[ ] None / Advisory only`
- **Backend / Cloud:** `[ ] Firebase`  `[ ] Google Cloud (Cloud Run/BigQuery)`  `[ ] Cloudflare Workers`  `[ ] Python / FastAPI`  `[ ] Rust`
- **CI / Deploy:** `[ ] GitHub Actions`  `[ ] Google Cloud Build`  `[ ] Firebase Hosting`  `[ ] Vercel / Netlify`
- **Primary workspace path (for workspace-layered skills):** `<paste absolute folder path or leave blank for global-only>`

## 4. Skill Library & Layer Placement
Mark `G` (Global — every project), `W` (Workspace — one project), or leave blank to skip. (`essentials` is always `G`.)

| Domain | Choice (`G` / `W` / blank) | What It Covers |
| :--- | :---: | :--- |
| `essentials` | `G` | Plan, grill, handoff, writing, harness workflow (always global) |
| `business` | `[ ]` | Strategy, pricing, SEO, sales, product discovery |
| `web` | `[ ]` | Frontend UI, UX flows, a11y, Playwright visual checks, 3D/motion |
| `software` | `[ ]` | Debugging, code review, TDD, architecture, multi-agent orchestration |
| `backend` | `[ ]` | Node/TS, Python, JVM/.NET/Go, Rust, databases, billing |
| `data-ai` | `[ ]` | Data pipelines, ML engineering, AI agent & prompt design |
| `mobile` | `[ ]` | iOS/macOS Swift, React Native, Flutter, Android |
| `cloud-ops` | `[ ]` | Cloud infra, CI/CD, observability, pre-deployment review |
| `security-legal` | `[ ]` | Threat modeling, GDPR/contract drafts (not legal advice; excludes QC Law 25) |
| `platforms` | `[ ]` | Odoo, Shopify, WordPress, Salesforce, HubSpot, Zapier/n8n |
| `web3` | `[ ]` | Solidity, smart contracts & audit prep |
| `french` | `[ ]` | Everyday Québec French (`fr-CA`, casual register) |

- **Full library mode?** `[ ] No — keep curated split above (recommended for token budget)`  `[ ] Yes — install full library with on-demand search router`

## 5. Research, Browser & Optional Connectors
- **NotebookLM research-first rule:** `[ ] Enable (start online research in NotebookLM)`  `[ ] Skip`
- **Playwright E2E + axe-core rule:** `[ ] Enable`  `[ ] Skip`
- **Optional MCPs (Secret Manager / local apps only — zero raw tokens on disk):** `[ ] GitHub`  `[ ] Brevo`  `[ ] ArtCraft`  `[ ] None`

## 6. Owner Approval (D119 / D121)
- `[ ]` Show me the exact file list, token estimate, and rollback command before changing any file on my machine.
