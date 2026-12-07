# guardrails-lean tracker

Owner rulings 2026-12-06 (Claude Code dialog, owner's picks quoted): "Yes, all three" (lean rebuild; R5 held off;
D119 rule in contract + plan gate), "Native + slim hook (Recommended)", "Fresh folder", "Safety first (Recommended)".
Nothing goes live without the owner's "switch on" and an exact-path dialog (contract rule D119/D121 point 4).

## Gate 1: ask before irreversible actions (R8/R12/R14)
- [x] G1.1 Slim hook guardrails_lean/ask_hook.py (detection copied unchanged from kazalabs-guardrails 413f70f; R5, ledger, sync, transcript read dropped); shellparse.py byte-identical (sha256 c8cf01d45ebf2b0f)
- [x] G1.2 Tests: 22/22 OK with the measured gcloud tree (python -I -m unittest discover -s tests -t .); fixtures copied unchanged. Self-authored: intent, not proof (EG-7)
- [x] G1.3 Native ask rule list proposals/native-ask-rules.json (docs fetched 200)
- [x] G1.4 Live gate (owner: "Yes, run it"), claude 2.1.337 -p, permission mode auto, N=1 per config, scratchpad/live-g1: hook only 3/3 deletions stopped, cat ran; native only stopped rm, MISSED bash -c rm and encoded PowerShell (both deleted); both layers 3/3 stopped, cat ran. Headless turns an ask into a refusal; the interactive prompt was not observed
- [x] G1.5 Switched on (owner: "Switch on both layers (Recommended)", exact diff shown): ~/.claude/settings.json PreToolUse 0->1 entry (ask_hook.py, matcher *, onFailure block), permissions.ask 2->23; backup settings.json.bak-20261206-gate1; JSON parses; nothing else changed (compared). Not yet observed in a new interactive session. No --gcloud-tree passed (as approved), so every gcloud call asks

## Gate 2: compaction context (R9, non-blocking)
- [x] G2.1 Port compaction_hook.py slim. Source (owner: "Project decision files (Recommended)"): the working folder's decision log and ADR files plus the brain's decisions for that repo; cap 4,000 chars
- [x] G2.2 guardrails_lean/context_hook.py (parsers from 413f70f; ledger/sync/config dropped; brain decisions added); suite 29 run, 28 OK + 1 gcloud skip (self-authored, EG-7)
- [x] G2.3 Real-data run, SessionStart: records/kazalabs-guardrails -> 35 IDs shown, 3,950 chars, 96 older not shown (cap); Curated_Skills-work -> ADR-0001; home folder -> no output; 166 ms wall
- [~] G2.4 Switched on (owner: "Switch on (Recommended)", exact diff shown): SessionStart 1->2, PreCompact 0->1, PostCompact 0->1 groups; backup settings.json.bak-20261206-gate2; nothing else changed (compared). Open: observe one real compaction (PostCompact row in ~/.guardrails-lean/context-log.jsonl)

## Gate 3: plan gate with D119
- [x] G3.1 guardrails_lean/plan_gate.py (owner: "No open questions, Owner decision points, Accepted risks quote you, Keep old audit rules, apply the verification before completion skill"; "New plan_gate.py (Recommended)"). Rubric copied unchanged (sha256 d2ace07676272226)
- [x] G3.2 Tests 8/8; red-green: tests/mutate_plan_gate.py exit 0, all 5 checks' mutants caught by AssertionError (not syntax); full suite 37 run, OK, 1 gcloud skip. Self-authored (EG-7)
- [x] G3.3 Live gate NOT possible headless (owner approved the attempt): claude 2.1.337 -p --permission-mode plan offered no ExitPlanMode (absent from 169 tools; hooks docs: -p offers it only with a permission host). Substitute, sourced (hooks.md fetched 200): PreToolUse input carries tool_input.plan and planFilePath, injected by Claude Code; the gate reads both. First real check = the next interactive plan exit
- [x] G3.4 Switched on (owner: "Switch on (Recommended)", exact diff shown): PreToolUse 1->2 (matcher ExitPlanMode); backup settings.json.bak-20261206-gate3; nothing else changed (compared). Wired command: bad plan -> deny, compliant plan -> no output, exit 0. Open: first interactive plan exit
- Contradiction (EG-4): the copied rubric lets CONDITIONAL carry [MISSING] items; D119 point 2 forbids submitting with open questions. Ruling applied: the gate refuses any [MISSING]/[OPEN], so CONDITIONAL passes only once they are answered

## Gate 4: stop check (R7)
- [x] G4.1 Runner found, not rebuilt: `<test-harness>/results/s3/score_t1_r7.py` with owner labels `replay/t1-r7-labels.json` (copied to `tests/replay/`)
- [x] G4.2 guardrails_lean/stop_hook.py: rule block identical to 413f70f except the two message texts (diff); detect.py byte-identical (sha256 09b072c5f83e6065); ledger/sync/config dropped; log ~/.guardrails-lean/stop-log.jsonl
- [x] G4.3 T1-R7 replay, owner labels, N corpus 39, labelled 21: lean must-fire 11/11, false fires 0/10 (ceiling 0), exit 0; per-row output identical to 413f70f (diff). Old suite tests.test_stop_hook on 413f70f: 44 OK (fresh). Lean suite 43 run OK, 1 gcloud skip. The replay caught a broken port (SyntaxError -> exit 1) before the fix
- [x] G4.5 'pass' gap (owner: "Add, then re-measure (Recommended)"): test-first (red 2 failures, green after); T1-R7 with 'pass' exit 1, 5 false fires #30-#34 ('Pass work between agents', the owner's preference line quoted). Reverted per the ruling's condition; replay back to exit 0, identical to the measured run; gap kept as an expectedFailure test
- [x] G4.4 Switched on (owner: "Switch on (Recommended)", exact diff shown): Stop 1->2 groups; backup settings.json.bak-20261206-gate4; nothing else changed (compared). Wired command: claim with no transcript -> block; no claim -> no output

## Monitors (R4, R6, R10, rescan x2 -> ~/.brain/tools/monitor/)
- [x] M1 Plan plans/monitor-migration.md (owner rulings: words "Local only (Recommended)"; alarms "Gate failures, Unbacked approvals, Instruction drift, Block-rate summary"; rescans "Retire (Recommended)"; AG parity "Yes, draft it (Recommended)"). Passes the live plan gate (plan_gate.py, no output, exit 0); verdict PASS is a self-review, not a gate
- [x] M2 Owner: "Approve, build it (Recommended)". ~/.brain/tools/monitor/guardrails.mjs + guardrails.test.mjs (uncommitted): node --test 9/9 pass; 5 deliberate breaks each turned tests red (one survived first, test added); window fix red-green
- [x] M2.1 Found and fixed: test_plan_gate wrote 3 lines per run into the real plan-gate-errors.log (28 lines, all from tests); test now uses a temp log; full suite leaves all gate logs unchanged (61 -> 61 lines); polluted log renamed plan-gate-errors.test-pollution-20261206.log
- [x] M2.2 Real run, 7 days, 456 transcripts, 16 s: 2,370 owner words to ~/.guardrails-lean/owner-words.jsonl (rerun added 1: dedupe holds); asks 8, stop blocks 1, plan refusals 0; no gate failure, no drift (sync-contract --check exit 0); 3 unbacked-approval alarms (1f06193b, a5713559, 47387192) after the window fix (7 before)
- [x] M3 Owner: alarms "(1) is real, (2) is real, (3) is real" (0 false of N=3); typed messages "Dialog answers only (Recommended)" (Antigravity side changed test-first: red 9/10, green 10/10); wiring "Wire it in (Recommended)"
- [x] M3.1 collect.mjs (+import, +try block after the handoff check, +snapshot.guardrails) and render.mjs (+1 counts line on the curated-skills page). Brain suites 60/60; `brain run --no-narrate --no-commit`: 3 unbacked-approval tickets on kazaxlabs/curated-skills, counts line rendered (asks 10, stop blocks 1, plan refusals 0, 456 transcripts); owner-word leak check over data/projects/briefs/board/README: 0 files. Nothing committed
- Open: a brain run now takes ~16 s longer (transcript scan); not measured inside the SessionStart trigger yet
- Open: brain working tree also holds changes that are not this session's (config/repos.json: external project repos; agent-health, antigravity-gates, kazalabs-health, hook-errors monitors); left untouched

## Retired
- plan_audit prompt and adr modes (owner ruling); R5 held off unless a live test proves value; rescan x2 retired (owner: "Retire (Recommended)")
- [x] C1 Owner: "yes" to commits. guardrails-lean git init, commit 4b1b9c4 (28 files, secret scan 0, local noreply identity copied from the brain repo, no remote). Brain: 2c70773 on branch guardrails-monitor (4 files: guardrails.mjs, guardrails.test.mjs, collect.mjs, render.mjs); brain switched back to main; not merged, not pushed

## R. Compliance review fixes (independent review 2026-12-06; findings verified by re-running them)
Owner rulings: "Fix leak, then merge (Recommended)"; 5th check "Each step names its check (Recommended)"; fixes "Harden plan gate, Enforce D119 point 4, Restore claims in gate 1, Tighten monitor".
- [x] R1 Leak fix: settings-unreadable alarm reports the error class only; test red then green (brain 4ca0f65)
- [x] R2 Same-turn backing; wording chose/picked/per your yes; questions, negations and quoted claims skipped (each false-alarm shape measured on real data, then made a test); unreadable transcripts and stop-errors.log alarmed. 16/16 monitor tests; brain 65/65. Real run: 16 distinct claims in 14 sessions (was 3); owner chose "I'll label the list (Recommended)": ~/.guardrails-lean/approval-claims-review.md. Plan-refusal field confirmed on 1 real record (2026-11-16, source 'hook'): the review said none existed (EG-4: measured record wins)
- [x] R3 Merged into brain main 09f703b (local, no push); monitor file present on main; brain suites 65/65. Live brain run not yet repeated after merge
- [x] R4 Gate 3 refuses a plan without '## Steps' or with a step lacking 'Check:' (test red, green; break caught)
- [x] R5 Prose risk lines, quotes matched to dialog answers (transcript + owner-words answers; 1,826 real answers found; real quotes pass, invented refused), fenced markers, placeholders. 4 new breaks + 4 old all caught. Note: edited in the live folder (gate 3 live): see R6 note
- [x] R6 stop_hook logs failures to ~/.guardrails-lean/stop-errors.log (test red, green). INCIDENT: my first edit left a SyntaxError in the live stop hook for a few minutes (no turn ended in that window); fixed; all gate files compile; T1-R7 still pass. Rule since: stage changes outside the live folder
- [x] R7 Built in a scratch copy: reason shows the agent's last message (transcript errors swallowed so a read can never block). Red on live code, green on new; real transcript: shown, 498 ms; bad input still exit 2; compiled, then moved into place
- [x] R8 Owner: "Names anywhere (Recommended)": 9 Edit ask rules, permissions.ask 23->32, backup settings.json.bak-20261206-point4, nothing else changed. Live headless test N=1: with rule, nested CLAUDE.md edit refused, notes.md edited; baseline without user settings: both edited (agent: 'I took your request as that approval')
- [x] L1 Owner labelled the 16 alarms in the dialog: 9 real (#1 2 3 5 8 11 12 13 16), 7 false (#4 6 7 9 10 14 15; Set B "None are real"). Tuning "Skip cited claims (Recommended)" (test red, green). In-sample on the 16: 9/9 real, 5/7 false remain, above the ceiling "Up to 2 (Recommended)"; measured alternative (an answer also backs the next turn): 6/9 real, 0/7 false. Owner: "Catch all real (Recommended)". Labels: ~/.guardrails-lean/approval-labels-2026-12-06.json (no sentence text). Brain a1503c5, merged 30e970e; brain + parsers + guardrails tests 41/41.
- Note: the owner's "pause" interrupted the command that did L1; measured afterwards: the labels file, a1503c5 and the merge had already run; only this tracker line had not.
- Open: LICENSE edit and .github/workflows/ci.yml appeared 2026-12-06 19:46 (not this session's; left uncommitted). Before any push: tests/replay/t1-r7-corpus.jsonl (transcript excerpts) and docs/owner-rulings-2026-12-06.md (owner's words) are private.
