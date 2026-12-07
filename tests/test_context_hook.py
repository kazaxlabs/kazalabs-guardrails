"""Tests for gate 2 (guardrails_lean.context_hook). Self-authored: intent, not proof (EG-7);
the real-data check runs the hook on the owner's records (tracker G2.3)."""
import io
import json
import os
import shutil
import tempfile
import unittest

from guardrails_lean import context_hook as hook

LOG = """# Decision log
## 2026-11-20
- **D1 - First choice.** Body. Status: decided.
- **D2 (2026-11-25): Second choice.** Owner: "yes". Status: open. Later. Status: decided
"""
ADR = """# ADR-0003: Use one ledger

- **Status:** Accepted, 2026-11-22
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='gl-ctx-')
        self.addCleanup(shutil.rmtree, self.root, True)
        self.repo = os.path.join(self.root, 'MyRepo')
        os.makedirs(os.path.join(self.repo, '.git'))
        os.makedirs(os.path.join(self.repo, 'docs', 'adr'))
        with open(os.path.join(self.repo, 'docs', 'decision-log.md'), 'w', encoding='utf-8') as fh:
            fh.write(LOG)
        with open(os.path.join(self.repo, 'docs', 'adr', 'ADR-0003-one-ledger.md'), 'w', encoding='utf-8') as fh:
            fh.write(ADR)
        self.brain = os.path.join(self.root, 'brain')
        dd = os.path.join(self.brain, 'projects', 'myrepo', 'decisions')
        os.makedirs(dd)
        with open(os.path.join(dd, 'b-1.json'), 'w', encoding='utf-8') as fh:
            json.dump({'id': 'b-1', 'question': 'Which host?', 'status': 'resolved',
                       'resolution': {'chosen': 'firebase', 'at': '2026-12-01T10:00:00Z'}}, fh)
        self.state = os.path.join(self.root, 'state')

    def run_event(self, event, cwd=None, **extra):
        p = {'hook_event_name': event, 'session_id': 's1', 'cwd': cwd or self.repo}
        p.update(extra)
        return hook.handle(p, self.brain, self.state)


class Tests(Base):
    def test_sessionstart_index_from_all_sources_newest_first(self):
        out, row = self.run_event('SessionStart', source='startup')
        ctx = json.loads(out)['hookSpecificOutput']['additionalContext']
        lines = ctx.splitlines()
        self.assertEqual(lines[0], hook.HEADER)
        self.assertEqual([ln.split(' | ')[0] for ln in lines[1:]], ['b-1', 'D2', 'ADR-0003', 'D1'])
        self.assertIn('D2 | Second choice | decided', ctx)
        self.assertIn('b-1 | Which host? | resolved: firebase', ctx)
        self.assertEqual(row['ids'], 4)

    def test_subfolder_reads_git_root(self):
        sub = os.path.join(self.repo, 'src')
        os.makedirs(sub)
        out, _ = self.run_event('SessionStart', cwd=sub)
        self.assertIn('ADR-0003', out)

    def test_no_decisions_prints_nothing(self):
        empty = os.path.join(self.root, 'empty')
        os.makedirs(empty)
        self.assertEqual(self.run_event('SessionStart', cwd=empty)[0], '')

    def test_precompact_then_postcompact_counts_dropped(self):
        out, _ = self.run_event('PreCompact', trigger='auto')
        self.assertTrue(out.startswith(hook.GUIDANCE))
        _, row = self.run_event('PostCompact', compact_summary='Kept D1 and ADR-0003 only.')
        self.assertEqual(sorted(row['dropped']), ['D2', 'b-1'])
        self.assertEqual(row['index_from'], 'precompact')

    def test_postcompact_missing_summary(self):
        _, row = self.run_event('PostCompact')
        self.assertFalse(row['summary_present'])
        self.assertEqual(row['dropped'], [])

    def test_cap(self):
        items = [{'id': f'D{i}', 'line': 'x' * 120, 'status': 'decided', 'time': f'2026-01-01T00:00:{i % 60:02d}'}
                 for i in range(200)]
        text, shown = hook.build_index(items)
        self.assertLessEqual(len(text), hook.CAP)
        self.assertIn('older decisions not shown', text)
        self.assertLess(len(shown), 200)

    def test_main_never_fails(self):
        for bad in (b'not json', b'', b'[1]'):
            with self.subTest(bad=bad):
                self.assertEqual(hook.main(['--state-dir', self.state], stdin=io.BytesIO(bad)), 0)


if __name__ == '__main__':
    unittest.main()
