# Owner rulings for the lean guardrail rebuild (2026-12-06, Claude Code question dialog)

Each line quotes the owner's selected answer verbatim. The question is paraphrased. Source: the Claude Code session transcript
adba35f5-3c09-4c4b-9a1e-430ffe47f4c7 (AskUserQuestion answers).

## Gate 1 (asks before irreversible actions)
- Design: "Native + slim hook (Recommended)": native permissions.ask rules for plain forms, plus a slim PreToolUse hook (R8/R12/R14 detection) for the forms native rules miss. Replaces D52's "Hook only, test first".
- Build location: "Fresh folder". Build order: "Safety first (Recommended)".
- Live test: "Yes, run it (Recommended)". Switch-on: "Switch on both layers (Recommended)", after an exact-diff dialog.

## Gate 2 (decisions survive compaction, ADR-0009)
- Source: "Project decision files (Recommended)". Switch-on: "Switch on (Recommended)".

## Gate 3 (plan gate on ExitPlanMode, D119)
- Checks: "No open questions, Owner decision points, Accepted risks quote you, Keep old audit rules, apply the verification before completion skill in a way that memory allows".
- Build: "New plan_gate.py (Recommended)". Next step: "Live test, then switch on (Recommended)". Switch-on: "Switch on (Recommended)".

## Gate 4 (stop check, R7)
- Precondition (from the plan the owner approved): T1-R7 replay at 0 false fires (D117) before wiring.
- Switch-on: "Switch on (Recommended)". Claim word 'pass': "Add, then re-measure (Recommended)", the option text being: add 'pass'; rerun the 21 labels; "it only goes live if still 11/11 and 0 false alarms".

## Brain monitor (H12)
- Owner words: "Local only (Recommended)": extracts stay in ~/.guardrails-lean (never committed); the brain gets only counts and alarms.
- Alarms: "Gate failures, Unbacked approvals, Instruction drift, Block-rate summary".
- Rescan hooks: "Retire (Recommended)".
- Antigravity plan-gate parity rule: "Yes, draft it (Recommended)".
- Step 1: "Approve, build it (Recommended)".
- First alarm list: "(1) is real, (2) is real, (3) is real".
- Backing for an approval: "Dialog answers only (Recommended)".
- Wiring into the brain: "Wire it in (Recommended)": collect.mjs try block after the Antigravity handoff check, alarms added, weekly counts (asks, stop blocks, plan refusals) to the brief.

## Standing constraints quoted in the session
- "Never remove or weaken a guardrail or instruction without the owner's yes."
- "Test changes before going live."
- "Commit or push only when asked; no AI attribution; never run scripts/inject-global.*; keep the owner's email private."
