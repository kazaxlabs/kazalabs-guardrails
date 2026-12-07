# Deterministic Eval Harness (`evals/`)

Machine-gated evaluation runner for `guardrails_lean` detectors and plan-gate rules. Uses Python stdlib only so it runs in CI (`ubuntu-latest` + `windows-latest`) in under 2 seconds.

## Run
```bash
python evals/run_evals.py
```

## Golden Fixtures
- `evals/golden/plan_gate_cases.jsonl`: labelled `allow` / `deny` plan-exit cases enforcing D119 (`[MISSING]`/`[OPEN]`, `## Owner decisions`, quoted `## Accepted risks`, `Check:` step gates, audit header).

For LLM/agent prompt evaluations with external models, install `pip install -e ".[evals]"` (`inspect-ai`, `pytest`) and run against fixed golden fixtures with explicit `N` and pass thresholds.
