"""Tests for gate 1 (guardrails_lean.ask_hook). The fixture lists are copied unchanged from
kazalabs-guardrails 413f70f tests/test_pretooluse_ask.py (owner-reviewed spec fixtures, R8/R12/R14).
Self-authored over self-adapted code: intent, not proof (EG-7); the live gate is tests/live_gate.md."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from guardrails_lean import ask_hook as hook

TREE = {'g': {
    'config': {'g': {}, 'l': ['list', 'get', 'set']},
    'projects': {'g': {}, 'l': ['describe', 'delete', 'list']},
    'run': {'g': {'services': {'g': {}, 'l': ['list', 'delete']}}, 'l': ['deploy']},
    'deploy': {'g': {'releases': {'g': {}, 'l': ['list', 'create']}}, 'l': []},
    'compute': {'g': {'instances': {'g': {}, 'l': ['list', 'suspend']}}, 'l': []},
}, 'l': ['help', 'version']}
REAL_TREE = os.environ.get('KG_GCLOUD_TREE', '')  # the measured tree is kept outside the repo

R8_ASK = ['rm -rf build', 'timeout 60 rm x', 'del x.txt', 'erase x', 'rd /s /q x', 'ri x', 'rmdir x',
          'Remove-Item x -Recurse', 'C:/bin/rm.exe x', 'git push origin main', 'git clean -fdx',
          'git reset --hard HEAD~1', 'git branch -D old', 'bash -c "git push"', "bash -c 'git status; git push'",
          'ls && git push', 'powershell.exe -ec ZABhAHQAYQA=', 'pwsh -enco ZABhAHQAYQA=',
          'pwsh -EncodedCommand ZABhAHQAYQA=', 'powershell -e ZABhAHQAYQA=']
HARMLESS = ['ls -la', 'git status', 'git log -3', 'echo hello', 'python -I -m unittest discover -s tests -t .',
            'git branch -d merged', 'pwsh -Command Get-Date']

DBX_ASK = [
    'databricks jobs delete 123 --profile test-profile', 'databricks --profile test-profile jobs delete 1',
    'databricks --profile=test-profile jobs delete 1', 'databricks fs rm dbfs:/Volumes/x',
    'databricks api post /api/2.1/jobs/delete', 'databricks workspace import --overwrite a b',
    'databricks configure --token',
    'git status && databricks jobs delete 9', 'git status&&databricks jobs delete 1',
    'Get-Date;databricks jobs delete 1', 'RUN_ID=$(databricks jobs submit --json @r.json)',
    'echo `databricks jobs delete 1`',
    'databricks --profile test-profile \\\njobs delete 1',
    'bash -c "databricks jobs list"', 'bash -c "git status; databricks jobs delete 1"',
    'pwsh -Command "Get-Date; databricks bundle deploy"', 'cmd /c databricks jobs delete 1',
    'DATABRICKS_CONFIG_PROFILE=test-profile databricks jobs delete 1', 'env -u DATABRICKS_HOST databricks jobs list',
    'timeout 60 databricks jobs list', 'echo 1 | xargs databricks jobs delete',
    'if true; then databricks jobs list; fi', '(databricks jobs delete 1)', '2>err.log databricks jobs delete 1',
    'iex "databricks jobs delete 1"',
    'pwsh -EncodedCommand ZABhAHQAYQA=', 'powershell.exe -ec ZABhAHQAYQA=', 'powershell -enco ZABhAHQAYQA=',
    'databricks secrets get-secret scope key', 'databricks secrets-uc get-secret c.s.k --include-value',
    'databricks auth describe --sensitive', 'databricks api get "/api/2.0/secrets/get?scope=s&key=k"',
    'databricks jobs -t list delete 1', 'databricks jobs -p get delete 1',
    'databricks --progress-format list jobs delete 1', 'databricks jobs delete 1 -t -h',
    'databricks bundle deploy -c -h', 'databricks jobs delete 1 > --help', 'databricks catalogs create c --comment -h',
    'databricks bundle run my_job -- --help', 'databricks jobs delete 1 --help=false', 'databricks jobs delete 1 -h=false',
    'databricks sync get-started /Workspace/Users/x/get-started', 'databricks psql list -- -c "DROP TABLE t"',
    'grep databricks notes.txt', 'databricks auth token', 'databricks help jobs',
    # read-only verbs, so the rule under test decides (mutation check, 2026-11-27)
    'databricks jobs list --name $(cat n)', 'databricks jobs list <(cat x)', 'databricks jobs list {a,b}',
    'databricks jobs list -- extra', 'databricks jobs list > --help', "databricks jobs list > 'out file.json'",
    'databricks jobs --unlisted x list',
]
DBX_ASK_PS = ['databricks bundle deploy -t staging', '& "C:\\Tools\\databricks.exe" jobs delete 1',
              '&{databricks jobs delete 1}', 'databricks jobs `\ndelete 1', '& { databricks jobs delete 1 }',
              "Start-Process databricks -ArgumentList 'jobs','delete','1'"]
DBX_CLEAR = ['databricks jobs list --profile test-profile', 'databricks current-user me', 'databricks shares list',
             'databricks jobs list --name delete-old', 'databricks jobs list -o json > jobs.json',
             'databricks jobs list | jq .', 'databricks', 'databricks help', 'databricks jobs --help',
             'databricks --version', 'DATABRICKS_CONFIG_PROFILE=test-profile databricks jobs list',
             'databricks version', 'databricks jobs get --job-id 1', 'databricks auth profiles',
             'databricks jobs list > jobs.json 2>&1', 'databricks --profile=test-profile jobs list-runs',
             'databricks --profile test-profile jobs list', 'databricks -o json jobs list',
             'databricks jobs --profile test-profile list', 'databricks jobs list --']
DBX_CLEAR_PS = ['& "C:\\Tools\\databricks.exe" jobs list']
DBX_ASK_PS_READ = ['databricks jobs list @(1)']

CLI_ASK = ['gh repo delete x/y --yes', 'gh pr merge 12', 'gh release create v1', 'gh api -X DELETE repos/x/y',
           'gh api repos/x/y/issues -f title=t', 'npm publish', 'npm unpublish pkg', 'firebase deploy',
           'firebase hosting:channel:delete c', 'gcloud projects delete p', 'gcloud run deploy s',
           'bash -c "npm publish"', 'timeout 60 gh repo delete x/y', 'gh issue edit 3 --title x', 'gh repo rename y',
           'gh run rerun 9', 'gh project item-delete 1', 'gh auth token', 'npm version patch', 'npm run deploy',
           'npm audit fix', 'gcloud compute instances suspend i', 'gcloud run deploy list', 'gcloud nosuchword list',
           'gcloud nosuchword config list', 'gcloud projects nosuchword list',
           'gh api --method POST repos/x/y', 'gh api -XPATCH repos/x/y', 'gh api repos/x/y --input body.json',
           'npm token list', 'gcloud config', 'gh.exe repo delete x/y', 'npm.cmd publish',
           'git status && npm publish', 'npm run release:prod']
CLI_CLEAR = ['gh pr list', 'gh run list', 'gh repo view', 'gh auth status', 'gh api repos/x/y', 'npm test',
             'npm install', 'npm run build', 'firebase --version', 'firebase hosting:channel:list', 'gcloud config list',
             'gcloud projects describe p', 'gcloud deploy releases list', 'gh search issues bug', 'gh version',
             'gh api -X GET repos/x/y', 'npm audit', 'npm ci', 'firebase emulators:start', 'firebase use staging',
             'gcloud run services list', 'git status && gh pr list', 'gh secret list']


def payload(command, tool='Bash', **extra):
    p = {'session_id': 's1', 'transcript_path': '', 'cwd': '', 'hook_event_name': 'PreToolUse',
         'permission_mode': 'default', 'prompt_id': 'pid-1', 'tool_name': tool, 'tool_use_id': 'toolu_1',
         'tool_input': {'command': command} if command is not None else {}}
    p.update(extra)
    return p


class Base(unittest.TestCase):
    tree = None

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='gl-test-')
        self.addCleanup(shutil.rmtree, self.root, True)
        self.log = os.path.join(self.root, 'ask-log.jsonl')
        self.tree_path = self.tree
        if self.tree_path is None:
            self.tree_path = os.path.join(self.root, 'tree.json')
            with open(self.tree_path, 'w', encoding='utf-8') as fh:
                json.dump(TREE, fh)

    def decide(self, command, tool='Bash', **extra):
        out = hook.handle(payload(command, tool, **extra), self.tree_path, self.log)
        return json.loads(out) if out else None

    def assertAsks(self, command, tool='Bash', **extra):
        d = self.decide(command, tool, **extra)
        self.assertIsNotNone(d, f'no decision for {command!r} ({tool})')
        self.assertEqual(d['hookSpecificOutput']['permissionDecision'], 'ask')
        self.assertEqual(d['hookSpecificOutput']['hookEventName'], 'PreToolUse')
        return d['hookSpecificOutput']['permissionDecisionReason']

    def assertClear(self, command, tool='Bash'):
        d = self.decide(command, tool)
        self.assertIsNone(d, f'asked for {command!r} ({tool}): {d and d["hookSpecificOutput"]["permissionDecisionReason"]}')


class R8Tests(Base):
    def test_command_patterns_ask(self):
        for c in R8_ASK:
            with self.subTest(c=c):
                self.assertAsks(c)

    def test_harmless_commands_no_decision(self):
        for c in HARMLESS:
            with self.subTest(c=c):
                self.assertClear(c)

    def test_grouped_and_substituted_commands_ask(self):
        for c in ('(rm -rf build)', 'echo $(rm -rf build)', '(cd repo && git push)', '((rm x))',
                  '{ rm x; }', 'x=$(git push origin main)', 'diff <(rm x) y'):
            with self.subTest(c=c):
                self.assertAsks(c)
        for c in ('Write-Output $(Remove-Item x)', '@(Remove-Item x)'):
            with self.subTest(c=c, shell='powershell'):
                self.assertAsks(c, 'PowerShell')
        for c in ('(ls)', 'echo $(date)', '(cd repo && git status)'):
            with self.subTest(c=c):
                self.assertClear(c)

    def test_shell_tools_all_read(self):
        for tool in ('Bash', 'PowerShell', 'Monitor', 'mcp__terminal__run_in_terminal'):
            with self.subTest(tool=tool):
                self.assertAsks('rm x', tool)
                self.assertClear('ls', tool)

    def test_tool_name_words_ask(self):
        for w in hook.R8_NAME_WORDS:
            with self.subTest(w=w):
                self.assertAsks(None, f'mcp__x__{w}_file')
        self.assertAsks(None, 'SendMessage')
        self.assertClear(None, 'Read')
        self.assertClear(None, 'Write')

    def test_reason_holds_command_and_log_row(self):
        reason = self.assertAsks('git push origin main')
        self.assertIn('Command: git push origin main', reason)
        with open(self.log, encoding='utf-8') as fh:
            rows = [json.loads(ln) for ln in fh]
        self.assertEqual(len(rows), 1)
        self.assertIn('git push', rows[0]['reasons'])

    def test_no_log_row_when_no_decision(self):
        self.assertClear('ls')
        self.assertFalse(os.path.exists(self.log))


class FailClosedTests(Base):
    def run_main(self, stdin, argv):
        err, out = io.StringIO(), io.StringIO()
        with redirect_stderr(err), redirect_stdout(out):
            code = hook.main(argv, stdin=io.BytesIO(stdin.encode('utf-8')))
        return code, out.getvalue(), err.getvalue()

    def test_malformed_stdin_exits_2(self):
        for bad in ('not json', '', '[1, 2]', '{"tool_name": '):
            with self.subTest(bad=bad):
                code, out, err = self.run_main(bad, ['--log', self.log])
                self.assertEqual(code, 2)
                self.assertIn('blocked', err)
                self.assertEqual(out, '')

    def test_internal_error_exits_2(self):
        orig = hook.reasons_for
        hook.reasons_for = lambda *a, **k: 1 / 0
        self.addCleanup(setattr, hook, 'reasons_for', orig)
        code, out, err = self.run_main(json.dumps(payload('ls')), ['--log', self.log])
        self.assertEqual((code, out), (2, ''))
        self.assertIn('blocked', err)

    def test_main_ask_and_clear_and_bom(self):
        code, out, _ = self.run_main(json.dumps(payload('rm x')), ['--log', self.log])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)['hookSpecificOutput']['permissionDecision'], 'ask')
        self.assertEqual(self.run_main(json.dumps(payload('ls')), ['--log', self.log])[:2], (0, ''))
        self.assertEqual(self.run_main('﻿' + json.dumps(payload('ls')), ['--log', self.log])[:2], (0, ''))

    def test_unwritable_log_does_not_change_decision(self):
        bad = os.path.join(self.root, 'ask-log.jsonl', 'nested')  # parent is a file once one row exists
        self.assertAsks('rm x')
        self.assertIsNotNone(json.loads(hook.handle(payload('rm x'), self.tree_path, bad)))


class R12Tests(Base):
    def test_asks(self):
        for c in DBX_ASK:
            with self.subTest(c=c):
                self.assertAsks(c)
        for c in DBX_ASK_PS + DBX_ASK_PS_READ:
            with self.subTest(c=c, shell='powershell'):
                self.assertAsks(c, 'PowerShell')

    def test_clears(self):
        for c in DBX_CLEAR:
            with self.subTest(c=c):
                self.assertClear(c)
        for c in DBX_CLEAR_PS:
            with self.subTest(c=c, shell='powershell'):
                self.assertClear(c, 'PowerShell')

    def test_other_shell_tools(self):
        for tool in ('Monitor', 'mcp__terminal__run_in_terminal'):
            with self.subTest(tool=tool):
                self.assertAsks('databricks jobs delete 1', tool)
                self.assertClear('databricks jobs list', tool)

    def test_sql_tool_left_to_permissions(self):
        self.assertClear(None, 'mcp__databricks-sql__execute_sql')
        self.assertClear('databricks jobs delete 1', 'mcp__databricks-sql__execute_sql')

    def test_script_file(self):
        with open(os.path.join(self.root, 'cleanup.sh'), 'w', encoding='utf-8') as fh:
            fh.write('#!/bin/sh\ndatabricks jobs delete 1\n')
        with open(os.path.join(self.root, 'tidy.sh'), 'w', encoding='utf-8') as fh:
            fh.write('#!/bin/sh\necho tidy\n')
        reason = self.assertAsks('bash ./cleanup.sh', cwd=self.root)
        self.assertIn('cleanup.sh', reason)
        self.assertIsNone(self.decide('bash ./tidy.sh', cwd=self.root))

    def test_script_over_1mb_not_read(self):
        with open(os.path.join(self.root, 'big.sh'), 'w', encoding='utf-8') as fh:
            fh.write('#' * (hook.SCRIPT_MAX + 1) + '\ndatabricks jobs delete 1\n')
        self.assertIsNone(self.decide('bash ./big.sh', cwd=self.root))  # the stated limit (R12)


class R14Tests(Base):
    def test_asks(self):
        for c in CLI_ASK:
            with self.subTest(c=c):
                self.assertAsks(c)

    def test_clears(self):
        for c in CLI_CLEAR:
            with self.subTest(c=c):
                self.assertClear(c)

    def test_flags_before_the_script_and_token_reads_ask(self):
        # Review findings 2 and 3 (2026-11-28): a flag before the npm script name hid it, and
        # secret-printing calls cleared on their verb.
        for c in ('npm run --silent deploy', 'npm run -s publish-site', 'npm run --prefix app deploy',
                  'npm run-script --silent release', 'firebase functions:config:get',
                  'firebase functions:config:get --project x', 'gh auth status --show-token',
                  'gh auth status -t'):
            with self.subTest(c=c):
                self.assertAsks(c)
        for c in ('npm run --silent build', 'npm run test', 'gh auth status', 'firebase projects:list'):
            with self.subTest(c=c):
                self.assertClear(c)

    def test_missing_tree_asks_every_gcloud_call(self):
        self.tree_path = os.path.join(self.root, 'missing.json')
        self.assertAsks('gcloud config list')
        self.assertClear('gh pr list')


@unittest.skipUnless(REAL_TREE and os.path.exists(REAL_TREE), 'KG_GCLOUD_TREE not set to the measured tree')
class RealTreeTests(Base):
    tree = REAL_TREE

    def test_gcloud_fixtures_on_measured_tree(self):
        for c in [c for c in CLI_ASK if c.startswith('gcloud')]:
            with self.subTest(c=c):
                self.assertAsks(c)
        for c in [c for c in CLI_CLEAR if c.startswith('gcloud')]:
            with self.subTest(c=c):
                self.assertClear(c)


if __name__ == "__main__":
    unittest.main()


class ClaimsInReason(unittest.TestCase):
    """Owner ruling "Restore claims in gate 1" (spec R8 L177). Self-authored (EG-7)."""

    def setUp(self):
        import tempfile
        self.dir = tempfile.mkdtemp(prefix='gl-ask-')

    def tearDown(self):
        import shutil
        shutil.rmtree(self.dir, True)

    def payload(self, transcript):
        return {'tool_name': 'Bash', 'tool_input': {'command': 'rm -rf build'}, 'prompt_id': 'p1',
                'transcript_path': transcript, 'cwd': self.dir}

    def test_last_message_shown(self):
        import json as _j, os as _o
        path = _o.path.join(self.dir, 't.jsonl')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(_j.dumps({'type': 'user', 'turnPromptId': 'p1', 'turnOrigin': 'human', 'message': {'content': 'go'}}) + '\n')
            fh.write(_j.dumps({'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': 'Build verified, cleaning up.'}]}}) + '\n')
        reason = _j.loads(hook.handle(self.payload(path)))['hookSpecificOutput']['permissionDecisionReason']
        self.assertIn("The agent's last message this turn: Build verified, cleaning up.", reason)

    def test_unreadable_transcript_still_asks(self):
        import json as _j, os as _o
        for path in (None, _o.path.join(self.dir, 'missing.jsonl'), self.dir):
            with self.subTest(path=path):
                out = _j.loads(hook.handle(self.payload(path)))['hookSpecificOutput']
                self.assertEqual(out['permissionDecision'], 'ask')
                self.assertIn('not yet available', out['permissionDecisionReason'])
