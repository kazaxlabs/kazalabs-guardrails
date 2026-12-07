# guardrails-lean state

Updated 2026-12-06. ALL FOUR GATES LIVE in ~/.claude/settings.json:
gate 1 irreversible-action ask (hook + 21 native ask rules), gate 2 decision index (SessionStart/PreCompact/
PostCompact), gate 3 plan gate (ExitPlanMode, D119), gate 4 stop check (Stop, T1-R7 11/11 and 0/10).
Backups: settings.json.bak-20261206-gate1..gate4, each taken just before its change. Rollback = copy one back.
Logs for the brain monitor: ~/.guardrails-lean/ask-log.jsonl, context-log.jsonl, stop-log.jsonl, plan-gate-errors.log.
Not yet observed in an interactive session: gate 1 prompt, a real compaction (gate 2), a plan exit (gate 3).
Known gap: gate 4 misses 'pass' (adding it broke the ceiling; owner's condition kept it out).
H12 monitor merged into brain main (09f703b). Review fixes R1-R8 done (tracker section R). Point 4 enforced by 9 native Edit ask rules.
Waiting on the owner: labels for the 16 alarms in ~/.guardrails-lean/approval-claims-review.md.
Owner words local only: ~/.guardrails-lean/owner-words.jsonl (2,433 rows); claim excerpts in approval-claims.jsonl.
Fixed: gate 3 tests polluted the real error log (renamed .test-pollution-20261206.log).
Next: commit (guardrails-lean git init; brain tools) only when the owner asks; observe gates 1-3 in a live session.
