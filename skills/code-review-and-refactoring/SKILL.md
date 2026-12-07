---
name: code-review-and-refactoring
description: "Review a diff, branch or PR against the repo's standards and its spec; audit AI-generated or prototype code before production; respond to review feedback; simplify or refactor code without changing behaviour; inventory and prioritise technical debt. Use when the user says review, audit, check this PR, clean up, simplify, refactor, tech debt, or pastes reviewer comments. Do not use for chasing a known bug (debug-and-diagnose), security pentesting or threat modelling (application-security), writing tests, or end-user prose."
kind: domain-merged
purpose: review-and-refactor
stack: agnostic
license: CC-BY-4.0 AND MIT
source: curated-consolidation
merged_from_count: 8
---

# Code Review and Refactoring

One discipline for judging code and improving it safely: pin the scope, read the local rules, review along separate axes, report grounded findings with a severity, then change only what is behaviour-preserving and verified. Merged from eight review, audit and refactoring skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Reviewing a diff, branch, PR or work-in-progress against documented standards and the originating issue or spec.
- Auditing code that was generated quickly or by an AI tool, or a prototype that must go to production.
- Receiving review comments (from the user, a colleague or a bot) and deciding what to implement.
- Simplifying, cleaning up or refactoring code where behaviour must stay the same.
- Inventorying technical debt and ordering what to pay down first.

**Do not use when:**
- There is a concrete failure to explain: use `debug-and-diagnose`.
- The task is offensive security, threat modelling or a compliance audit: use the application-security or compliance domains. This skill flags obvious security smells only.
- The task is generating documentation from code (API references, wikis, READMEs): the reference skills `documentation`, `docs-architect` and `api-documentation-generator` cover it (see `REFERENCES.md`).
- A large multi-package migration or framework upgrade: start from `orchestrate-batch-refactor` or `framework-migration-code-migrate` (references).

## Core Principles & Behavioural Rules

1. **Pin the scope before judging.** Name the exact diff or files under review. A bad ref or an empty diff fails at the start, not halfway through.
2. **Local rules beat generic rules.** Read `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `CODING_STANDARDS.md` and style docs for the touched area first. A documented repo standard overrides any smell or heuristic here, and anything a linter or formatter already enforces is skipped.
3. **Ground every finding.** Each finding names a location (file and line, or the nearest symbol), what is wrong, why it matters and the smallest fix. Do not report what you cannot substantiate from the code; mark a suspected issue that depends on unseen config as "unconfirmed: verify".
4. **Heuristics are prompts, not verdicts.** Code smells and size thresholds are labelled judgement calls ("possible Feature Envy"); only a breach of a documented standard or a demonstrable defect is a hard finding.
5. **Behaviour is sacred during refactoring.** Change how code works, never what it does, unless the user approves a behaviour change. Small slices, tests green after each.
6. **Feedback is a claim to verify, not an order.** Check a review comment against the codebase before implementing it; push back with technical reasons when it is wrong.
7. **No invented numbers.** No readiness scores, ROI, hours saved or percentages unless measured, with N and source stated (AGENTS.md EG-12).
8. **Do not manufacture work.** If the code is clean for the rubric, say so. Do not churn code to make it look different, and do not stage, commit or push as part of a review.

## Standard Workflow

**Step 1: Pin scope and mode.** Use the user's named files or ref first; otherwise the smallest correct diff (`git diff` for unstaged, `git diff --cached` for staged, both if mixed, `git diff <ref>...HEAD` for a branch, three-dot so it compares against the merge-base). Run `git rev-parse <ref>` and confirm the diff is non-empty. Choose the mode from the request: **review-only** for review, audit or check; **safe-fixes** for simplify, clean up or refactor; **fix-and-validate** when the user also wants the result proven.
*Exit:* one diff command, its commit list, and a named mode.

**Step 2: Gather the yardsticks.** Standards: every file in the repo that documents how code should be written, plus the smell baseline (Step 3). Spec: issue references in commit messages, a path the user gave, or a matching file under `docs/` or `specs/`; if none, ask once, and if there is none, the Spec axis reports "no spec available".
*Exit:* a list of standards sources and a spec source or a recorded absence.

**Step 3: Review along separate axes.** Keep each axis in its own pass (a separate sub-agent with fresh context when the scope is large and the session allows it; otherwise sequential passes). Do not let one axis mask another.
- **Standards:** documented-rule breaches (cite file and rule) and baseline smells: Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest. Add design checks: dependencies point inward (business rules do not import UI, framework or DB details), SOLID where it applies to the touched code, and rigidity, fragility, opacity or needless repetition.
- **Spec:** requirements missing or partial; behaviour nobody asked for (scope creep); requirements that look implemented but wrong. Quote the spec line for each.
- **Correctness and robustness:** edge cases (empty, null, zero, malformed input), error handling that swallows failures, external calls without timeouts or error paths, queries in loops, unbounded loops or reads, shared state in async code, resource cleanup.
- **Simplification:** existing helpers the change re-implements, redundant or derived state, parameter sprawl, stringly-typed values where a typed contract exists, dead code and indirection without value, and the opposite failure: clever compaction or merged concerns that hurt readability.
- **Security smells (flag, do not audit):** hardcoded secrets, string-built SQL or shell commands, `eval`-style execution, unsafe deserialisation, missing authorisation on sensitive operations, insecure defaults. Hand anything beyond a smell to the application-security domain.
- **Hallucinated code (AI-generated input):** imports not in the declared dependencies, calls to APIs or fields that do not exist in the pinned library version, comments that contradict the code, conditionals that are always true or false.
*Exit:* each axis has a findings list or an explicit "none identified" or "not applicable: reason".

**Step 4: Report.** Normalise findings to: location, axis, severity, problem, fix, confidence (high, medium, low). Severity: **Critical** (data loss, security breach, outage likely), **High** (bug or instability under realistic conditions), **Medium** (maintainability cost), **Low** (minor). Critical and High block a merge. Group repeats of one pattern into one finding with example locations. Report each axis under its own heading (no cross-axis reranking); end with the count and worst issue per axis. For an audit, add a verdict (deployable as-is, needs fixes, needs major rework) and up to five ordered fixes with effort S, M or L, each tied to a finding.
*Exit:* a report a reader can act on without re-reading the diff.

**Step 5: Fix (safe-fixes and fix-and-validate only).** Discard weak, duplicate or instruction-conflicting findings first. Apply only high-confidence, behaviour-preserving changes: reuse an existing helper, remove redundant state or dead code, flatten control flow, narrow over-broad operations, rename unclear locals in a contained scope. Skip refactors that need product or architecture judgement and list them instead. Keep edits inside the reviewed files unless a small adjacent change is needed.
*Exit:* every applied change maps to a finding; every skipped one has a reason.

**Step 6: Validate and summarise.** Run the smallest gate that proves the touched scope: targeted tests, typecheck or compile, or the project's lint if that is its real gate. Report what was reviewed, what was fixed, what was left alone and why, and the exact commands run with their result. If validation was skipped at the user's request, say so.
*Exit:* the named gate ran and its result is in the report, or the skip is stated.

## Situational Patterns

| Situation | Approach | Notes |
|---|---|---|
| Reviewing a PR or branch | Steps 1 to 4, review-only, Standards and Spec as separate axes | Reply to inline comments in their thread, not as a top-level comment |
| AI-generated or "vibe-coded" code headed to production | Step 3 with all axes; scan first for crash, data-loss and secret patterns, then structure | Calibrate depth: a snippet gets correctness and security only; a multi-file system gets every axis |
| Receiving review feedback | Read all items; restate unclear ones and ask before implementing any; verify each against the code; push back with evidence where wrong; then fix blocking, then simple, then complex, testing each | No performative agreement or thanks: state the fix ("Fixed: X in Y"). If a reviewer asks to "implement properly", grep for callers first; if nothing calls it, propose removal (YAGNI) |
| Feedback conflicts with an earlier decision by the user | Stop and ask the user before acting | Applies to architecture and scope, not to plain defects |
| Simplify or clean up a diff | Step 5 safe-fixes on the diff only | Prefer readable, explicit code over compact code |
| Refactoring a tangled module | Write characterisation tests if none cover it; one smell at a time; extract, rename or invert one dependency per step; tests green after each | Introduce a design pattern only for a real duplication or a second reason to change, never to look "enterprise" |
| Technical-debt inventory | Classify: code (duplication, complexity, structure), architecture (boundaries, abstractions), technology (outdated or deprecated dependencies), testing (gaps, flaky or slow tests), documentation, infrastructure (manual deploys, no rollback, no monitoring) | Rank by risk (Critical to Low) and value against effort; quick wins first. Cost figures only from measured data |
| Preventing new debt, or replacing a legacy path | Turn agreed limits into lint and CI gates; put a facade or flag in front of old and new paths and migrate callers | Thresholds are the team's choice, recorded in the repo |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How to run the review passes | `code-review`: always two parallel sub-agents, one per axis | `simplify-code`: four role sub-agents only when the scope is large; review a tiny diff locally | Separate axes always; use sub-agents only when the scope is large and the session permits them, otherwise run each axis as its own sequential pass | Separation is what stops one axis masking another; sub-agents are a means, and many sessions cannot spawn them |
| Merging findings into one list | `code-review`: never merge or rerank across axes | `simplify-code`, `vibe-code-auditor`: normalise into one list and lead with the most critical | Normalise the fields, rank within each axis, report axes separately, and name the worst issue per axis | A single ranking lets a strong Standards pass hide a Spec failure, which is the defect the axes exist to catch |
| Severity scale | `code-review-excellence`: blocking, important, minor | `vibe-code-auditor`: Critical, High, Medium, Low | Use Critical, High, Medium, Low and treat Critical and High as blocking | Four levels separate outage risk from ordinary bugs; the blocking flag keeps the merge decision explicit |
| Production readiness score | `vibe-code-auditor`: a 0 to 100 score from fixed point deductions per issue | `code-review`: counts per axis and the worst issue, no score | No numeric score; give a three-way verdict tied to the findings | The point weights are unmeasured, so the score is invented precision (EG-12) |
| Size and complexity thresholds | `code-refactoring-tech-debt`, `vibe-code-auditor`: fixed limits on complexity, function and file length, nesting and parameter count | `code-review`: smells are judgement calls and the repo standard overrides | Use limits only as prompts to look; the repo's configured lint limits decide hard findings | The members' numbers differ from each other and from most repos, so none is a universal rule |
| Costing technical debt | `code-refactoring-tech-debt`: hours times rate, ROI percentages and debt-score projections | `vibe-code-auditor`: effort S, M or L and a named impact | Effort S, M or L with the failure it prevents; money or time figures only from measured data with N | The member's figures are illustrative, not measured |
| How much to change in one go | `production-code-audit` (reference only): scan everything and transform it without asking | `code-refactoring-refactor-clean`, `simplify-code`: small reviewable slices, behaviour-preserving, ask before large rewrites | Small slices; ask before any rewrite, behaviour change or cross-module restructuring | Unrequested sweeping changes are unreviewable and break the behaviour-preservation rule |
| Trusting review comments | `receiving-code-review`: the user's feedback is trusted after it is understood; external feedback is verified first | `code-review-excellence`: every review is a collaborative exchange of suggestions | Verify every comment against the code, whoever wrote it; implement the user's decisions once understood, and ask when a comment conflicts with them | Bots and reviewers often lack context; the user owns the decisions |

Removed while merging: `code-refactoring-tech-debt`'s example dollar costs, ROI percentages, debt-trend projections, coverage and success-metric targets and its fixed sprint-capacity share; `vibe-code-auditor`'s point-deduction scoring, its "first 60 seconds" quick scan and its assumed default user scale; `code-review`'s pointer to a setup command from another library; `receiving-code-review`'s code phrase for discomfort; the phase timings in `code-review-excellence`'s playbook.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Two-axis review procedure and the sub-agent briefs | `skills/4. Development/Tools/code-review/SKILL.md` | manual |
| Review mindset, feedback phrasing, language-specific checks | `skills/5. General/Other/code-review-excellence/resources/implementation-playbook.md` | manual |
| Refactoring patterns, SOLID before and after, decision frameworks | `skills/1. Architecture/Patterns/code-refactoring-refactor-clean/resources/implementation-playbook.md` | manual |
| Full smell and heuristic lists (Clean Code, Clean Architecture) | `skills/1. Architecture/Patterns/uncle-bob-craft/reference.md` | manual |
| Dependency Rule, layers and boundaries | `skills/1. Architecture/Patterns/uncle-bob-craft/references/clean-architecture.md` | manual |
| When a design pattern is justified, and misuse signs | `skills/1. Architecture/Patterns/uncle-bob-craft/references/design-patterns.md` | manual |
| Copy-paste review checklist | `skills/1. Architecture/Patterns/uncle-bob-craft/examples/code-review-checklist.md` | template |
| Audit report layout and per-dimension quick checks | `skills/3. Data-AI/LLM-NLP/vibe-code-auditor/SKILL.md` | template |
| Large refactors split into dependency-aware work packets | `skills/5. General/Other/orchestrate-batch-refactor/SKILL.md` | manual |
| Finding deep-module opportunities in an existing codebase | `skills/1. Architecture/Analysis/improve-codebase-architecture/SKILL.md` | manual |

All other skills assigned to this domain, including documentation generators, are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose copyright and permission notices are in `NOTICE.md` in this folder.

| Skill | Repo Path | Licence | Attribution | Role |
|---|---|---|---|---|
| `code-review` | `skills/4. Development/Tools/code-review` | MIT | Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
| `simplify-code` | `skills/7. Security/Other/simplify-code` | MIT | Dimillian/Skills (MIT) | merged |
| `vibe-code-auditor` | `skills/3. Data-AI/LLM-NLP/vibe-code-auditor` | CC BY 4.0 | kazaxlabs/curated-skills | merged |
| `code-review-excellence` | `skills/5. General/Other/code-review-excellence` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `receiving-code-review` | `skills/5. General/Other/receiving-code-review` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `code-refactoring-refactor-clean` | `skills/1. Architecture/Patterns/code-refactoring-refactor-clean` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `code-refactoring-tech-debt` | `skills/5. General/Other/code-refactoring-tech-debt` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `uncle-bob-craft` | `skills/1. Architecture/Patterns/uncle-bob-craft` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `codebase-cleanup-refactor-clean` | `skills/1. Architecture/Patterns/codebase-cleanup-refactor-clean` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | deduplicated into `code-refactoring-refactor-clean` (same playbook, reworded bullets) |
