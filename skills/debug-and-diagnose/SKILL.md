---
name: debug-and-diagnose
description: "Use this skill whenever the user reports something broken and wants it fixed or explained: a bug, an error or exception, a stack trace, a crash, wrong output, a failing or flaky test, a regression between versions, or code that got slow. Load it before answering, even when the code is pasted inline and the cause looks obvious: it supplies the root-cause steps (reproduce, rank hypotheses, test one change at a time, fix with a regression test, never claim a fix without running it). Do not use for new features, style or code review with no reported symptom, iOS simulator work, Kubernetes cluster triage or distributed-trace setup."
kind: domain-merged
purpose: debug-and-diagnose
stack: agnostic
license: CC-BY-4.0 AND MIT
source: curated-consolidation
merged_from_count: 6
---

# Debug and Diagnose

One loop for hard bugs: build a signal that goes red on this bug, shrink it, rank hypotheses, probe one variable at a time, fix the cause, prove it, clean up. Merged from six debugging skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- A test fails, a build breaks, or code throws, crashes or returns wrong output.
- A failure is intermittent, appeared between two known-good states, or only shows in production.
- Something got slower and the cause is unknown.
- Earlier fix attempts did not hold.

**Do not use when:**
- There is no observable symptom yet (that is design or review work).
- The task is a feature request or a refactor with nothing broken.
- The work is stack-specific and a dedicated skill exists: iOS simulator debugging (`ios-debugger-agent`), Kubernetes namespace triage (`debug-buttercup`), distributed tracing setup (`distributed-debugging-debug-trace`).

## Core Principles & Behavioural Rules

1. **No fix without a confirmed cause.** A change made before the cause is known is a guess, and guesses that seem to work hide the real fault.
2. **The feedback loop is the work.** A fast, deterministic command that goes red on this exact symptom makes every later step mechanical. Without one, do not hypothesise.
3. **Fix the source, not the symptom.** Trace a bad value back to where it first goes wrong and fix it there.
4. **One variable at a time.** Each probe and each fix attempt changes one thing, so the result means something.
5. **Evidence over memory.** Read the full error and stack trace, check what changed recently, and show the command and its output (redacted) before claiming anything.
6. **No invented numbers.** Rank hypotheses; do not attach percentages, success rates or time savings that were not measured.
7. **Redact first.** Replace every secret in shown commands, logs and captured artifacts with `<REDACTED>`; keep credentials in environment variables.
8. **Three failed fixes means a design problem.** Stop fixing and question the architecture with the user.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Build the feedback loop.** Options, roughly in order: a failing test at the seam that reaches the bug; an HTTP script against a dev server; a CLI run diffed against a known-good output; a headless browser script; a replayed captured trace; a throwaway harness around one code path; a property or fuzz loop; a bisection harness (`git bisect run`); a differential run of old against new; as a last resort, a structured human-in-the-loop script (`hitl-loop.template.sh`, see Reference Layer). Then tighten it: faster, sharper assertion, deterministic (pin time, seed randomness, isolate files and network). For flaky bugs, raise the reproduction rate (loop the trigger, add stress, narrow timing) until it is debuggable.
*Exit:* one named command, already run, that asserts the user's exact symptom, gives the same verdict every run, takes seconds, and runs unattended. If no loop can be built, stop, list what was tried, and ask for environment access, a redacted artifact (log, HAR, core dump) or permission for temporary instrumentation.

**Phase 2: Reproduce and minimise.** Run the loop and confirm it shows the failure the user described, not a nearby one. Then cut inputs, callers, config and steps one at a time, re-running after each cut.
*Exit:* the loop is red on the user's symptom and every remaining element is load-bearing (removing any one turns it green).

**Phase 3: Hypothesise.** Gather evidence first: recent changes (diff, commits, dependencies, config), working code that is similar, and, in multi-component systems, what enters and leaves each boundary. Then write 3 to 5 ranked, falsifiable hypotheses: "If X is the cause, then changing Y removes the bug and changing Z makes it worse." Show the ranked list to the user; do not wait if they are away.
*Exit:* a ranked list where every entry states its prediction.

**Phase 4: Instrument and test.** Each probe tests one prediction. Prefer a debugger or REPL; otherwise add targeted logs at the boundaries that separate hypotheses, each tagged with a unique prefix such as `[DEBUG-a4f2]`. For performance, measure a baseline (timer, profiler, query plan) and bisect; logs mislead here.
*Exit:* one hypothesis confirmed by its prediction; the others falsified or ranked below it.

**Phase 5: Fix with a regression check.** If a correct seam exists (the test exercises the real bug pattern as it occurs at the call site), turn the minimised repro into a failing test there, watch it fail, apply one fix for the confirmed cause, watch it pass. If no correct seam exists, record that as an architecture finding and use the Phase 1 loop as the check. Re-run the Phase 1 loop on the original, un-minimised scenario and the related tests. If the fix fails, return to Phase 3 with what was learned; after three failed fixes, stop and discuss the architecture.
*Exit:* the original loop is green, related tests pass, and the regression test passes or the missing seam is documented.

**Phase 6: Clean up and report.** Remove every tagged debug line (grep the prefix), delete throwaway harnesses, and state the confirmed cause in the commit or PR message. Report: symptom, root cause with evidence, the fix, how it was verified, and what would prevent a repeat (test, monitoring, validation at more layers).
*Exit:* a grep for the debug prefix finds nothing and the report names the cause.

## Situational Patterns

| Situation | First technique | Notes |
|---|---|---|
| Crash or exception | Read the full stack trace, then trace the bad value backward to its origin | Fix where the value first goes wrong; see root-cause tracing |
| Wrong output | Minimise the input, then binary-search the code path with probes | Compare against a similar working path |
| Intermittent or flaky | Raise the reproduction rate; compare passing and failing runs for ordering differences | Replace fixed sleeps with condition-based waiting |
| Regression between versions | Automate the check and run `git bisect run` | A differential loop (old vs new) also works |
| Performance drop | Baseline measurement, then bisect or profile | Do not rely on logs |
| Multi-component failure (CI, build, service chain) | Log what enters and leaves each boundary once, then dig into the failing layer | Find where it breaks before why |
| Production only | Observability first: error tracker, traces, logs, deploy timeline; then production-safe instrumentation (sampling, feature-flagged logs) | Ask before adding anything to production |
| Test pollution (passes alone, fails in suite) | Bisect the test order to find the polluter | `find-polluter.sh` in the reference layer |
| Truly environmental or external | Document what was checked, add handling (retry, timeout, clear error) and monitoring | Treat as a last resort; most "no root cause" cases are unfinished investigations |

## Conflicts & Rulings

| Topic | Side A (member) | Side B (member) | Ruling & Rationale | Override Trigger |
|---|---|---|---|---|
| How many hypotheses | `systematic-debugging`: form a single hypothesis and test it | `diagnosing-bugs`, `debugging-toolkit-smart-debug`: generate 3 to 5 ranked hypotheses | Generate 3 to 5 ranked, then test them one at a time. A single first guess anchors; testing one at a time keeps systematic-debugging's one-variable rule. | The loop itself already isolates one cause (for example `git bisect` names the commit): test that one directly. |
| Blocking human checkpoint | `phase-gated-debugging` (reference only): wait for user confirmation of the root cause before any fix | `diagnosing-bugs`: show the ranked list, do not block if the user is away; `systematic-debugging`: discuss only after 3 failed fixes | Show hypotheses and the confirmed cause to the user but do not block; stop and ask after 3 failed fixes, and before any destructive or irreversible change. In a non-interactive session, proceed under a stated assumption and flag it (AGENTS.md section 4). | The user asks for a gated session, or the fix touches production data: wait for confirmation at the root cause. |
| Failing test before the fix | `systematic-debugging`: a failing test is mandatory before fixing | `diagnosing-bugs`: only where a correct seam exists; otherwise the missing seam is the finding | Write the failing test first when a correct seam exists; otherwise document the missing seam and use the Phase 1 loop as the check. A test at a too-shallow seam gives false confidence. | None: a too-shallow seam never counts as the regression test. |
| Instrumentation style | `phase-gated-debugging` (reference only): only `// DEBUG`-marked logging | `diagnosing-bugs`: debugger or REPL first; logs tagged with a unique run prefix | Debugger or REPL first; logs only at boundaries that separate hypotheses, tagged `[DEBUG-<4 hex>]` so one grep removes them. A fixed `// DEBUG` marker collides across runs and languages. | The environment has no debugger: tagged logs only. |
| Hypothesis scoring | `debugging-toolkit-smart-debug`: give each hypothesis a probability score from 0 to 100% | `diagnosing-bugs`: rank and state a falsifiable prediction | Rank with a stated prediction; no percentages without a measured basis (AGENTS.md EG-12). The member's figure would be invented precision. | A measured base rate exists (for example, from an incident history): cite it with its N. |

Removed while merging: `systematic-debugging`'s unmeasured outcome figures (time to fix, first-time fix rate) and its references to skills in another library; `debugger` and `debugging-toolkit-smart-debug` point to a `resources/implementation-playbook.md` that does not exist in their folders.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Structured human-in-the-loop repro script | `skills/4. Development/Tools/diagnosing-bugs/scripts/hitl-loop.template.sh` | script |
| Trace a bad value backward through the call stack | `skills/8. Testing/Unit-QA/systematic-debugging/root-cause-tracing.md` | manual |
| Add validation at several layers after the fix | `skills/8. Testing/Unit-QA/systematic-debugging/defense-in-depth.md` | manual |
| Replace sleeps with condition polling (flaky tests) | `skills/8. Testing/Unit-QA/systematic-debugging/condition-based-waiting.md` | manual |
| Find the test that pollutes others | `skills/8. Testing/Unit-QA/systematic-debugging/find-polluter.sh` | script |
| Debugger set-up and patterns by language | `skills/5. General/Other/debugging-strategies/resources/implementation-playbook.md` | manual |
| Production error analysis playbook | `skills/6. Infrastructure/DevOps/error-debugging-error-analysis/resources/implementation-playbook.md` | manual |
| Strict phase-gated protocol (read, not merged) | `skills/5. General/Other/phase-gated-debugging/SKILL.md` | manual |

Search within this domain: `node scripts/search-skills.mjs "<query>" --domain debug-and-diagnose` (domain filter arrives with step P3 of the consolidation plan).

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose copyright and permission notices are in `NOTICE.md` in this folder.

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `diagnosing-bugs` | `skills/4. Development/Tools/diagnosing-bugs` | (none); mattpocock/skills at 4ae2317 | MIT, Copyright (c) 2026 Matt Pocock | merged |
| `systematic-debugging` | `skills/8. Testing/Unit-QA/systematic-debugging` | community; origin obra/superpowers | MIT, Copyright (c) 2025 Jesse Vincent | merged |
| `debugging-strategies` | `skills/5. General/Other/debugging-strategies` | community | CC BY 4.0, Agentic Awesome Skills (sickn33) | merged |
| `debugger` | `skills/8. Testing/Unit-QA/debugger` | community | CC BY 4.0, Agentic Awesome Skills (sickn33) | merged |
| `debugging-toolkit-smart-debug` | `skills/5. General/Other/debugging-toolkit-smart-debug` | community | CC BY 4.0, Agentic Awesome Skills (sickn33) | merged |
| `bug-hunter` | `skills/5. General/Other/bug-hunter` | community | CC BY 4.0, Agentic Awesome Skills (sickn33) | merged |
| `error-debugging-error-analysis` | `skills/6. Infrastructure/DevOps/error-debugging-error-analysis` | community | CC BY 4.0, Agentic Awesome Skills (sickn33) | reference |
| `phase-gated-debugging` | `skills/5. General/Other/phase-gated-debugging` | community; states it is based on krabat-l/claude-debug (unreachable, HTTP 404 on 2026-11-29) | unverified | reference (text not merged) |
| `diagnose` | removed 2026-11-29 | (none) | MIT, Matt Pocock (earlier copy) | deduplicated into `diagnosing-bugs` |
| `error-diagnostics-smart-debug` | removed 2026-11-29 | community | CC BY 4.0 | deduplicated into `debugging-toolkit-smart-debug` |
| `error-diagnostics-error-analysis` | removed 2026-11-29 | community | CC BY 4.0 | deduplicated into `error-debugging-error-analysis` |
