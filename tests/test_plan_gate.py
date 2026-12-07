"""Tests for gate 3 (guardrails_lean.plan_gate). Self-authored: intent, not proof (EG-7). Each check is
red-green verified by tests/mutate_plan_gate.py (the check removed, its test must fail)."""
import io
import os
import json
import tempfile
import unittest
from unittest import mock

from guardrails_lean import plan_gate as gate

GOOD = """## Task prompt
Context: x. Task: y. Constraints: z. Inputs: a. Output: b, checked by `npm test` exit 0. Unknowns: none.

## Steps
1. Build it. Check: `npm test` exit 0.
2. Apply the settings diff. Check: diff shows only the hooks block.

## Owner decisions
- Step 2: owner approves the settings diff before it is applied.

## Accepted risks
- Slower first run: owner said "fine, ship it" (dialog 2026-12-06).

## Verdict: PASS
## Blockers
## Missing information
"""

ANSWERS = {'Accept the slower first run?': 'fine, ship it'}


def transcript(answers):
    fd, path = tempfile.mkstemp(suffix='.jsonl')
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        fh.write(json.dumps({'type': 'user', 'message': {'content': 'plan it'}}) + '\n')
        if answers:
            fh.write(json.dumps({'type': 'user', 'toolUseResult': {'answers': answers},
                                 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 'q', 'content': 'x'}]}})
                     + '\n')
    return path


def decide(plan, answers=ANSWERS):
    path = transcript(answers)
    try:
        with mock.patch.object(gate, 'OWNER_WORDS', path + '.none'):
            out = gate.handle({'tool_name': 'ExitPlanMode', 'tool_input': {'plan': plan}, 'transcript_path': path})
    finally:
        os.remove(path)
    return json.loads(out)['hookSpecificOutput'] if out else None


class Tests(unittest.TestCase):
    def assertRefused(self, plan, fragment, answers=ANSWERS):
        d = decide(plan, answers)
        self.assertIsNotNone(d, 'plan was let through')
        self.assertEqual(d['permissionDecision'], 'deny')
        self.assertIn(fragment, d['permissionDecisionReason'])
        return d

    def test_good_plan_passes(self):
        self.assertIsNone(decide(GOOD))
        self.assertIsNone(decide(GOOD.replace('PASS', 'CONDITIONAL')))

    def test_open_question_refused(self):
        self.assertRefused(GOOD + '\n- [MISSING: rollback trigger] - Ask: what aborts?\n', 'Open questions')
        self.assertRefused(GOOD.replace('Unknowns: none', 'Unknowns: [OPEN: host]'), '[OPEN: host]')

    def test_open_marker_inside_code_fence_refused(self):
        # Review fix (owner: "Harden plan gate"): a fence no longer hides an open question.
        self.assertRefused(GOOD + '\n```\nexample [MISSING: x]\n```\n', 'Open questions')

    def test_owner_decisions_required(self):
        plan = GOOD.replace('## Owner decisions\n- Step 2: owner approves the settings diff before it is applied.\n', '')
        self.assertRefused(plan, 'Owner decisions')
        self.assertRefused(GOOD.replace('- Step 2: owner approves the settings diff before it is applied.', '- none'),
                           'Owner decisions')

    def test_placeholder_owner_decision_refused(self):
        for ph in ('tbd', 'TODO', '?', 'later'):
            with self.subTest(ph=ph):
                self.assertRefused(GOOD.replace('Step 2: owner approves the settings diff before it is applied.', ph),
                                   'Owner decisions')

    def test_each_step_names_its_check(self):
        # Owner's 5th pick, made concrete: "Each step names its check (Recommended)".
        self.assertRefused(GOOD.replace(' Check: diff shows only the hooks block.', ''), 'Check:')
        self.assertRefused(GOOD.replace('Check: `npm test` exit 0.', 'Check:'), 'Check:')
        self.assertRefused(GOOD.replace('## Steps\n', '## Stages\n'), "'## Steps'")

    def test_accepted_risk_must_quote_owner(self):
        plan = GOOD.replace('owner said "fine, ship it" (dialog 2026-12-06)', 'agent judged it acceptable')
        self.assertRefused(plan, 'Accepted risks')
        self.assertIsNone(decide(GOOD.replace('owner said "fine, ship it"', 'owner said “fine, ship it”')))
        self.assertIsNone(decide(GOOD.replace(
            '- Slower first run: owner said "fine, ship it" (dialog 2026-12-06).', '- none')))

    def test_prose_accepted_risk_refused(self):
        plan = GOOD.replace('- Slower first run: owner said "fine, ship it" (dialog 2026-12-06).',
                            'The owner accepted data loss on rollback.')
        self.assertRefused(plan, 'Accepted risks')

    def test_risk_quote_must_match_a_dialog_answer(self):
        self.assertRefused(GOOD.replace('"fine, ship it"', '"abc def"'), 'dialog answer')
        self.assertRefused(GOOD, 'dialog answer', answers=None)

    def test_risk_quote_found_in_local_owner_words(self):
        fd, words = tempfile.mkstemp(suffix='.jsonl')
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            fh.write(json.dumps({'kind': 'answer', 'text': json.dumps({'q': 'Fine, ship it'})}) + '\n')
            fh.write(json.dumps({'kind': 'message', 'text': 'abc def'}) + '\n')
        path = transcript(None)
        try:
            with mock.patch.object(gate, 'OWNER_WORDS', words):
                ok = gate.handle({'tool_input': {'plan': GOOD}, 'transcript_path': path})
                typed = gate.handle({'tool_input': {'plan': GOOD.replace('"fine, ship it"', '"abc def"')},
                                     'transcript_path': path})
        finally:
            os.remove(path)
            os.remove(words)
        self.assertEqual(ok, '')
        self.assertIn('dialog answer', typed)  # a typed message does not count ("Dialog answers only")

    def test_old_rules_kept(self):
        self.assertRefused(GOOD.replace('## Task prompt', '## Summary'), 'No task prompt')
        d = self.assertRefused(GOOD.replace('## Verdict: PASS', ''), 'No audit')
        self.assertIn('Plan audit criteria', d.get('additionalContext', ''))
        self.assertRefused(GOOD.replace('PASS', 'FAIL'), 'FAIL')
        self.assertRefused(GOOD.replace('## Blockers\n', '## Blockers\n- Missing rollback.\n'), 'any blocker means FAIL')

    def test_all_failures_in_one_refusal(self):
        d = self.assertRefused('Just do it. [MISSING: x]', 'Open questions')
        for frag in ('Owner decisions', 'No task prompt', 'No audit', "'## Steps'"):
            self.assertIn(frag, d['permissionDecisionReason'])

    def test_main_fails_open_on_bad_input(self):
        # Writes to a temporary log: the real one feeds the brain monitor's red alarm.
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, 'errors.log')
            with mock.patch.object(gate, 'ERROR_LOG', log):
                for bad in (b'not json', b'', b'[1]'):
                    with self.subTest(bad=bad):
                        self.assertEqual(gate.main([], stdin=io.BytesIO(bad)), 0)
            with open(log, encoding='utf-8') as fh:
                self.assertEqual(len(fh.read().splitlines()), 3)


if __name__ == '__main__':
    unittest.main()
