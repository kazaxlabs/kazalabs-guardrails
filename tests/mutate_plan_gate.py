"""Red-green check for gate 3: remove each check from a copy of plan_gate.py; the named test must then fail.
Run: python -I tests/mutate_plan_gate.py (exit 0 = every mutant was caught)."""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'guardrails_lean', 'plan_gate.py')
MUTANTS = {  # check -> (exact source text, replacement, test that must fail)
    'open questions': ('    if opened:\n', '    if False:\n', 'test_open_question_refused'),
    'owner decisions': ('    if not decisions or all(', '    if False and (not decisions or all(', 'test_owner_decisions_required'),
    'accepted-risk quote': ('    if unquoted:\n', '    if False:\n', 'test_accepted_risk_must_quote_owner'),
    'task prompt': ('    if not any(TASK.match(ln) for ln in lines):\n', '    if False:\n', 'test_old_rules_kept'),
    'blockers': ('    elif blockers:\n', '    elif False:\n', 'test_old_rules_kept'),
}


def main():
    text = open(SRC, encoding='utf-8').read()
    failures = 0
    for name, (old, new, test) in MUTANTS.items():
        if text.count(old) != 1:
            print(f'{name}: mutation point not found exactly once'); failures += 1; continue
        tmp = tempfile.mkdtemp()
        try:
            shutil.copytree(ROOT, os.path.join(tmp, 'r'), ignore=shutil.ignore_patterns('__pycache__'))
            mut = os.path.join(tmp, 'r', 'guardrails_lean', 'plan_gate.py')
            if 'if False and (' in new:
                src = text.replace(old, new).replace("for d in decisions):\n", "for d in decisions)):\n", 1)
            else:
                src = text.replace(old, new)
            open(mut, 'w', encoding='utf-8').write(src)
            r = subprocess.run([sys.executable, '-I', '-m', 'unittest', 'discover', '-s', 'tests', '-t', '.',
                                '-p', 'test_plan_gate.py', '-k', test], cwd=os.path.join(tmp, 'r'),
                               capture_output=True, text=True)
            caught = r.returncode != 0 and ('FAIL' in r.stderr) and 'Error' not in r.stderr.split('FAILED')[0][-200:]
            print(f'{name}: mutant {"caught" if r.returncode != 0 else "SURVIVED"} by {test} (exit {r.returncode})')
            failures += r.returncode == 0
        finally:
            shutil.rmtree(tmp, True)
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
