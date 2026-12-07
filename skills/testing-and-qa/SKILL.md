---
name: testing-and-qa
description: "Write tests that prove behaviour: test-first development (red, green, refactor), unit and integration tests at agreed seams, tests for existing untested code, mocking at system boundaries, and routing to e2e, load, accessibility and visual QA. Use when the user says write tests, TDD, test-first, red-green-refactor, add coverage, generate unit tests, set up a test suite, or asks how to test a feature or bug fix. Do not use for finding the cause of an unexplained failure (debug-and-diagnose), security or penetration testing (application-security), or code review and refactoring with no test work (code-review-and-refactoring)."
kind: domain-merged
purpose: test-and-verify
stack: agnostic
license: "CC-BY-4.0 AND MIT"
source: curated-consolidation
merged_from_count: 7
---

# Testing and QA

One loop for tests worth keeping: agree the seams, write one failing test, watch it fail for the right reason, write the least code that passes, watch everything pass, then clean up with the suite green. Merged from seven testing skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Implementing a feature or bug fix and the behaviour can be specified as a test first.
- Adding tests to existing code that has none, or closing gaps a coverage report shows.
- Choosing what to test, at which seam, and what (if anything) to mock.
- Setting up or organising a test suite and its CI gate.
- Picking the right specialised manual for e2e, load, accessibility, visual, API-mock or shell-script testing (see Situational Patterns).

**Do not use when:**
- A test fails and the cause is unknown: `debug-and-diagnose` (it hands back here for the regression test).
- The task is security testing, fuzzing for vulnerabilities or pentesting: `application-security`.
- The task is a review or refactor with no test to write: `code-review-and-refactoring`.
- The user asks for a throwaway prototype, generated code or configuration and declines tests: record the exception and move on.

## Core Principles & Behavioural Rules

1. **No new behaviour without a failing test first.** If the test was not seen to fail, nothing shows that it tests the right thing.
2. **Fail for the right reason.** A red test must fail on an assertion about missing behaviour, not on a typo, import error or broken setup. A test that passes on first run is testing existing behaviour; fix the test.
3. **Test behaviour through public interfaces.** A test reads like a specification and survives a rewrite of the internals. If a refactor that keeps behaviour breaks the test, the test was coupled to implementation.
4. **Test at agreed seams.** Name the public boundaries under test before writing tests, with a note on what each catches and misses.
5. **Vertical slices, one at a time.** One seam, one test, one minimal implementation per cycle. Do not write a batch of tests for imagined behaviour, then a batch of code.
6. **Minimal green.** Write the least code that passes. No options, abstractions or features the next test has not demanded.
7. **Mock only at system boundaries.** External APIs, time, randomness and sometimes the file system or database. Never mock your own modules or internal collaborators; never assert on mock behaviour instead of the code's.
8. **No tautologies.** An assertion must not recompute the expected value the way the code does; use known literal outputs.
9. **The gate is the test runner's exit code.** Report the command and its result. A test the agent wrote over code the agent wrote is intent encoded, not independent verification; say so (AGENTS.md EG-7).
10. **No invented numbers.** Coverage, speed or defect thresholds come from the project's configuration or the user, not from this skill.

## Standard Workflow

Each phase ends only when its exit check is met. Skip a phase only with a stated reason.

**Phase 1: Agree what to test.** Read the requirement, the existing tests, the project's test command and any glossary or ADRs so test names use the project's vocabulary. List the seams to test and the behaviours at each (happy path, edge cases such as empty, null and boundary values, error paths). Confirm the seams with the user; if they are away, write the assumption down and proceed.
*Exit:* a written list of seams and behaviours, confirmed or flagged as assumed.

**Phase 2: Red.** Write one test for the next behaviour: one behaviour per test (an "and" in the name means split it), a name that states the behaviour, arrange-act-assert, isolated fixtures, real code. Run only that test.
*Exit:* the test fails, the failure message is the expected one, and the reason is missing behaviour.

**Phase 3: Green.** Write the simplest code that makes that test pass. Do not touch unrelated code. Run the new test, then the whole suite. If the new test fails, fix the code, not the test. If another test fails, fix it now.
*Exit:* the full suite passes and the output carries no new errors or warnings.

**Phase 4: Refactor (only on green).** Remove duplication, improve names, extract helpers, in the code and in the tests. Add no behaviour. Re-run the suite after each change. Larger restructuring goes to review, not into the loop.
*Exit:* the suite is still green, and nothing beyond the slice's behaviour was added.

**Phase 5: Repeat and widen.** Return to Phase 2 for the next behaviour. When the units exist, add integration tests at the seams where components meet, also failing first. Wire the suite into CI as a required check.
*Exit:* every behaviour in the Phase 1 list has a test that was seen to fail, and CI runs the suite.

**Phase 6: Report.** State the test command, its exit code, the number of tests run, and what is not covered and why. If a test could not be made to fail first (existing code), say how its ability to fail was checked.
*Exit:* the report names the command, the result and the known gaps.

**Existing code without tests (variant of Phases 2 to 3):** write characterisation tests at the seam that pin current behaviour; for each, break the code under test on purpose (revert a line, flip a condition) and confirm the test goes red, then restore. Only then change behaviour, test-first. Use a coverage report to find untested paths, not as the goal.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| Bug fix | Write a failing test that reproduces the bug at the seam where it occurs, then fix | If the cause is unknown, run `debug-and-diagnose` first |
| Test is hard to write | Treat it as a design signal: simplify the interface, inject dependencies | Huge setup or "must mock everything" means the code is too coupled |
| External service in the path | Inject the client; give it a specific function per operation so each mock returns one shape | Prefer a test database over a mocked one |
| Repetitive test data | Factory functions with defaults and overrides (`getMockX(overrides)`) | Keep each test's relevant values visible |
| Shared UI providers in component tests | A custom render helper that wraps providers | Query by role or visible text, not internals |
| Browser end-to-end flow | Playwright against a running local server; stable selectors, isolated test accounts, traces on failure | Never run destructive e2e against production |
| Flaky test | Replace fixed sleeps with condition-based waiting; check test-order pollution | Manuals in `debug-and-diagnose` |
| Load or performance test | k6 scenario with explicit thresholds agreed with the user | Run against a non-production target |
| Accessibility check | Automated scan plus keyboard and screen-reader passes | Core skill `accessibility-compliance-accessibility-audit` |
| Visual regression or design-system check | Screenshot comparison and a visual validation pass | Core skill `ui-visual-validator` |
| Shell scripts | Bats tests | Manual in REFERENCES.md |
| Combinatorial inputs | Pairwise generation, or property-based tests for invariants | See REFERENCES.md |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| Is refactoring part of the loop | `test-driven-development`, `tdd-workflows-tdd-cycle`: red, green, refactor is one cycle | `tdd`: the loop is red, green; refactoring belongs to review | Small clean-up on green stays in the loop (Phase 4); structural refactoring goes to review | Keeping small clean-ups stops debt piling up; moving big changes out keeps each cycle one behaviour |
| Confirm seams before testing | `tdd`: write seams down and confirm with the user before any test | `test-driven-development`: write the first test straight away | List seams first; confirm when the interface is new or unclear, otherwise state them and proceed | Unconfirmed seams waste tests; blocking on obvious seams wastes the user's time. Non-interactive: state the assumption (AGENTS.md section 4) |
| Batch of tests or one at a time | `tdd-workflows-tdd-cycle`: optional suite mode writes all tests first | `tdd`, `test-driven-development`: one test, one implementation; batching is horizontal slicing | One at a time; suite mode is dropped | Bulk tests specify imagined behaviour and go insensitive to real changes |
| Code written before its test | `test-driven-development`: delete it and start over | `unit-testing-test-generate`, `test-automator`: generate tests for existing code | New work: test first, and discard untested exploratory code once the test exists. Existing or user-written code: never delete it; add characterisation tests and prove each can fail | Deleting someone else's working code is destructive; a test-after that was shown to fail can still be trusted |
| Coverage and complexity thresholds | `tdd-workflows-tdd-cycle`: fixed line, branch and critical-path coverage targets and size limits | `tdd`: test only at agreed seams; coverage is not the goal | Use the project's configured thresholds if any; otherwise report coverage as a lead to untested paths | The fixed figures had no stated basis (AGENTS.md EG-12); coverage can be met by tautological tests |
| What to mock | `unit-testing-test-generate`: generate a mock fixture for each dependency | `tdd`, `test-driven-development`: mock only at system boundaries, real code otherwise | Boundaries only | Mocking internals tests the mock and breaks on every refactor |
| Multi-agent phases | `tdd-workflows-tdd-cycle`, `tdd-orchestrator`: a separate subagent per phase and a reviewer agent | `test-driven-development`: one agent runs the loop | One agent runs the loop; the verdict is the test runner's exit code; add a human or a separate reviewer only as a review | Agents grading each other's output is not a gate (AGENTS.md section 3); handoffs lose context |

Removed while merging: `tdd-workflows-tdd-cycle`'s success criteria (all code test-first, zero defects, a unit-suite time limit), its coverage percentages and complexity triggers, and its metrics list; `test-driven-development`'s unmeasured time comparisons ("test takes 30 seconds", minutes for tests-after); `unit-testing-test-generate`'s fixed coverage threshold; `tdd-orchestrator`'s and `test-automator`'s capability catalogues (no procedure). `tdd-workflows-tdd-cycle`, `tdd-orchestrator`, `test-automator` and `unit-testing-test-generate` point to `resources/implementation-playbook.md`, which does not exist in their folders; `tdd` points to skills from another library, not carried over.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Testing anti-patterns (mock behaviour, test-only methods, incomplete mocks) | `skills/8. Testing/Unit-QA/test-driven-development/testing-anti-patterns.md` | manual |
| Good and bad test examples | `skills/4. Development/Tools/tdd/tests.md` | manual |
| When and how to mock, designing for mockability | `skills/4. Development/Tools/tdd/mocking.md` | manual |
| Minimal-implementation and refactor patterns by framework | `skills/8. Testing/Unit-QA/tdd-workflows-tdd-green/resources/implementation-playbook.md` | manual |
| E2E suite patterns: selectors, data, retries, CI | `skills/1. Architecture/Patterns/e2e-testing-patterns/resources/implementation-playbook.md` | manual |
| Start a local server around a Playwright script | `skills/4. Development/Backend/webapp-testing/scripts/with_server.py` | script |
| Playwright API reference | `skills/5. General/Learning/playwright-skill/API_REFERENCE.md` | manual |
| Playwright in Java: page objects, fixtures, assertions | `skills/4. Development/Backend/playwright-java/page-objects.md` | manual |
| JavaScript and TypeScript test patterns | `skills/4. Development/Frontend/javascript-testing-patterns/resources/implementation-playbook.md` | manual |
| Python and pytest patterns | `skills/4. Development/Frontend/python-testing-patterns/resources/implementation-playbook.md` | manual |
| Shell script tests with Bats | `skills/6. Infrastructure/DevOps/bats-testing-patterns/resources/implementation-playbook.md` | manual |
| API mock services | `skills/6. Infrastructure/DevOps/api-testing-observability-api-mock/resources/implementation-playbook.md` | manual |
| WCAG audit procedure | `skills/1. Architecture/Patterns/wcag-audit-patterns/resources/implementation-playbook.md` | manual |
| Screen-reader testing | `skills/8. Testing/Unit-QA/screen-reader-testing/resources/implementation-playbook.md` | manual |
| Temporal workflow tests (unit, integration, replay) | `skills/4. Development/Mobile/temporal-python-testing/resources/replay-testing.md` | manual |
| Condition-based waiting for flaky tests | `skills/8. Testing/Unit-QA/systematic-debugging/condition-based-waiting.md` | manual |

Every other assigned skill is listed with its use in `REFERENCES.md` in this folder. Read reference scripts before using them; this skill does not run them.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose copyright and permission notices are in `NOTICE.md` in this folder.

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `test-driven-development` | `skills/8. Testing/Unit-QA/test-driven-development` | community; same name, description and core text as obra/superpowers `skills/test-driven-development` (fetched 2026-11-30) | MIT, Copyright (c) 2025 Jesse Vincent, https://github.com/obra/superpowers (ledger corrected 2026-11-30; text in NOTICE.md) | merged |
| `tdd` | `skills/4. Development/Tools/tdd` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
| `tdd-workflows-tdd-cycle` | `skills/8. Testing/Other/tdd-workflows-tdd-cycle` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `tdd-orchestrator` | `skills/8. Testing/Unit-QA/tdd-orchestrator` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `test-automator` | `skills/6. Infrastructure/Other/test-automator` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `unit-testing-test-generate` | `skills/8. Testing/Unit-QA/unit-testing-test-generate` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `testing-patterns` | `skills/1. Architecture/Patterns/testing-patterns` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `tdd-workflow` | `skills/8. Testing/Unit-QA/tdd-workflow` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | deduplicated into `test-driven-development` |
| `tdd-workflows-tdd-red` | `skills/8. Testing/Unit-QA/tdd-workflows-tdd-red` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | deduplicated into `tdd-workflows-tdd-cycle` |
