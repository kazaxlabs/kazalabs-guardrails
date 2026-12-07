#!/usr/bin/env python3
"""Deterministic golden-fixture eval runner for guardrails_lean (stdlib only).

Runs every case in evals/golden/plan_gate_cases.jsonl through guardrails_lean.plan_gate.check_plan
and exits 0 only when 100% of golden expectations match.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from guardrails_lean.plan_gate import problems as check_plan  # noqa: E402


def main() -> int:
    golden = ROOT / "evals" / "golden" / "plan_gate_cases.jsonl"
    cases = [json.loads(line) for line in golden.read_text(encoding="utf-8").splitlines() if line.strip()]
    passed = 0
    failures = []

    for c in cases:
        issues, _ = check_plan(c["plan"])
        actual = "deny" if issues else "allow"
        if actual == c["expected"]:
            passed += 1
        else:
            failures.append((c["id"], c["expected"], actual, issues))

    total = len(cases)
    print(f"EVAL plan_gate_cases: {passed}/{total} passed (N={total})")
    for cid, exp, act, probs in failures:
        print(f"  FAIL {cid}: expected={exp} actual={act} problems={probs}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
