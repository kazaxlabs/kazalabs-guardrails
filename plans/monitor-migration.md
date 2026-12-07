# Plan: brain monitors for the demoted guardrail checks (H12)

## Task prompt
- Context: gates 1-4 are live (guardrails-lean/state.md). The demoted checks R4 (owner-message log), R6 (dialog answers), R10 (instruction files) and the two rescan hooks are off since D122. The brain already runs monitors from `~/.brain/tools/collect.mjs` (pattern: `tools/monitor/antigravity-handoffs.mjs`, tested by `node --test`).
- Task: move what those checks were for into after-the-fact brain monitors that read finished transcripts and the gate logs, for Claude Code and Antigravity.
- Constraints: the owner's quoted words stay local in `~/.guardrails-lean/` and are never committed; the brain gets counts and alarms only (owner: "Local only (Recommended)"). No hook is added. Rescan hooks retired (owner: "Retire (Recommended)"). Standard library only.
- Inputs: Claude transcripts `~/.claude/projects/*/*.jsonl` (measured 2026-12-06: AskUserQuestion results carry `toolUseResult.answers`; records carry `permissionDecision`); Antigravity `transcript_full.jsonl` (schema reviewed by Antigravity); gate logs `~/.guardrails-lean/{ask,context,stop}-log.jsonl`, `plan-gate-errors.log`; canonical contract check `<curated-skills>/scripts/sync-contract.mjs --check`.
- Output: `~/.brain/tools/monitor/guardrails.mjs` + tests, wired into collect.mjs; alarms visible in `brain status`. Done when its tests pass and one real run on this machine's transcripts lists the expected alarms, checked by the owner.
- Unknowns: none (four questions answered in the dialog 2026-12-06).

## Steps
1. Extractor (local): read Claude transcripts changed since the last run; write owner messages and dialog answers, word for word, to `~/.guardrails-lean/owner-words.jsonl` (session, time, uuid). A test asserts the extractor writes nothing under `~/.brain` (the brain is pushed to GitHub).
2. Alarm "gate failures" (owner picked): red when `plan-gate-errors.log` has a line since the last run, or when a hook command in `~/.claude/settings.json` points to a missing file; amber when a PostCompact row in `context-log.jsonl` lists dropped decision IDs.
3. Alarm "unbacked approvals" (owner picked): amber when a session's ExitPlanMode was accepted with a `permissionDecision` source other than an explicit user choice (the D119 complaint 4 shape, `user_temporary`), or an agent message says the owner approved or accepted something and the session has no AskUserQuestion answer before it. Field values verified on real transcripts first, with a proceed/abort threshold: no ExitPlanMode result record was found in the one transcript measured (2026-12-06, N=1), so if a scan of all local transcripts finds none, the plan-mode half is dropped and reported, and only the text half ships. Any unparseable record raises a format alarm, never a silent skip.
4. Alarm "instruction drift" (owner picked): amber when `sync-contract.mjs --check` exits non-zero (installed CLAUDE.md or GEMINI.md differs from the canonical contract).
5. "Block-rate summary" (owner picked): weekly counts per repo of gate 1 asks, gate 3 refusals and gate 4 blocks; a trend line in the brief, no alarm.
6. Antigravity: same extractor and approval alarm over `transcript_full.jsonl`; Antigravity reviews the schema and edge cases (same pattern as `antigravity-handoffs.mjs`, T6).
7. Antigravity parity rule (owner: "Yes, draft it (Recommended)"): Antigravity drafts `~/.gemini/config/rules/plan-gate.md` with the same four checks and shows the exact wording to the owner before writing it.

## Owner decisions
- Before step 1 runs on real transcripts: the owner approves the extractor's output location and that nothing from it is committed.
- Before wiring into collect.mjs: the owner sees the first real alarm list and confirms each alarm is real (the ceiling for false alarms is the owner's to set).
- Step 7: the owner approves the exact rule text and path in the dialog before Antigravity writes it (D121).

## Accepted risks
- none

## Audit (plan_auditor_prompt.md, applied by the plan's author)
This plan is mine (Claude Code).
- Transcript fields `toolUseResult.answers` and `permissionDecision` exist: Confirmed Advantage, measured on one real transcript (N=1, 2026-12-06).
- ExitPlanMode acceptance source is readable: Critical Unknown (no such record in the transcript measured); settled by step 3's scan with a drop-if-absent threshold.
- Antigravity transcript schema: Critical Unknown (undocumented format); settled by Antigravity's review in step 6 before its alarm ships.
- Text detection of "owner approved" claims: Potential Risk of false alarms; bounded by the owner's review of the first real alarm list before wiring (Owner decisions).
- Owner words leaking into the pushed brain: Potential Risk; bounded by step 1's test.
- Contract drift via `sync-contract.mjs --check`: Confirmed Advantage, its exit code was used as a gate in D121 (decision log).

## Measured after approval (2026-12-06)
- Correction (EG-4): step 3 named `user_temporary` as the unbacked shape. Over all 955 local transcripts, 161 ExitPlanMode results: all 93 accepts carry source `user_temporary` (the ordinary click), so the field cannot separate backed from unbacked. Plan-mode half dropped per the threshold; text half shipped.
- Owner ruled "Dialog answers only (Recommended)": on both sides only a dialog answer backs an approval (Antigravity's schema note had counted typed messages; changed).

## Verdict: PASS
No blocker: each unknown has a step that settles it before anything ships (self-review, not a gate).
## Blockers
## Missing information
- none
