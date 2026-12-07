---
name: agent-workflow-and-harness
description: "Use this skill whenever the user needs to plan, coordinate, verify or hand off multi-step agent work, or author agent-facing documents: creating a staged engineering delivery plan with verification gates, keeping plan/findings/progress state on disk across long or compacted sessions, splitting work across subagents or parallel agents, writing subagent briefs, verifying delegated work, writing a session handoff, or creating, editing or pruning a SKILL.md, AGENTS.md or CLAUDE.md. Load it before answering, even when the workflow or edit looks straightforward: it supplies the phase gates, disjoint write-set rules, brief and verification checklists, and skill-authoring rules. Do not use for product discovery, PRDs or roadmaps, building an MCP server, git worktree commands, human-facing README docs, or a single quick edit or factual question."
kind: domain-merged
purpose: coordinate-and-harness
stack: agnostic
license: CC-BY-4.0 AND MIT
source: curated-consolidation
merged_from_count: 8
---

# Agent Workflow and Harness

One way to run agent work that is bigger than one prompt: plan it in stages with named verdicts, keep its state on disk, split it into focused tasks, dispatch subagents, accept results only on evidence, and hand off cleanly. The same rules govern writing the skills and contract files agents load. Merged from eight skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- A multi-step engineering task ships something and needs a staged plan with gates.
- A session will run long enough that context may be compacted or lost.
- Two or more tasks could be delegated to subagents or run in parallel.
- Work must pass to another agent or a later session.
- A skill, `AGENTS.md`, `CLAUDE.md` or another agent-facing document is being created, edited or pruned.

**Do not use when:**
- The work is product discovery, requirements or a roadmap (product-discovery-and-planning domain).
- The task is a one-line fix or a pure question: the pipeline is overhead.
- The job is building an MCP server or a git hosting workflow: follow the reference layer (`mcp-builder`, `using-git-worktrees`, `git-guardrails-claude-code`) or REFERENCES.md.

## Core Principles & Behavioural Rules

1. **Every stage names its verdict before it starts.** A gate ends in an exit code, a linter result, a diff or an HTTP status. A step that cannot name its deciding command is a review; label it so and do not count it as proof.
2. **An agent's report is a claim; command output is evidence.** Mark a delegated task done only after checking the diff, the tests, the build and the scope yourself.
3. **Self-review is not a gate.** Several passes of the same model over its own work are one opinion repeated. Reviewer subagents are reviews too. The final check runs against something no agent in the run authored: a test suite run, a real fixture, an upstream response, a human.
4. **Tests you wrote over code you wrote encode intent.** Say so when reporting a pass count.
5. **Context is volatile; disk is durable.** Anything that must survive compaction, a handoff or a restart goes into a file in the project, not only into memory or a to-do widget.
6. **One focused task per agent.** Each brief has one scope, the context it needs, explicit constraints and a stated return format.
7. **Parallel only across disjoint write sets.** Agents that could touch the same files or shared state run in sequence.
8. **Load skills per stage, not up front.** Pre-loading unused skills spends context and degrades recall.
9. **Point, don't paste.** Reference specs, plans, commits and issues by path or URL; inline only what the reader must have.
10. **Redact** keys, passwords and personal data from every handoff, brief and log.
11. **Never repeat a failed action unchanged.** Change the approach on each attempt; after three failures on the same problem, stop and escalate with what was tried.

## Standard Workflow

Skip a phase only with a stated reason.

**Phase 1: Plan with gates.** Write scope in and out, open questions, and a short list of atomic, verb-first tasks. Give each task its acceptance criterion and the command that decides it. For engineering delivery, run the eight-stage pipeline (planning, architecture, TDD, clean code, technical validation, UX visual validation, production review, final verification), skipping stages the task has no work for and saying which.
*Exit:* every task has a verdict command or is labelled a review.

**Phase 2: Put state on disk.** In the project folder (never in a skill's install folder), create the plan file with phases and step markers (`- [ ]`, `- [~]`, `- [x]` with its gate result), a findings file and a progress log. Where a project contract names its own files (this repository's `AGENTS.md` asks for `tracker.md` and `state.md`), use those names. Save findings after every couple of searches or page views; log every error with the attempt number and resolution. Re-read the plan before each major decision.
*Exit:* a fresh agent could answer from the files alone: where am I, where am I going, what is the goal, what have I learned, what have I done.

**Phase 3: Split and decide how to run.** Group the work by independent problem domain (a subsystem, a test file, a bug with its own cause). Related failures are investigated together first, since fixing one may fix the others. Choose per task:
- inline, when it is small or needs the whole system in view;
- one fresh subagent per task in sequence, when tasks share files or state;
- parallel subagents, when write sets and resources are disjoint.
*Exit:* each task has a mode and, for parallel tasks, a stated reason they cannot collide.

**Phase 4: Brief each agent.** A brief contains: the task's full text and acceptance criterion (pasted, not "read the plan"), where it fits in the whole, pointers to larger artifacts by path, the files in scope, the constraints stated as the target behaviour first (for example "fix the cause; keep the timeouts as they are"), the verification command, and the return format (summary of cause, changes, evidence). Tell the orchestrator what it is not: it decomposes, delegates and verifies, and does not do specialist work itself. Before dispatch, check the task registry or plan for an existing task covering the same work; if one is in progress, report it instead of duplicating it. Answer an agent's questions before it proceeds.
*Exit:* every brief names scope, constraints, verification and return format.

**Phase 5: Verify and integrate.** For each returned task: read the summary; check that files actually changed (`git diff --stat`), that only intended files changed, that tests and build pass, and that no secrets were introduced. For implementation work, run the spec-compliance review (nothing missing, nothing extra) before the code-quality review, and loop fix-then-re-review until both are clear; both are reviews, so the test and build commands still decide. After parallel work, check for overlapping edits and run the full suite once all changes are in. When a task fails, dispatch a fix agent with specific instructions rather than patching it in the controller's context.
*Exit:* every task is marked done with its gate result, and the full suite or build command has been run in the reporting message.

**Phase 6: Hand off or close.** When work continues elsewhere, write a handoff: where things stand, decisions made, open items, next steps, pointers to plans, commits and issues, and the skills the next agent should load. Save it to the OS temp directory unless the project names a handoff location, redact secrets, and tailor it to what the next session will do. When closing, report which stages ran, which were skipped and why, each gate's command and result, and what remains unverified.
*Exit:* a fresh agent can resume from the handoff and the files it points to, with nothing it needs left only in this session.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Several unrelated test failures | One agent per failing area, in parallel | Investigate together first if fixes could interact |
| A written implementation plan, same session | Fresh implementer subagent per task, then spec review, then quality review | Use the three prompt templates in the reference layer |
| Long research or browsing session | Write findings to disk every couple of operations | Images and pages do not persist as context |
| Resuming after a gap or compaction | Read every planning file before acting | Then reconcile the files with `git status` |
| Agents duplicating or colliding | A task registry checked before every dispatch; file-level ownership | Judge duplicates by scope, not only by wording |
| Delegated work stalls | Check in on assigned tasks at a regular interval; reassign idle ones | Record each delegation: task, agent, scope, verification |
| A gate needs a human or a rendered screen in a non-interactive run | Proceed under a written assumption and flag it | Never skip silently, never block |
| Writing or editing a skill | Classify it, write the description as a pointer, keep the body to steps every branch needs, disclose the rest | See the authoring rules below |
| Writing `AGENTS.md` or `CLAUDE.md` | Keep only what must hold on every task; move task detail into skills | Every always-loaded line costs on every turn |

**Authoring rules for agent-facing documents (skills, AGENTS.md, CLAUDE.md):**
- The description is the trigger. Front-load the leading word, give one trigger per distinct branch, and cut synonyms and identity the body already carries. Test it against prompts that should and should not fire it.
- Choose invocation deliberately: model-invoked keeps a description in context permanently; user-invoked (`disable-model-invocation: true`) costs no context but the human must remember it.
- Order content on the information hierarchy: in-file steps, then in-file reference, then disclosed reference files behind a pointer. Inline what every branch needs; disclose what only some branches reach. Keep a concept's rules and caveats under one heading.
- End every step on a completion criterion that is clear and demanding ("every modified model accounted for", not "produce a list").
- State the target behaviour; keep a prohibition only as a hard guardrail, paired with the positive.
- Prune: one source of truth per meaning, no restating what the environment already says (`--help`, config, layout), no sentence that leaves default behaviour unchanged.
- Validate frontmatter and structure, register the skill where the repository requires, and report Summary, Changes Made, Validation Results and Open Gaps.

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Parallel implementers | `dispatching-parallel-agents`: dispatch one agent per independent domain concurrently | `subagent-driven-development`: never dispatch several implementation subagents in parallel | Parallel only when write sets and shared resources are disjoint and stated; otherwise one implementer at a time | The second rule guards against edit conflicts; the first is safe exactly when no files or state are shared |
| What counts as done | `subagent-driven-development`: done when spec and quality reviewer subagents approve | `planner`, `multi-agent-task-orchestrator`: done only on external evidence (diff, tests, build) | Reviewer approval is required but is a review; the task closes only on the test and build commands run in the reporting message | A model grading model output is not an independent oracle (planner's rationale in `references/pipeline.md`) |
| Where task state lives | `subagent-driven-development`: track tasks in the TodoWrite list | `planning-with-files`: never use TodoWrite for persistence; use plan files | Use the in-session list for display, and files for anything that must survive compaction or a handoff | A to-do widget does not outlive the session; files do |
| How much context a subagent gets | `subagent-driven-development`: paste the full task text; never make the subagent read the plan file | `handoff`: do not duplicate what other artifacts hold; reference them by path | Paste the task's own text and acceptance criterion; point to larger artifacts by path | The task text is small and must-have; bulky artifacts belong behind pointers |
| Description length for skills | `skill-writer`: a trigger-rich description covering should-trigger queries | `writing-for-agents`: one trigger per branch; collapse synonyms; prune the always-loaded pointer hard | Cover every distinct branch once, then test should- and should-not-trigger prompts | Synonyms add context load without new branches; testing keeps coverage honest |
| Phrasing constraints | `dispatching-parallel-agents`: constraints as prohibitions ("Do NOT just increase timeouts") | `writing-for-agents`: prompt the positive; a prohibition makes the banned behaviour more available | Lead with the target behaviour; keep a prohibition only as a hard guardrail beside it | A positive target steers without priming the unwanted action |
| Failed delegated task | `subagent-driven-development`: dispatch a fix subagent; do not fix in the controller | `planning-with-files`: after three failures escalate to the user | Dispatch a fix agent with specific instructions; after three failures on the same problem, stop and escalate | Keeps the controller's context clean and bounds the retries |

Removed while merging: `multi-agent-task-orchestrator`'s unmeasured claims (a task-drift reduction percentage, a count of tasks and months of production use) and its fixed similarity threshold and 30-minute heartbeat, kept only as "a regular interval" and "judge duplicates by scope"; `dispatching-parallel-agents`'s speed claim ("3 problems solved in time of 1") and its unreproducible session anecdote; `subagent-driven-development`'s references to skills in another library and its quality claims; the keyword-scoring router's silent default agent, since an unmatched task should be routed by judgement or asked about.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Why the pipeline has gates, with sources | `skills/1. Architecture/Patterns/planner/references/pipeline.md` | manual |
| Implementer subagent brief | `skills/5. General/Other/subagent-driven-development/implementer-prompt.md` | template |
| Spec-compliance reviewer brief | `skills/5. General/Other/subagent-driven-development/spec-reviewer-prompt.md` | template |
| Code-quality reviewer brief | `skills/5. General/Other/subagent-driven-development/code-quality-reviewer-prompt.md` | template |
| Plan, findings and progress file templates | `skills/5. General/Other/planning-with-files/templates/task_plan.md` | template |
| Create the planning files; check every phase is complete | `skills/5. General/Other/planning-with-files/scripts/init-session.sh` | script (read before running) |
| Context-on-disk principles | `skills/5. General/Other/planning-with-files/reference.md` | manual |
| Frontmatter, invocation choice and router skills | `skills/5. General/Communication/writing-for-agents/SKILL-MECHANICS.md` | manual |
| Skill authoring path | `skills/5. General/Learning/skill-writer/references/authoring-path.md` | manual |
| Description trigger testing | `skills/5. General/Learning/skill-writer/references/description-optimization.md` | manual |
| Evaluating a skill against a baseline | `skills/5. General/Learning/skill-writer/references/evaluation-path.md` | manual |
| Hand off to a background agent that starts at once | `skills/9. Workflow/Project Mgmt/claude-handoff/SKILL.md` | manual (reference skill) |
| Long-running goal with a wiki memory | `skills/5. General/Productivity/chief-of-staff/SKILL.md` | manual (reference skill) |
| Building an MCP server | `skills/5. General/Other/mcp-builder/reference/mcp_best_practices.md` | manual (reference skill) |
| Isolated workspaces per branch | `skills/5. General/Other/using-git-worktrees/SKILL.md` | manual (reference skill) |
| Hooks that block dangerous git commands | `skills/9. Workflow/Git/git-guardrails-claude-code/SKILL.md` | manual (reference skill) |

Every other skill assigned to this domain is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose notices are in `NOTICE.md` in this folder.

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `planner` | `skills/1. Architecture/Patterns/planner` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `multi-agent-task-orchestrator` | `skills/6. Infrastructure/DevOps/multi-agent-task-orchestrator` | community; source_repo milkomida77/guardian-agent-prompts | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `dispatching-parallel-agents` | `skills/5. General/Other/dispatching-parallel-agents` | community | MIT, Copyright (c) 2025 Jesse Vincent, https://github.com/obra/superpowers (ledger corrected 2026-11-30; text in NOTICE.md) | merged |
| `subagent-driven-development` | `skills/5. General/Other/subagent-driven-development` | community; text names superpowers paths | MIT, Copyright (c) 2025 Jesse Vincent, https://github.com/obra/superpowers (ledger corrected 2026-11-30; text in NOTICE.md) | merged |
| `planning-with-files` | `skills/5. General/Other/planning-with-files` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
| `handoff` | `skills/9. Workflow/Project Mgmt/handoff` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock | merged |
| `writing-for-agents` | `skills/5. General/Communication/writing-for-agents` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock | merged |
| `skill-writer` | `skills/5. General/Learning/skill-writer` | community | CC BY 4.0, Agentic Awesome Skills by sickn33 | merged |
