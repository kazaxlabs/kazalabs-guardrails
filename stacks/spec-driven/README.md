# Stack: Spec-Driven Engineering (`spec-driven`)

Kiro-style structured engineering loop compatible with `guardrails_lean/plan_gate.py` (Gate 3, D119):

```text
1. requirements.md  ->  2. design.md (ADRs + seams)  ->  3. tracker.md + state.md  ->  4. Code + Machine Gates
```

## Rules
- Every requirement in `requirements.md` uses a testable acceptance criterion (`WHEN <trigger> THE SYSTEM SHALL <behavior>`).
- Zero `[MISSING]` or `[OPEN]` markers may remain when submitting a plan to `plan_gate.py`.
- Every step in `tracker.md` names its deciding command (`Check: <command>`).
- Keep `state.md` updated at the top after each completed step so any agent (Claude Code or Antigravity) can resume cleanly.
