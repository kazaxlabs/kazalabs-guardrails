"""Lean guardrails, gate 3: PreToolUse on ExitPlanMode. Refuses a plan that breaks the owner's D119 rule.

Owner rulings 2026-12-06 (Claude Code dialog): enforce "No open questions, Owner decision points, Accepted risks
quote you, Keep old audit rules, apply the verification before completion skill in a way that memory allows"; build as
"New plan_gate.py (Recommended)". The fifth pick was made concrete by the owner as "Each step names its check
(Recommended)". Review fixes, owner: "Harden plan gate". The old plan_audit.py stays retired.

A plan leaves plan mode only when:
1. No open question is left: no [MISSING...] or [OPEN...] marker anywhere, code fences included (D119 point 2). This is
   stricter than the copied rubric, whose CONDITIONAL verdict allows [MISSING] items; the gate's rule wins.
2. An '## Owner decisions' section lists at least one real step where the owner rules before execution (point 3);
   placeholders (tbd, todo, ?, later, pending, none) do not count.
3. Every line under '## Accepted risks', list item or prose, is 'none' or quotes the owner (point 1), and every quote
   is found in one of the owner's dialog answers: this session's transcript, or ~/.guardrails-lean/owner-words.jsonl
   (kind 'answer'). Typed messages do not count (owner: "Dialog answers only (Recommended)").
3b. A '## Steps' section whose every item names its check after 'Check:' (the fifth pick).
4. Old audit rules (kept): a '## Task prompt' section, and a last '## Verdict: PASS' or '## Verdict: CONDITIONAL'
   line with no items under the '## Blockers' after it. A plan with no verdict gets the rubric
   (plan_auditor_prompt.md, copied unchanged from ~/.claude/hooks) as additionalContext.
All failures are reported in one refusal. Errors fail open with a line in ~/.guardrails-lean/plan-gate-errors.log,
so a broken gate cannot trap a session in plan mode. Off switch: PLAN_GATE=off.
"""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUBRIC = os.path.join(HERE, 'plan_auditor_prompt.md')
MAX_CONTEXT = 9800
ERROR_LOG = os.path.join(os.path.expanduser('~'), '.guardrails-lean', 'plan-gate-errors.log')
OWNER_WORDS = os.path.join(os.path.expanduser('~'), '.guardrails-lean', 'owner-words.jsonl')

FENCE = re.compile(r'^\s*(```|~~~)')
HEADING = re.compile(r'^\s*#{1,6}\s')
ITEM = re.compile(r'^\s*(\d+[.)]|[-*+])\s+(\S.*)$')
OPEN_MARK = re.compile(r'\[(?:MISSING|OPEN)\b[^\]]*\]', re.I)
QUOTE = re.compile(r'"[^"\n]{3,}"|“[^”\n]{3,}”|«[^»\n]{3,}»')
NONE_ITEM = re.compile(r'^\s*(?:none|n/a)\.?\s*$', re.I)
PLACEHOLDER = re.compile(r'^\s*(?:none|n/a|tbd|tba|todo|to be decided|later|pending|\?+|-+|\.\.\.|\u2026)\.?\s*$', re.I)
CHECK = re.compile(r'\bcheck:\s*\S', re.I)
QUOTED = re.compile(r'"([^"\n]{3,})"|\u201c([^\u201d\n]{3,})\u201d|\u00ab([^\u00bb\n]{3,})\u00bb')
VERDICT = re.compile(r'^\s*##\s*Verdict:\s*\**\s*(PASS|CONDITIONAL|FAIL)\b', re.I)
TASK = re.compile(r'^\s*##\s*Task prompt\b', re.I)
TASK_TEMPLATE = ("'## Task prompt' at the top: the request restated, one line each: Context, Task, Constraints, "
                 "Inputs, Output (and the check that proves it done), Unknowns (resolved with the owner, or 'none').")


def unfenced_lines(text):
    lines, inside = [], False
    for line in (text or '').splitlines():
        if FENCE.match(line):
            inside = not inside
            continue
        if not inside:
            lines.append(line)
    return lines


def section_items(lines, title):
    """List items of every '## <title>' section (None when no such heading)."""
    head = re.compile(r'^\s*##\s*' + re.escape(title) + r'\b', re.I)
    found, items, inside = False, [], False
    for line in lines:
        if HEADING.match(line):
            inside = bool(head.match(line))
            found = found or inside
            continue
        m = ITEM.match(line) if inside else None
        if m:
            items.append(m.group(2))
    return items if found else None


def section_lines(lines, title):
    """Every non-blank line of every '## <title>' section, list marker stripped (prose lines count too)."""
    head = re.compile(r'^\s*##\s*' + re.escape(title) + r'\b', re.I)
    out, inside = [], False
    for line in lines:
        if HEADING.match(line):
            inside = bool(head.match(line))
            continue
        if inside and line.strip():
            m = ITEM.match(line)
            out.append(m.group(2) if m else line.strip())
    return out


def norm(text):
    return ' '.join(re.sub(r'["\u201c\u201d\u00ab\u00bb]', '', str(text)).lower().split()).strip(' .,;:!')


def dialog_answers(transcript_path, owner_words=None):
    """Normalised dialog answers: this session's transcript plus the local owner-words file (answers only)."""
    found = []
    def take(answers):
        if isinstance(answers, dict):
            found.extend(norm(v) for v in answers.values() if isinstance(v, str))
    if transcript_path and os.path.isfile(transcript_path):
        with open(transcript_path, 'rb') as fh:
            for raw in fh:
                if b'"answers"' not in raw:
                    continue
                try:
                    rec = json.loads(raw)
                except ValueError:
                    continue
                take((rec.get('toolUseResult') or {}).get('answers'))
    path = OWNER_WORDS if owner_words is None else owner_words
    if os.path.isfile(path):
        with open(path, encoding='utf-8', errors='replace') as fh:
            for raw in fh:
                try:
                    rec = json.loads(raw)
                    if rec.get('kind') == 'answer':
                        take(json.loads(rec.get('text') or '{}'))
                except ValueError:
                    continue
    return [a for a in found if a]


def audit_state(lines):
    idx = [i for i, ln in enumerate(lines) if VERDICT.match(ln)]
    if not idx:
        return None, 0
    verdict = VERDICT.match(lines[idx[-1]]).group(1).upper()
    blockers = section_items(lines[idx[-1] + 1:], 'Blockers') or []
    return verdict, len(blockers)


def problems(plan, answers=()):
    """(list of failures, whether the rubric should be attached). answers: normalised owner dialog answers."""
    lines = unfenced_lines(plan)
    out, rubric = [], False
    opened = sorted({m.group(0) for ln in (plan or '').splitlines() for m in OPEN_MARK.finditer(ln)})
    if opened:
        out.append('Open questions are still in the plan: ' + ', '.join(opened[:8]) +
                   '. Put them to the owner in the question dialog first, then write the answers in (D119 point 2).')
    decisions = section_items(lines, 'Owner decisions')
    if not decisions or all(PLACEHOLDER.match(d) for d in decisions):
        out.append("No '## Owner decisions' section listing the steps where the owner rules before execution "
                   '(D119 point 3); placeholders such as tbd, todo, ? or later do not count.')
    steps = section_items(lines, 'Steps')
    if not steps:
        out.append("No '## Steps' section. List each step and name the check that proves it done after 'Check:' "
                   '(a command and its expected result, a file, or a measured value).')
    else:
        unchecked = [st for st in steps if not CHECK.search(st)]
        if unchecked:
            out.append(f"{len(unchecked)} step(s) do not name their check ('Check: ...'), for example: "
                       f'"{unchecked[0][:120]}". Each step says how it will be verified before it is called done.')
    risks = section_lines(lines, 'Accepted risks')
    unquoted = [r for r in risks if not NONE_ITEM.match(r) and not QUOTE.search(r)]
    if unquoted:
        out.append(f"{len(unquoted)} line(s) under '## Accepted risks' do not quote the owner's words, for example: "
                   f'"{unquoted[0][:120]}". Nothing is recorded as accepted by the owner without their words '
                   '(D119 point 1): quote them, or move the item back to an open question.')
    quotes = [next(g for g in m.groups() if g) for r in risks for m in QUOTED.finditer(r)]
    unmatched = [q for q in quotes if not any(norm(q) in a for a in answers)]
    if unmatched:
        out.append(f'{len(unmatched)} quote(s) under \'## Accepted risks\' are not in any of the owner\'s dialog answers, '
                   f'for example: "{unmatched[0][:120]}". Quote a dialog answer exactly, or ask the owner in the dialog '
                   '(typed messages do not count: "Dialog answers only").')
    if not any(TASK.match(ln) for ln in lines):
        out.append('No task prompt. Add ' + TASK_TEMPLATE)
    verdict, blockers = audit_state(lines)
    if verdict is None:
        out.append("No audit. Apply the plan audit criteria to the plan and end it with their output format, "
                   "starting with a '## Verdict:' line outside any code block.")
        rubric = True
    elif verdict == 'FAIL':
        out.append('The audit verdict is FAIL: fix the blockers and re-audit, or put them to the owner.')
    elif blockers:
        out.append(f"The audit says {verdict} but lists {blockers} item(s) under '## Blockers'; any blocker means FAIL.")
    return out, rubric


def handle(payload):
    ti = payload.get('tool_input') if isinstance(payload.get('tool_input'), dict) else {}
    plan = ti.get('plan') or ''
    path = ti.get('planFilePath') or ''
    if not plan and path and os.path.isfile(path):
        with open(path, encoding='utf-8', errors='replace') as fh:
            plan = fh.read()
    found, want_rubric = problems(plan, dialog_answers(payload.get('transcript_path')))
    if not found:
        return ''
    reason = 'guardrails-lean plan gate: this plan cannot leave plan mode yet.\n' + '\n'.join(
        f'{n}. {p}' for n, p in enumerate(found, 1))
    spec = {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': reason}
    if want_rubric and os.path.isfile(RUBRIC):
        with open(RUBRIC, encoding='utf-8') as fh:
            body = re.sub(r'<role>.*?</role>\s*', '', fh.read(), flags=re.S).strip()
        context = 'Plan audit criteria (guardrails-lean copy of plan_auditor_prompt.md):\n\n' + body
        if len(context) <= MAX_CONTEXT:
            spec['additionalContext'] = context
    return json.dumps({'hookSpecificOutput': spec})


def _log_error(message):
    try:
        os.makedirs(os.path.dirname(ERROR_LOG), exist_ok=True)
        with open(ERROR_LOG, 'a', encoding='utf-8') as fh:
            fh.write(time.strftime('%Y-%m-%dT%H:%M:%S') + ' ' + message + '\n')
    except OSError:
        pass


def main(argv=None, stdin=None):
    if os.environ.get('PLAN_GATE', '').strip().lower() == 'off':
        return 0
    try:
        data = (stdin if stdin is not None else sys.stdin.buffer).read()
        raw = data.decode('utf-8-sig') if isinstance(data, bytes) else data
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError('input is not a JSON object')
        out = handle(payload)
    except Exception as exc:  # fail open, with a trace
        _log_error(f'{type(exc).__name__}: {exc} (failed open: plan not checked)')
        return 0
    if out:
        sys.stdout.buffer.write(out.encode('utf-8'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
