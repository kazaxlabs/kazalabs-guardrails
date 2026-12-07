---
name: product-discovery-and-planning
description: "Use this skill whenever the user wants to brainstorm what to build, brings a raw product idea, asks to add or design an ambiguous or underspecified feature (e.g. 'add a dashboard' or 'add notifications' without exact specs), wants a plan or architecture stress-tested ('grill me'), or has confirmed requirements or decisions to turn into a PRD, engineering spec, or vertical buildable tickets/issues. Load it before answering, clarifying, or proposing solutions—even when the user phrases the ask as 'add X' or 'build Y', or when the decisions are already settled: it supplies the discovery workflow (triage, decision-frontier clarifying questions with defaults, understanding lock, trade-off comparison, PRD/spec templates, and vertical issue slicing). Do not use when every requirement is already exact and concrete enough to code directly without guessing, or for market sizing, unit economics/pricing, code review, debugging, or agent subagent/handoff orchestration."
kind: domain-merged
purpose: plan-and-discover
stack: agnostic
license: "CC-BY-4.0 AND MIT"
source: curated-consolidation
merged_from_count: 7
---

# Product Discovery and Planning

One path from a fuzzy ask to approved work: read what exists, ask only the questions whose answers change what gets built, lock a shared understanding, compare approaches, write it down, and slice it into tickets that each deliver something end to end. Merged from seven discovery and planning skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- A user brings a raw idea or problem and wants to know what to build.
- A request has several plausible readings, or "done" is undefined, and building now would mean guessing.
- A plan, design or decision needs stress-testing before work starts ("grill me").
- The conversation already holds the decisions and the user wants a PRD, spec or tickets from it.
- A high-impact design needs a structured review before implementation.

**Do not use when:**
- The request is clear and a safe default exists for every open detail: just do the work.
- The question is market size, unit economics, pricing or competitive strategy (business-strategy-and-analysis).
- The task is executing an approved plan, reviewing code, or debugging.
- A single fact is missing that a quick read of the files would answer: read it.

## Core Principles & Behavioural Rules

1. **Read before asking.** Review the project files, docs, prior decisions and ADRs first. Finding facts is your job; never ask the user for something you can look up. Decisions are the user's.
2. **Ask only questions whose answer changes what gets built.** Lead with the ones that eliminate whole branches. Generic questions ("any other requirements?") are not allowed.
3. **Every question carries a recommended answer,** phrased so "yes" accepts it, with multiple-choice options where possible and a fast path such as "reply `defaults`".
4. **No design before an understanding lock.** Summarise what is being built, why, for whom, constraints, explicit non-goals, assumptions and open questions, and get it confirmed or corrected.
5. **Non-goals and non-functional needs are mandatory.** State or propose, as marked assumptions: scale, performance, security and privacy, reliability, and who maintains it.
6. **Compare before committing.** Offer two or three viable approaches with trade-offs (complexity, risk, extensibility, maintenance), lead with a recommendation, and cut anything not needed now (YAGNI).
7. **Log decisions as you go:** what was decided, alternatives considered, objections raised, and why.
8. **Mark what is unsourced.** Research claims carry a source and date; anything else is tagged `[assumption]`. No invented market figures, estimates or success rates.
9. **Nothing outward-facing without approval.** Draft PRDs and tickets locally; publish to a tracker only after the user approves the content.
10. **Do not build while planning.** No code or behaviour changes until the plan's exit check passes; read-only discovery is always allowed.

## Standard Workflow

Pick the entry point that fits: a raw idea starts at Step 1; a feature in an existing codebase starts at Step 2; "write it up" with decisions already made starts at Step 5; "break it down" starts at Step 6.

**Step 1: Triage.** Classify the idea in one stated line on two axes: size (weekend utility; product MVP; marketplace, B2B or regulated) and the user's sophistication (non-technical; has shipped before; founder or senior PM). Size sets how deep research and the PRD go; sophistication sets vocabulary (define every framework for a non-technical user).
*Exit:* the one-line classification is stated.

**Step 2: Clarify.** Do read-only discovery first. Then map the open decisions as a tree: each decision has prerequisites. The frontier is every decision whose prerequisites are settled. Ask the must-have frontier questions in one numbered round, each with your recommended answer; questions that depend on an unanswered one wait for a later round. Cover purpose, users, scope in and out, definition of done (acceptance criteria, examples, edge cases), constraints, environment, and reversibility (migration, rollout, rollback). Recompute the frontier after each round.
*Exit:* depends on the mode (see Conflicts & Rulings, row 2): for an ambiguous task, the blocking questions are answered or assumptions are stated; for a design or "grill me" session, the frontier is empty.

**Step 3: Lock understanding.** Write the summary (what, why, who, constraints, non-goals), the assumption list and remaining open questions, and ask the user to confirm or correct.
*Exit:* explicit confirmation, or in a non-interactive session a written assumption flagged for review.

**Step 4: Research and design.** For a new product, research problem validation, the jobs users hire it for, competitors and substitutes, distribution for the first users, and risks; cite every source with a date and tag the rest `[assumption]`. Hand market sizing to the business-strategy domain. Then present two or three approaches with trade-offs and a recommendation. Present the chosen design in short sections (architecture, components, data flow, error handling, edge cases, testing), checking after each.
*Exit:* one approach explicitly accepted, risks acknowledged, decision log current.

**Step 5: Write the PRD or spec.** Use the template that fits (Situational Patterns). Every version includes a falsifiable problem statement from the user's view, the solution from the user's view, numbered user stories ("As a <actor>, I want <feature>, so that <benefit>") covering every actor and path, non-goals, and how success is measured (leading and lagging signals). Engineering specs add implementation decisions (modules and their interfaces, schema changes, API contracts) and testing decisions (the highest existing seam to test at, external behaviour only, prior art). No file paths or code, except a prototype snippet that pins a decision (state machine, schema, type shape), marked as such.
*Exit:* the user approves the document.

**Step 6: Slice into tickets.** Prefactor first if it makes the change easy. Cut tracer-bullet vertical slices: each one a thin, complete path through every layer (schema, API, UI, tests), demoable on its own and small enough for one fresh agent context. Give each slice its blocking edges, and mark it AFK (can be done and merged without a human) or HITL (needs a decision or review); prefer AFK. For a wide mechanical refactor, use expand, migrate in batches, contract, each its own ticket. Present the list (title, type, blocked by, what it delivers, stories covered) and ask about granularity, edges and the AFK/HITL split.
*Exit:* the user approves the breakdown.

**Step 7: Publish and hand off.** With approval, write one file per ticket locally (numbered in dependency order) or create issues on the configured tracker, blockers first so edges reference real identifiers. Never close or modify a parent issue. For a new product, also write the phased plan: MVP, v1 and target phases, each with metrics, kill criteria tied to research findings, and the next three to five actions.
*Exit:* every ticket exists with acceptance criteria and blocking edges, and the user knows where.

## Situational Patterns

| Situation | Do this | Notes |
|---|---|---|
| Raw product idea from a founder or PM | Steps 1 to 7 producing `questions.md`, `research.md`, `PRD.md`, `plan.md` | Refuse to write the PRD before research, or the plan before the PRD is stable |
| Feature in an existing codebase | Steps 2, 3, 4, then an engineering spec | Use the project's glossary and respect its ADRs |
| Decisions already made in the conversation | Synthesise the PRD or spec directly; confirm module or seam choices only | Do not re-interview |
| Ambiguous small task (email, doc, change) | One short round of blocking questions with defaults, then proceed | Restate the requirement in 1 to 3 sentences before starting |
| "Grill me" or stress-test a plan | Frontier rounds until every branch is visited | Do not act until the user confirms shared understanding |
| Grilling that should also produce docs | Grill, and record terms and decisions as a glossary and ADRs | See `grill-with-docs` and `domain-modeling` in the Reference Layer |
| High-impact or high-risk design | Run a role-based review: skeptic ("assume it fails in production: why?"), constraint guardian (performance, scale, security, cost), user advocate (load, clarity, error paths), then an arbiter who accepts or rejects each objection with a reason | A review, not a gate; report APPROVED, REVISE or REJECT |
| A decision someone else must answer | Turn it into a questionnaire | See `to-questionnaire` |
| A design question code can answer faster | Build a throwaway prototype | See `prototype` |
| Prioritising a backlog | Score with RICE or a similar model, then check against strategy | See `product-manager-toolkit` |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How many questions per turn | `brainstorming`: one question per message | `grilling`: ask the whole frontier in one numbered round; `ask-questions-if-underspecified`: 1 to 5 in the first pass | Ask the must-have frontier in one numbered round, blocking questions first, each with a recommended answer; keep the round short enough to answer in one reply | One-at-a-time costs a round trip per answer; dependent questions are already held back by the frontier rule, which keeps brainstorming's protection against guessing |
| When to stop asking | `ask-questions-if-underspecified`: ask only the must-have questions, then restate the requirement and start | `grilling`: continue until the frontier is empty; `brainstorming`: until the understanding lock is confirmed | For an ambiguous task, stop once the must-have questions are answered and state any remaining assumptions; run to an empty frontier for design and "grill me" sessions | A task request needs a good first draft; a design session exists to leave nothing silently assumed |
| Interview or synthesise | `to-prd`: do not interview, synthesise what is known | `idea-os`: write questions, then stop and wait for answers before research | Synthesise when the conversation already holds the decisions; otherwise clarify first | Re-asking settled decisions wastes the user's time; writing a PRD over open decisions launders guesses into requirements |
| Acting before answers arrive | `ask-questions-if-underspecified`: run no commands until must-have answers arrive, apart from low-risk discovery | `grilling`: look facts up in parallel (a sub-agent) while the user answers | Read-only discovery is allowed at any time and should run alongside questions; edits and commitments wait | Reading commits to nothing; waiting to read only delays questions the files could have answered |
| Proceeding without confirmation | `brainstorming`: do not proceed to design until explicit confirmation | `ask-questions-if-underspecified`: if the user says to proceed without answers, list the assumptions and go ahead once they are confirmed or corrected | Interactive: wait for confirmation of the understanding lock, or for the user to accept a listed set of assumptions. Non-interactive: proceed under a written assumption and flag it (AGENTS.md section 4) | Blocking forever in a headless run helps no one; silently assuming in an interactive one is the failure this domain prevents |
| Is a multi-agent review a gate | `multi-agent-brainstorming`, `brainstorming`: high-impact designs must pass the simulated reviewer roles before implementation | AGENTS.md section 3: one model reviewing its own work is one opinion, however many roles it plays | Run the reviewer roles as a structured review and label it a review; for high-impact designs also get a human or external check before calling it approved | Roles find gaps but do not verify; only a check the agent did not author is a gate |
| How many user stories | `to-prd`: an extremely extensive list | `brainstorming`: YAGNI, no speculative features | Cover every actor and path in scope, and none outside it | Missing stories hide requirements; speculative ones become scope creep |
| Publishing | `to-prd`, `to-tickets`: publish straight to the tracker with the `ready-for-agent` label | AGENTS.md section 5: confirm before outward-facing actions | Draft locally, get approval of the content, then publish | Creating remote issues is outward-facing and harder to undo than a local file |

Removed while merging: `idea-os`' fixed research minimums (search and fetch counts) and its pointers to `idea-refine` and `product-management`, which are not in this library; `to-prd` and `to-tickets`' instruction to run `/setup-matt-pocock-skills` before use (the skill exists as a reference, but a setup command is not required to draft locally).

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| PRD templates (several formats) | `skills/2. Business/Operations/product-manager-toolkit/references/prd_templates.md` | manual |
| RICE prioritisation script (read before running) | `skills/2. Business/Operations/product-manager-toolkit/scripts/rice_prioritizer.py` | script |
| Interview transcript analyser (read before running) | `skills/2. Business/Operations/product-manager-toolkit/scripts/customer_interview_analyzer.py` | script |
| Throwaway logic prototype | `skills/4. Development/Tools/prototype/LOGIC.md` | manual |
| Throwaway UI prototype | `skills/4. Development/Tools/prototype/UI.md` | manual |
| Glossary and ADRs during grilling | `skills/1. Architecture/Analysis/domain-modeling/SKILL.md` | manual |
| Tracker and label setup for publishing tickets | `skills/5. General/Learning/setup-matt-pocock-skills/SKILL.md` | manual |
| Trigger and no-trigger evals (idea pipeline) | `skills/6. Infrastructure/DevOps/idea-os/evals/trigger-raw-idea/prompt.md` | eval |
| Trigger and no-trigger evals (design review) | `skills/9. Workflow/Git/multi-agent-brainstorming/evals/trigger-deposit-design-review/prompt.md` | eval |
| Every other skill in this domain | `skills/0. Domains/agnostic/product-discovery-and-planning/REFERENCES.md` | index |

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose copyright and permission notices are in `NOTICE.md` in this folder. Reference skills are listed in `REFERENCES.md`.

| Skill | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `idea-os` | `skills/6. Infrastructure/DevOps/idea-os` | community; Slashworks-biz/idea-os | MIT, Copyright (c) 2026 Slashworks | merged |
| `brainstorming` | `skills/1. Architecture/Patterns/brainstorming` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `multi-agent-brainstorming` | `skills/9. Workflow/Git/multi-agent-brainstorming` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `grilling` | `skills/9. Workflow/Project Mgmt/grilling` | (none); mattpocock/skills at 4ae2317 | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
| `ask-questions-if-underspecified` | `skills/5. General/Other/ask-questions-if-underspecified` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `to-prd` | `skills/9. Workflow/Project Mgmt/to-prd` | (none) | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills (ledger corrected 2026-11-30; text in NOTICE.md) | merged |
| `to-tickets` | `skills/9. Workflow/Project Mgmt/to-tickets` | (none); mattpocock/skills at 4ae2317 | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
| `grill-me` | `skills/9. Workflow/Project Mgmt/grill-me` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | deduplicated into `grilling` (it only invokes grilling) |
| `to-spec` | `skills/9. Workflow/Project Mgmt/to-spec` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | deduplicated into `to-prd` (same template; its test-seam step is merged into Step 5) |
| `to-issues` | `skills/9. Workflow/Project Mgmt/to-issues` | (none) | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills (ledger corrected 2026-11-30; text in NOTICE.md) | deduplicated into `to-tickets` (earlier version; its AFK/HITL marking is merged into Step 6) |
