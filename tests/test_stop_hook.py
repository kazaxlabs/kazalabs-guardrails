"""Hook-level tests for gate 4 (guardrails_lean.stop_hook): the decision functions are byte-identical to
kazalabs-guardrails 413f70f (whose own suite covers them); these cover the lean wrapper. Self-authored (EG-7)."""
import io
import json
import os
import shutil
import tempfile
import unittest

from guardrails_lean import stop_hook as hook


class Tests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='gl-stop-')
        self.addCleanup(shutil.rmtree, self.root, True)
        self.log = os.path.join(self.root, 'stop-log.jsonl')

    def transcript(self, tools):
        path = os.path.join(self.root, 't.jsonl')
        recs = [{'type': 'user', 'turnPromptId': 'p1', 'turnOrigin': 'human', 'message': {'content': 'go'}}]
        recs += [{'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': t, 'input': {}}]}}
                 for t in tools]
        recs.append({'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': 'All tests passed.'}]}})
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(''.join(json.dumps(r) + '\n' for r in recs))
        return path

    def run_hook(self, msg, tools=(), **extra):
        p = {'session_id': 's', 'prompt_id': 'p1', 'last_assistant_message': msg,
             'transcript_path': self.transcript(tools)}
        p.update(extra)
        out = hook.handle(p, self.log)
        return json.loads(out) if out else None

    def test_claim_without_check_blocks(self):
        d = self.run_hook('All tests passed.', tools=['Edit'])
        self.assertEqual(d['decision'], 'block')
        self.assertIn('guardrails-lean (stop check)', d['reason'])

    def test_claim_with_checking_tool_passes(self):
        self.assertIsNone(self.run_hook('All tests passed.', tools=['Edit', 'Bash']))

    def test_no_claim_passes(self):
        self.assertIsNone(self.run_hook('Here is the plan.', tools=[]))

    def test_stop_hook_active_never_blocks(self):
        self.assertIsNone(self.run_hook('All tests passed.', tools=[], stop_hook_active=True))

    def test_log_row_written(self):
        self.run_hook('All tests passed.', tools=['Edit'])
        with open(self.log, encoding='utf-8') as fh:
            row = json.loads(fh.readline())
        self.assertTrue(row['blocked'])
        self.assertEqual(row['hook'], 'R7')

    @unittest.expectedFailure
    def test_base_form_pass_is_a_claim(self):
        # Known gap (owner ruling 2026-12-06: add only if T1-R7 holds; it did not: 5 false fires on 'Pass' as a noun).
        self.assertIn('pass', [w.lower() for w in hook.split_claims('All tests pass.')[0]])

    def test_main_never_fails(self):
        for bad in (b'not json', b'', b'[1]'):
            with self.subTest(bad=bad):
                self.assertEqual(hook.main(['--log', self.log], stdin=io.BytesIO(bad)), 0)

    def test_failure_is_logged_for_the_monitor(self):
        # Review fix (owner: "Tighten monitor"): a fail-open leaves a trace the brain monitor reads (red alarm).
        from unittest import mock
        errs = os.path.join(self.root, 'stop-errors.log')
        with mock.patch.object(hook, 'ERROR_LOG', errs):
            self.assertEqual(hook.main(['--log', self.log], stdin=io.BytesIO(b'not json')), 0)
            self.assertEqual(hook.main(['--log', self.log], stdin=io.BytesIO(b'{}')), 0)
        with open(errs, encoding='utf-8') as fh:
            self.assertEqual(len(fh.read().splitlines()), 1)


if __name__ == '__main__':
    unittest.main()
