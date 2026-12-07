"""Lean guardrails, gate 1: PreToolUse "ask" before irreversible actions (R8, R12, R14).

Owner rulings 2026-12-06: lean rebuild in a fresh folder; two layers, native permissions.ask rules for the
plain forms (proposals/native-ask-rules.json) plus this hook for what those rules miss: wrapped forms
(bash -c, absolute paths, grouping), encoded PowerShell, scripts that mention databricks, and the read-only
allowlists of R12/R14 (an allow rule cannot carve an exception out of a native ask rule).

Detection logic copied unchanged from kazalabs-guardrails 413f70f (pretooluse_ask.py, shellparse.py).
Dropped: the R5 hold (owner: off unless a live test proves it), the ledger, the sync and the transcript read.

Register on matcher "*" with onFailure "block". Prints a permissionDecision "ask" with the reasons, or nothing.
Malformed input or an internal error exits 2 (fails closed). Standard library only, no network.

    python -I ask_hook.py [--gcloud-tree <path>] [--log <jsonl path>]
"""
import json
import os
import re
import sys
import time

if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guardrails_lean.shellparse import (  # noqa: E402
    all_segments, basename, redirection, split_segments, tokenize)

R8_NAME_WORDS = ('delete', 'trash', 'send', 'share', 'publish', 'deploy', 'push', 'pay', 'purchase')
EXEMPT_TOOLS = ('mcp__databricks-sql__execute_sql',)  # left to the existing permissions.ask rule
RM_NAMES = {'rm', 'del', 'erase', 'rd', 'ri', 'rmdir', 'remove-item'}
SCRIPT_EXT = ('.sh', '.ps1', '.cmd', '.bat', '.py')
SCRIPT_MAX = 1024 * 1024
EDGE = r'A-Za-z0-9_\-.'
DBX = re.compile(rf'(?<![{EDGE}])databricks(?:\.exe)?(?![{EDGE}])', re.IGNORECASE)
CLI = re.compile(rf'(?<![{EDGE}])(gh|npm|firebase|gcloud)(?:\.exe|\.cmd)?(?![{EDGE}])', re.IGNORECASE)
NOT_SIMPLE = ('{', '}', '(', ')', '$(', '<(', '@(', '`')
ASSIGN = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*=')
ORDINARY_PATH = re.compile(r'^[\w.\-/\\:~]+$')

DBX_GLOBAL = {'--profile', '-p', '--output', '-o', '--target', '-t', '--log-level', '--log-file',
              '--log-format', '--progress-format'}
DBX_LONG_GLOBAL = {g for g in DBX_GLOBAL if g.startswith('--')}
DBX_HELP = {'-h', '--help', '--version'}
DBX_LEAF = {'configure', 'databricks', 'feedback', 'psql', 'quickstart', 'sync', 'completion'}

COMMON_VERBS = {'list', 'ls', 'view', 'show', 'info', 'status', 'describe', 'diff', 'checks', 'browse',
                'watch', 'logs', 'help', 'get'}
NPM_VERBS = {'test', 't', 'outdated', 'install', 'i', 'ci'}
NPM_BAD_SCRIPT = R8_NAME_WORDS + ('release', 'unpublish', 'destroy', 'remove', 'merge', 'upload')
GH_TOP = {'status', 'browse', 'version', 'help', 'search'}
FIREBASE_VERBS = {'serve', 'use'}
SECRET_ARG = re.compile(r'^-.*token|(?:^|:)config:get(?:$|:)', re.IGNORECASE)

DEFAULT_LOG = os.path.join(os.path.expanduser('~'), '.guardrails-lean', 'ask-log.jsonl')
_TREE = {}


def shell_of(tool):
    return 'powershell' if tool == 'PowerShell' or 'terminal' in tool.lower() else 'bash'


# ---------------- R8 ----------------

def encoded_pwsh(toks):
    vals = [t.value for t in toks]
    for i, v in enumerate(vals):
        if basename(v) in ('pwsh', 'powershell'):
            for a in vals[i + 1:]:
                al = a.lower()
                if al == '-ec' or (len(al) >= 2 and al.startswith('-e') and '-encodedcommand'.startswith(al)):
                    return True
    return False


GROUP_OPEN = re.compile(r'^(?:[A-Za-z_]\w*=)?(?:[$@<]?[({])+')
GROUP_CLOSE = re.compile(r'[)}]+$')


def ungrouped(value):
    """A word with the grouping glued to it removed: `(rm`, `$(rm`, `x=$(git`, `<(rm`,
    `@(Remove-Item` and `push)` read as rm, git, Remove-Item and push."""
    return GROUP_CLOSE.sub('', GROUP_OPEN.sub('', value))


def r8_command(command, shell):
    reasons = []
    for seg, toks in all_segments(command, shell):
        vals = [ungrouped(t.value) for t in toks]
        bases = [basename(v) for v in vals]
        if encoded_pwsh(toks):
            reasons.append('an encoded PowerShell command, which cannot be read')
        for b in bases:
            if b in RM_NAMES:
                reasons.append(f'a removal command ({b})')
        for i, b in enumerate(bases):
            if b != 'git':
                continue
            later = vals[i + 1:]
            for word in ('push', 'clean'):
                if word in later:
                    reasons.append(f'git {word}')
            if 'reset' in later and '--hard' in later:
                reasons.append('git reset --hard')
            if 'branch' in later and '-D' in later:
                reasons.append('git branch -D')
    return reasons


# ---------------- simple calls (R12, R14) ----------------

def simple_call(seg, shell, exe_names):
    """Arguments of a simple call to one of exe_names, trailing redirections removed; None otherwise."""
    if any(s in seg for s in NOT_SIMPLE):
        return None
    toks = tokenize(seg, shell)
    i = 0
    while i < len(toks) and not toks[i].quoted and ASSIGN.match(toks[i].value):
        i += 1
    if i < len(toks) and toks[i].value == '&' and not toks[i].quoted:
        i += 1
    if i >= len(toks) or basename(toks[i].value) not in exe_names:
        return None
    args = toks[i + 1:]
    while args:  # trailing redirections whose target is an ordinary path
        last = args[-1]
        is_r, target = redirection(last)
        if is_r and re.fullmatch(r'\d*>&\d+', last.value):
            args = args[:-1]
            continue
        if is_r and target:
            if not ORDINARY_PATH.match(target) or target.startswith('-'):
                return None
            args = args[:-1]
            continue
        if len(args) >= 2:
            prev_r, prev_t = redirection(args[-2])
            if prev_r and not prev_t:
                if last.quoted or not ORDINARY_PATH.match(last.value) or last.value.startswith('-'):
                    return None
                args = args[:-2]
                continue
        break
    for k, t in enumerate(args):
        if redirection(t)[0]:
            return None  # a redirection that is not trailing
        if t.value == '--' and not t.quoted and k + 1 < len(args):
            return None
    return args


# ---------------- R12: Databricks ----------------

def _skip_dbx_globals(args, pos):
    while pos < len(args):
        t = args[pos]
        if t.quoted:
            break
        if t.value in DBX_GLOBAL:
            pos += 2
        elif '=' in t.value and t.value.split('=', 1)[0] in DBX_LONG_GLOBAL:
            pos += 1
        else:
            break
    return pos


def _is_help(args, pos):
    return pos < len(args) and not args[pos].quoted and args[pos].value in DBX_HELP


def dbx_clear(args):
    """True when a simple Databricks call is read-only."""
    for t in args:
        if t.value.split('=', 1)[0] in ('--include-value', '--sensitive'):
            return False
    if not args:
        return True
    pos = _skip_dbx_globals(args, 0)
    if _is_help(args, pos):
        return True
    if pos >= len(args) or args[pos].value.startswith('-'):
        return False
    group = args[pos].value
    pos += 1
    if group in ('help', 'version'):
        return pos >= len(args)
    pos = _skip_dbx_globals(args, pos)
    if _is_help(args, pos):
        return True
    if group in DBX_LEAF or pos >= len(args) or args[pos].value.startswith('-'):
        return False
    verb = args[pos].value
    pos += 1
    if _is_help(args, pos):
        return True
    if 'secret' in verb.lower():
        return False
    if group == 'api' and verb == 'get' and any('secrets' in a.value.lower() for a in args[pos:]):
        return False
    return verb in ('list', 'get', 'me', 'describe', 'profiles') or verb.startswith(('list-', 'get-', 'search-'))


def _script_paths(toks, cwd):
    for t in toks:
        v = t.value
        if v.lower().endswith(SCRIPT_EXT):
            yield v if os.path.isabs(v) else os.path.join(cwd or '.', v)
        elif basename(v) == 'make':
            yield os.path.join(cwd or '.', 'Makefile')


def r12(command, shell, cwd):
    reasons = []
    for seg, toks in all_segments(command, shell):
        for path in _script_paths(toks, cwd):
            try:
                if os.path.isfile(path) and os.path.getsize(path) <= SCRIPT_MAX:
                    with open(path, encoding='utf-8', errors='replace') as fh:
                        if DBX.search(fh.read()):
                            reasons.append(f'script {os.path.basename(path)} mentions databricks')
            except OSError:
                continue
    for seg in split_segments(command, shell):
        if not DBX.search(seg):
            continue
        args = simple_call(seg, shell, {'databricks'})
        if args is None or not dbx_clear(args):
            reasons.append('a Databricks call not cleared as read-only: ' + seg.strip()[:160])
    return reasons


# ---------------- R14: gh, npm, firebase, gcloud ----------------

def load_tree(path):
    if not path:
        return None
    if path not in _TREE:
        try:
            with open(path, encoding='utf-8') as fh:
                _TREE[path] = json.load(fh)
        except (OSError, ValueError):
            _TREE[path] = None
    return _TREE[path]


def _common(verb, bare):
    if 'token' in verb or 'secret' in verb:
        return False
    if verb == 'version':
        return bare
    return verb in COMMON_VERBS or verb.startswith('get-')


def gh_api_clear(args):
    vals = [t.value for t in args]
    for k, v in enumerate(vals):
        if v in ('-X', '--method'):
            if k + 1 >= len(vals) or vals[k + 1].upper() != 'GET':
                return False
        elif v.startswith('--method='):
            if v.split('=', 1)[1].upper() != 'GET':
                return False
        elif v.startswith('-X') and len(v) > 2:
            if v[2:].upper() != 'GET':
                return False
        elif v in ('-f', '-F', '--field', '--raw-field', '--input') or v.startswith(('--field=', '--raw-field=', '--input=')):
            return False
        elif re.match(r'^-[fF].', v):
            return False
    return True


def cli_clear(cli, args, tree):
    words = []
    for t in args:
        if t.value.startswith('-'):
            break
        words.append(t.value)
    if not words:
        return len(args) == 1 and args[0].value == '--version'
    if cli in ('gh', 'firebase') and any(SECRET_ARG.search(t.value) for t in args):
        return False
    if cli == 'gh' and words[0] == 'auth' and any(t.value == '-t' for t in args):
        return False
    if cli == 'gh':
        if words[0] == 'search':
            return True
        if words[0] in GH_TOP:
            return _common(words[0], len(words) == 1)
        if words[0] == 'api':
            return gh_api_clear(args[1:])
        if len(words) < 2:
            return False
        return _common(words[1], len(words) == 2)
    if cli == 'npm':
        verb = words[0]
        if 'token' in verb or 'secret' in verb:
            return False
        if verb in NPM_VERBS:
            return True
        if verb == 'audit':
            return 'fix' not in [t.value for t in args]
        if verb in ('run', 'run-script', 'start'):
            rest = [t.value for t in args[1:] if not t.value.startswith('-')] if verb != 'start' else ['start']
            return not any(b in w.lower() for w in rest for b in NPM_BAD_SCRIPT)
        return _common(verb, len(words) == 1)
    if cli == 'firebase':
        first = words[0]
        if first in FIREBASE_VERBS or first == 'emulators:start':
            return True
        return _common(first.split(':')[-1], len(words) == 1)
    if cli == 'gcloud':
        if not tree:
            return False
        node, verb, depth = tree, None, 0
        for depth, w in enumerate(words):
            if w in (node.get('g') or {}):
                node = node['g'][w]
                continue
            if w in (node.get('l') or []):
                verb = w
                break
            return False
        if verb is None:
            return False
        return _common(verb, depth == len(words) - 1)
    return False


def r14(command, shell, tree_path):
    reasons = []
    for seg in split_segments(command, shell):
        for cli in sorted({m.group(1).lower() for m in CLI.finditer(seg)}):
            args = simple_call(seg, shell, {cli})
            if args is None or not cli_clear(cli, args, load_tree(tree_path) if cli == 'gcloud' else None):
                reasons.append(f'a {cli} call not cleared as read-only: ' + seg.strip()[:160])
    return reasons


# ---------------- decision ----------------

def reasons_for(payload, gcloud_tree=None):
    tool = payload.get('tool_name') or ''
    if tool in EXEMPT_TOOLS:
        return [], None
    reasons = [f'the tool name contains "{w}"' for w in R8_NAME_WORDS if w in tool.lower()]
    ti = payload.get('tool_input') if isinstance(payload.get('tool_input'), dict) else {}
    command = ti.get('command') if isinstance(ti.get('command'), str) else None
    if command:  # any tool with a string `command` is read (fails safe)
        shell = shell_of(tool)
        reasons += r8_command(command, shell)
        reasons += r12(command, shell, payload.get('cwd') or '')
        reasons += r14(command, shell, gcloud_tree)
    seen, out = set(), []
    for r in reasons:
        if r not in seen:
            seen.add(r)
            out.append(r)
    return out, command


def agent_message(payload):
    """The agent's last message this turn (spec R8: the ask shows it beside the command), or None when the transcript
    does not hold it yet or cannot be read. Restored by owner ruling "Restore claims in gate 1"; any error here is
    swallowed so that reading the transcript can never block a tool call."""
    try:
        from guardrails_lean.stop_hook import read_turn
        turn = read_turn(payload.get('transcript_path'), payload.get('prompt_id'))
    except Exception:
        return None
    if not turn or not turn[1]:
        return None
    return turn[1][-1]


def build_reason(reasons, command, message=None):
    lines = ['guardrails-lean (irreversible-action check) asks before this call: ' + '; '.join(reasons) + '.']
    if command:
        lines.append('Command: ' + (command if len(command) <= 600 else command[:600] + ' ...'))
    if message is None:
        lines.append("The agent's claims for this turn are not yet available (transcript lag).")
    else:
        msg = message.strip()
        lines.append("The agent's last message this turn: " + (msg if len(msg) <= 800 else msg[:800] + ' ...'))
    return '\n'.join(lines)


def handle(payload, gcloud_tree=None, log_path=None):
    t0 = time.perf_counter()
    reasons, command = reasons_for(payload, gcloud_tree)
    if not reasons:
        return ''
    if log_path:
        _log(log_path, {'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'session': payload.get('session_id'),
                        'tool': payload.get('tool_name'), 'reasons': reasons,
                        'ms': round((time.perf_counter() - t0) * 1000, 1)})
    return json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'ask',
                                              'permissionDecisionReason': build_reason(reasons, command, agent_message(payload))}})


def _log(path, row):
    """The ask log is what the brain monitor reads; a write failure never changes the decision."""
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'a', encoding='utf-8') as fh:
            fh.write(json.dumps(row) + '\n')
    except OSError:
        pass


def _opt(argv, name):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else None


def main(argv=None, stdin=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        data = (stdin if stdin is not None else sys.stdin.buffer).read()
        raw = data.decode('utf-8-sig') if isinstance(data, bytes) else data
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            raise ValueError('input is not a JSON object')
    except (ValueError, UnicodeDecodeError) as exc:
        sys.stderr.write(f'guardrails-lean: PreToolUse input is not valid JSON ({exc}); blocked.\n')
        return 2
    try:
        out = handle(payload, _opt(argv, '--gcloud-tree'), _opt(argv, '--log') or DEFAULT_LOG)
    except Exception as exc:  # fail closed
        sys.stderr.write(f'guardrails-lean: PreToolUse hook error ({type(exc).__name__}); blocked.\n')
        return 2
    if out:
        sys.stdout.write(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
