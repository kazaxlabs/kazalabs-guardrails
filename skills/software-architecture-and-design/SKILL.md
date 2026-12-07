---
name: software-architecture-and-design
description: "Design or review a system's architecture and record why: gather drivers and constraints, decide whether Domain-Driven Design is worth it, draw subdomains and bounded contexts, map integrations between contexts, model aggregates and value objects, choose patterns (modular monolith, microservices, event-driven, CQRS, sagas) against simpler alternatives, keep a glossary, and write ADRs. Use when the user asks to design a system, split a monolith, define service or context boundaries, review an architecture or design change, pick an architectural pattern, or write or update an ADR. Do not use for stack-specific build work, a single-module code review, database schema tuning, cloud infrastructure, or agent and LLM design."
kind: domain-merged
purpose: architect-and-model
stack: agnostic
license: CC-BY-4.0 AND MIT
source: curated-consolidation
merged_from_count: 8
---

# Software Architecture

One loop for architecture work: learn the drivers, choose the simplest shape that meets them, draw boundaries around language and consistency, define the contracts between them, and record the decisions a future reader would otherwise reverse. Merged from eight architecture and DDD skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- A new system or a major change needs an architecture.
- A monolith is being split, or service and context boundaries are unclear or colliding.
- Two contexts must integrate and their models must not leak into each other.
- Domain rules must become aggregates, value objects and domain events.
- A pattern is being chosen (microservices, event-driven, CQRS, event sourcing, sagas, hexagonal) and the trade-off must be argued.
- An existing design or design change needs an architecture review.
- A decision should be recorded as an ADR, or project terminology needs a glossary.

**Do not use when:**
- The work is building in one stack (frontend, Node, Python, JVM, Rust, mobile): use that stack's domain.
- The review is of a local change with no architectural impact: code review.
- The question is schemas, SQL or database tuning (data-modeling-and-databases), cloud resources and IaC (cloud-infrastructure), or agent and RAG design (ai-agent-and-llm-design).
- Detailed implementation of an evented pattern is needed: CQRS, event store, saga, projection and C4 manuals are in `REFERENCES.md`.

## Core Principles & Behavioural Rules

1. **Requirements drive architecture.** No pattern before the drivers (scale, team, timeline, domain complexity, constraints) are known or explicitly assumed.
2. **Start simple; add complexity only when a named problem needs it.** Before any pattern, answer: what specific problem does it solve, is there a simpler alternative, can it wait? Removing complexity later costs more than adding it.
3. **Every decision has a trade-off analysis.** List the options with what each costs, choose, and state what is given up.
4. **Boundaries follow language and consistency.** A bounded context is where a term means one thing and its invariants are enforced; draw it around ownership and consistency, not around tables or technical layers.
5. **Invariants first.** Design each aggregate around the rules that must hold in one transaction; keep behaviour in domain objects, not controllers.
6. **Check claims against the code.** When the user says how the system works, verify it in the code and surface any contradiction.
7. **One word per concept.** Challenge overloaded or conflicting terms immediately and record the resolved term.
8. **No invented thresholds.** Do not use headcounts, user counts or percentages as pattern triggers unless the user supplied them or they were measured.
9. **The agent proposes, people accept.** Draft ADRs as `proposed`; acceptance follows the team's review process.

## Standard Workflow

Each step ends only when its exit check is met. Skip a step only with a stated reason.

**Step 1: Gather context.** Read what exists first: code, docs, existing ADRs, glossary, deployment shape. Then ask only what the artifacts cannot answer: scale and data volume, team size and skills, timeline (prototype or long-lived), domain (CRUD-heavy or rule-heavy, real-time, compliance), constraints (budget, legacy integrations, stack preferences). Record unanswered drivers as written assumptions.
*Exit:* a short drivers-and-constraints list, each item marked known or assumed.

**Step 2: Decide how much modelling the domain needs.** Full DDD is worth it only when at least two hold: business rules are complex or change fast; several teams collide in one model; integration contracts are unstable; auditability and explicit invariants are critical. With no domain expert or proxy available, stay with partial DDD (rich entities, clear boundaries). Simple CRUD gets transaction scripts or an ORM directly.
*Exit:* a stated level (none, partial, full) with the signals that justify it.

**Step 3: Strategic design (partial or full DDD).** Classify capabilities as core, supporting or generic subdomains. Define bounded contexts around consistency and ownership, with each context's responsibility, upstream dependencies and downstream consumers. Start the glossary: canonical terms, one-line definitions, terms to avoid.
*Exit:* a subdomain table, a context catalog, and a glossary with at least the contested terms resolved.

**Step 4: Map the contexts.** For each pair of integrating contexts, state the dependency direction and choose a relationship: partnership, shared kernel, customer-supplier, conformist, anti-corruption layer, open host service, published language. Name the contract owner, whether translation is needed, failure and fallback behaviour, and the versioning policy.
*Exit:* a relationship map covering every pair, a contract-ownership matrix, and the coupling risks with mitigations.

**Step 5: Choose the architectural shape and patterns.** Walk the main concern: data-access complexity (repository only if the data source or testing needs it), business-rule complexity (domain model vs transaction script), independent scaling or deployment (microservices only with clear boundaries, genuinely different scaling or release needs, and teams to own each service; otherwise a modular monolith), real-time needs (event-driven only if eventual consistency is acceptable). For each choice, name the simpler alternative and why it was rejected.
*Exit:* every pattern chosen has a named problem, a rejected simpler alternative, and a revisit trigger.

**Step 6: Tactical design (where the domain warrants it).** Aggregates: one root per transaction boundary, invariants enforced in its methods, no synchronous consistency across aggregates. Value objects: immutable, validated at construction, equal by value. Repositories: load and save aggregate roots only; keep ORM entities out of the domain. Domain events: past-tense names, minimal stable payloads, versioned before breaking changes.
*Exit:* an aggregate list with invariants, value objects, domain events, and repository contracts with transaction boundaries.

**Step 7: Record decisions.** Offer an ADR only when all three hold: hard to reverse, surprising without context, and the result of a real trade-off. Write it in the repo's existing format and folder; otherwise `docs/adr/NNNN-slug.md` (next number after the highest existing), starting with one paragraph of context, decision and reason; add status, drivers, options and consequences only when they add value. Never edit an accepted ADR's decision; supersede it with a new one and update the old status. Update the glossary inline as terms resolve; keep implementation detail out of it.
*Exit:* each qualifying decision has an ADR marked `proposed` or the team's equivalent, and the glossary matches the terms used.

**Step 8: Validate and report.** Check: requirements understood, constraints named, every decision has a trade-off, simpler alternatives considered, ADRs written for significant decisions, team skills match the chosen patterns. Report scope and assumptions, the stage reached (strategic, tactical, evented), artifacts produced, open risks and the next step.
*Exit:* the checklist passes or each failure is listed as an open risk.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Greenfield design | Steps 1, 2 and 5 first; strategic design only if Step 2 says so | Default shape: modular monolith with clear module boundaries; extract services when proven |
| Splitting a monolith | Strategic design, then context map; extract the context with the clearest boundary and owner first | Put an anti-corruption layer at the seam; see legacy modernisation in `REFERENCES.md` |
| Integrating with an external or legacy model | Anti-corruption layer in the receiving context | Translate into local language at the boundary, never in the domain core; add contract tests |
| Architecture review of a change | Gather context, rate impact high, medium or low, check pattern compliance, list violations and anti-patterns, recommend with trade-offs | Do not approve a high-risk change without a validation plan; document assumptions |
| Anemic model | Find the invariants, move behaviour into the aggregate, make validated concepts value objects | Controllers orchestrate; they do not decide |
| Read and write needs diverge | Consider CQRS only after a single model is shown to fail | Simpler alternative: one model with read-optimised queries |
| Event history must be the source of truth | Event sourcing with a schema versioning policy and projection rebuild plan | Simpler alternative: an append-only audit log |
| Long-running, multi-step business process | Saga with a compensation matrix | Simpler alternative: a single ACID transaction when one database owns the data |
| A term means different things to different people | Stop, name the conflict, propose a canonical term, record it | Use concrete edge-case scenarios to force the boundary |
| Revisiting a past decision | Read the ADR; reopen only with a new fact or a reached revisit trigger | Write a superseding ADR; do not rewrite history |
| API style choice | REST for resource CRUD, GraphQL for many clients with flexible queries, gRPC for internal service calls, WebSocket for real-time push | API-level detail is in `REFERENCES.md` |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| When to write an ADR | `architecture`: document every architectural decision with trade-offs; `architecture-decision-records`: write ADRs early, before implementation | `domain-modeling`: offer an ADR only when hard to reverse, surprising without context, and a real trade-off | Analyse every decision's trade-off in the design, but write an ADR only when all three conditions hold | ADRs for obvious or easily reversed choices bury the ones that matter; the trade-off analysis still happens |
| ADR length and format | `architecture-decision-records`: full MADR template with drivers, options, consequences, risks | `domain-modeling`: one paragraph; optional sections only when they add value | Follow the repo's existing template; without one, start with the paragraph and add sections when options were close or consequences are non-obvious | Format should fit the decision; mandatory sections produce filler |
| Where ADRs live | `architecture`: `docs/architecture/adr-001-<slug>.md` | `domain-modeling`, `architecture-decision-records`: `docs/adr/NNNN-<slug>.md` | Use the repo's existing folder; otherwise `docs/adr/NNNN-<slug>.md` | Two members agree on it, and it matches common ADR tooling |
| How to gather context | `architecture`: ask the user the question list first | `domain-modeling`: cross-reference statements with the code as you go | Read the code and docs first, then ask only what they cannot answer | Questions the code already answers waste the user's time and can be answered wrongly from memory |
| Whether to adopt full DDD | `domain-driven-design`: full DDD when at least two of four complexity signals hold | `architecture`: full DDD only when domain experts are on the team, else partial | Use the signals to decide whether DDD is worth it and expert access to decide how much; no expert or proxy means partial | The two checks answer different questions; together they stop DDD being applied to CRUD or without the knowledge it needs |
| When to choose microservices | `architecture`: only if boundaries are clear, scaling differs, and the team exceeds a fixed headcount | `architect-review`: microservices with proper service boundaries among the default modern patterns | Modular monolith by default; microservices only with clear boundaries, different scaling or release needs, and owners per service; no headcount trigger | The headcount was an unsourced threshold; the other conditions are what actually make services pay off |
| Who signs off an ADR | `architecture-decision-records`: review by senior engineers and affected teams before acceptance | `domain-modeling`: record decisions as they crystallise in the session | Record during the session as `proposed`; acceptance follows the team's process | Capturing early keeps the reason; acceptance is a human decision |

Removed while merging: `architecture`'s project classification thresholds (user counts, team sizes, timelines per class) and its fixed headcount trigger for microservices, both unsourced; `architecture-decision-records`' worked examples with illustrative user counts and week-by-week plans, and its "at least 2 senior engineers" review count; `architect-review`'s tool and vendor lists, which add no procedure; `@skill` routing links, replaced by `REFERENCES.md`.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Context questions before designing | `skills/1. Architecture/Decision Making/architecture/context-discovery.md` | manual |
| Pattern decision trees and anti-patterns | `skills/1. Architecture/Decision Making/architecture/pattern-selection.md` | manual |
| Pattern quick reference (when and when not) | `skills/1. Architecture/Decision Making/architecture/patterns-reference.md` | manual |
| Trade-off record template | `skills/1. Architecture/Decision Making/architecture/trade-off-analysis.md` | manual |
| Worked examples by project type | `skills/1. Architecture/Decision Making/architecture/examples.md` | manual |
| ADR templates (MADR, lightweight, Y-statement, deprecation, RFC) and adr-tools | `skills/1. Architecture/Decision Making/architecture-decision-records/SKILL.md` | manual |
| Minimal ADR format and what qualifies | `skills/1. Architecture/Analysis/domain-modeling/ADR-FORMAT.md` | manual |
| Glossary format | `skills/1. Architecture/Analysis/domain-modeling/GLOSSARY-FORMAT.md` | manual |
| DDD deliverables by stage | `skills/1. Architecture/Patterns/domain-driven-design/references/ddd-deliverables.md` | manual |
| Subdomain, context catalog and language templates | `skills/1. Architecture/Patterns/ddd-strategic-design/references/strategic-design-template.md` | manual |
| Context-map patterns and ACL checklist | `skills/1. Architecture/Patterns/ddd-context-mapping/references/context-map-patterns.md` | manual |
| Aggregate, value object, repository and event checklist | `skills/1. Architecture/Patterns/ddd-tactical-patterns/references/tactical-checklist.md` | manual |

Every other skill assigned to this domain (CQRS, event store, sagas, projections, C4, API design, legacy modernisation and more) is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from the MIT member, whose copyright and permission notice is in `NOTICE.md` in this folder.

| Member Slug | Repo Path | Licence | Attribution (from the ledger) | Role |
|---|---|---|---|---|
| `domain-driven-design` | `skills/1. Architecture/Patterns/domain-driven-design` | CC BY 4.0 | kazaxlabs/curated-skills | merged |
| `ddd-strategic-design` | `skills/1. Architecture/Patterns/ddd-strategic-design` | CC BY 4.0 | kazaxlabs/curated-skills | merged |
| `ddd-context-mapping` | `skills/1. Architecture/Patterns/ddd-context-mapping` | CC BY 4.0 | kazaxlabs/curated-skills | merged |
| `ddd-tactical-patterns` | `skills/1. Architecture/Patterns/ddd-tactical-patterns` | CC BY 4.0 | kazaxlabs/curated-skills | merged |
| `architecture` | `skills/1. Architecture/Decision Making/architecture` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `architecture-decision-records` | `skills/1. Architecture/Decision Making/architecture-decision-records` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `domain-modeling` | `skills/1. Architecture/Analysis/domain-modeling` | MIT | Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
| `architect-review` | `skills/1. Architecture/Patterns/architect-review` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
