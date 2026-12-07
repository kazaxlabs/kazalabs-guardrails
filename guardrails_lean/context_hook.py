"""Lean guardrails, gate 2 (R9, non-blocking): keep decisions through compaction.

Owner ruling 2026-12-06: the index comes from the working folder's own decision files plus the brain's decisions
for that repo ("Project decision files (Recommended)"). Parsers for decision logs and ADRs copied from
kazalabs-guardrails 413f70f compaction_hook.py; the ledger source, the sync and the config file are dropped.

One script, three events (by `hook_event_name`):
- PreCompact: prints guidance to keep decision IDs, statuses and the owner's quoted words word for word, then the
  index. Claude Code uses a PreCompact hook's stdout as instructions for the summary. The IDs shown are saved.
- SessionStart (every source): adds the index as additionalContext. Prints nothing when there are no decisions.
- PostCompact: counts the index IDs the compact_summary dropped and appends one row to the log the brain
  monitor reads (~/.guardrails-lean/context-log.jsonl).

Sources, from the payload's cwd: the folder itself and its git root (if different); in each, decision-log.md and
docs/decision-log.md, and ADR-<nnnn>*.md files in adr/, docs/adr/ and docs/collab/adr/; plus
~/.brain/projects/<root folder name>/decisions/*.json. Index: ID | one line | status, newest first, at most 4,000
characters. Always exits 0: a failure here must never block compaction or a session start.

    python -I context_hook.py [--brain <dir>] [--log <jsonl path>] [--state-dir <dir>]
"""
import glob
import hashlib
import json
import os
import re
import sys
import threading
import time

CAP = 4000
LINE_MAX = 140
STATUS_MAX = 40
ID_RE = re.compile(r'(?<![\w-])(D\d{1,4}|Q\d{1,3}|ADR-\d{4})(?![\w])')
STATUS_RE = re.compile(r'Status:\**\s*([^.\n(]{1,80})')
LOG_ENTRY_RE = re.compile(r'^- \*\*(D\d{1,4})(?:\s*-\s*|\s*\(([^)]*)\):\s*)(.+?)\*\*')
DATE_RE = re.compile(r'\d{4}-\d{2}-\d{2}')
LOG_MAX = 4 * 1024 * 1024
READ_SECONDS = 2.0  # G: can hang (D30)
LOG_NAMES = ('decision-log.md', os.path.join('docs', 'decision-log.md'))
ADR_DIRS = ('adr', os.path.join('docs', 'adr'), os.path.join('docs', 'collab', 'adr'))
HEADER = 'Decision index (guardrails-lean, gate 2): ID | one line | status, newest first.'
GUIDANCE = (
    'guardrails-lean instructions for this summary: keep every decision ID listed below '
    '(D-numbers, Q-numbers, ADR numbers, brain decision ids) word for word, with its status and the owner\'s quoted '
    'words. Do not paraphrase a decision, merge two, drop one, or relabel one as a side request. Where the owner '
    'corrected or reversed something, keep both the correction and what it replaced.')
HOME = os.path.expanduser('~')
DEFAULT_BRAIN = os.path.join(HOME, '.brain')
DEFAULT_DIR = os.path.join(HOME, '.guardrails-lean')


def _clean(text, limit):
    line = (text or '').strip().splitlines()[0] if (text or '').strip() else ''
    line = line.replace('**', '').replace('|', '/').strip(' -')
    return line if len(line) <= limit else line[:limit - 3].rstrip() + '...'


def _read(path, seconds=READ_SECONDS, limit=LOG_MAX):
    """File text, or None when missing or not readable within `seconds`."""
    box = {}

    def work():
        try:
            with open(path, encoding='utf-8', errors='replace') as fh:
                box['text'] = fh.read(limit)
        except OSError:
            box['text'] = None

    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(seconds)
    return box.get('text') if not t.is_alive() else None


# ---------------- sources ----------------

def git_root(folder):
    d = os.path.abspath(folder)
    while True:
        if os.path.exists(os.path.join(d, '.git')):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def roots_for(cwd):
    """The working folder and its git root, deduplicated, in that order."""
    if not cwd or not os.path.isdir(cwd):
        return []
    out = [os.path.abspath(cwd)]
    root = git_root(cwd)
    if root and os.path.normcase(root) != os.path.normcase(out[0]):
        out.append(root)
    return out


def adr_items(folder):
    out = []
    if not folder or not os.path.isdir(folder):
        return out
    for path in sorted(glob.glob(os.path.join(folder, 'ADR-[0-9][0-9][0-9][0-9]*.md'))):
        text = _read(path, limit=20000)
        if not text:
            continue
        m = re.search(r'^#\s*(ADR-\d{4})\s*:\s*(.+)$', text, re.MULTILINE)
        if not m:
            continue
        sm = re.search(r'\*\*Status:\*\*\s*([^\n]+)', text)
        status = re.split(r'[,.(]', sm.group(1))[0] if sm else 'unknown'
        dm = re.search(r'\*\*Decided:\*\*\s*(\d{4}-\d{2}-\d{2})(?:,\s*(\d{2}:\d{2}:\d{2}))?', text)
        if not dm:
            dm = re.search(r'\*\*Status:\*\*[^\n]*?(\d{4}-\d{2}-\d{2})()', text)
        if dm:
            when = f'{dm.group(1)}T{dm.group(2) or "00:00:00"}'
        else:
            when = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(os.path.getmtime(path)))
        out.append({'id': m.group(1), 'line': _clean(m.group(2), LINE_MAX), 'status': _clean(status, STATUS_MAX),
                    'time': when})
    return out


def log_items(text):
    """D-entries of a decision log: `- **D<n> - Title.** body` or `- **D<n> (date, note): Title.** body`, dated by
    the date in the parentheses, else by the `## YYYY-MM-DD` heading above; status is the entry's last `Status:`."""
    items, date, cur = [], '0000-00-00', None

    def close():
        if cur:
            matches = STATUS_RE.findall(cur['body'])
            status = matches[-1].strip() if matches else 'no status written'
            items.append({'id': cur['id'], 'line': _clean(cur['title'].rstrip('.'), LINE_MAX),
                          'status': _clean(status, STATUS_MAX), 'time': f"{cur['date']}T00:00:00"})

    for line in (text or '').splitlines():
        h = re.match(r'^##\s+(\d{4}-\d{2}-\d{2})', line)
        m = LOG_ENTRY_RE.match(line)
        if h or m or line.startswith('- **') or line.startswith('#'):
            close()
            cur = None
        if h:
            date = h.group(1)
        if m:
            own = DATE_RE.search(m.group(2) or '')
            cur = {'id': m.group(1), 'title': m.group(3), 'body': line[m.end():],
                   'date': own.group(0) if own else date}
        elif cur is not None:
            cur['body'] += '\n' + line
    close()
    return items


def brain_items(brain, name):
    """Brain decisions for a repo: projects/<name>/decisions/*.json (name matched without regard to case)."""
    out = []
    pdir = os.path.join(brain or '', 'projects')
    if not name or not os.path.isdir(pdir):
        return out
    match = next((d for d in os.listdir(pdir) if d.lower() == name.lower()), None)
    if not match:
        return out
    for path in sorted(glob.glob(os.path.join(pdir, match, 'decisions', '*.json'))):
        try:
            d = json.loads(_read(path, limit=200000) or '')
        except ValueError:
            continue
        if not isinstance(d, dict):
            continue
        did = str(d.get('id') or os.path.splitext(os.path.basename(path))[0])
        text = d.get('question') or d.get('title') or d.get('what') or ''
        status = d.get('status') or 'open'
        res = d.get('resolution') if isinstance(d.get('resolution'), dict) else None
        if res and res.get('chosen'):
            status = f"{status}: {res['chosen']}"
        when = (res or {}).get('at') or d.get('created') or d.get('at') or ''
        out.append({'id': did, 'line': _clean(text, LINE_MAX), 'status': _clean(str(status), STATUS_MAX),
                    'time': str(when)[:19] or '0000-00-00T00:00:00'})
    return out


def collect(cwd, brain=DEFAULT_BRAIN, info=None):
    items, sources = [], []
    roots = roots_for(cwd)
    for root in roots:
        for name in LOG_NAMES:
            path = os.path.join(root, name)
            if os.path.isfile(path):
                text = _read(path)
                sources.append(f'{path}:{"read" if text is not None else "timeout"}')
                items += log_items(text)
        for d in ADR_DIRS:
            got = adr_items(os.path.join(root, d))
            if got:
                sources.append(f'{os.path.join(root, d)}:{len(got)} ADRs')
                items += got
    if roots:
        got = brain_items(brain, os.path.basename(roots[-1]))
        if got:
            sources.append(f'brain:{len(got)}')
            items += got
    if info is not None:
        info['sources'] = sources
    return items


def _seq(item_id):
    m = re.search(r'\d+', item_id)
    return int(m.group(0)) if m else 0


def build_index(items, cap=CAP):
    """(index text, IDs shown). Newest first; never longer than cap. The same ID keeps its newest record."""
    merged = {}
    for it in items:
        key = (it['time'], _seq(it['id']))
        if it['id'] not in merged or key >= (merged[it['id']]['time'], _seq(it['id'])):
            merged[it['id']] = it
    ordered = sorted(merged.values(), key=lambda i: (i['time'], _seq(i['id'])), reverse=True)
    if not ordered:
        return '', []
    lines, shown, used, reserve = [HEADER], [], len(HEADER), 80
    for n, it in enumerate(ordered):
        line = f"{it['id']} | {it['line']} | {it['status']}"
        if used + 1 + len(line) + (reserve if len(ordered) - n - 1 else 0) > cap:
            break
        lines.append(line)
        shown.append(it['id'])
        used += 1 + len(line)
    dropped = len(ordered) - len(shown)
    if dropped:
        lines.append(f'({dropped} older decisions not shown; index cap {cap:,} characters.)')
    return '\n'.join(lines)[:cap], shown


# ---------------- events ----------------

def _sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def _state_path(state_dir, session):
    return os.path.join(state_dir, 'r9-' + re.sub(r'[^\w-]', '_', session or 'none') + '.json')


def dropped_ids(ids, summary):
    return [i for i in ids if not re.search(rf'(?<![\w-]){re.escape(i)}(?![\w])', summary)]


def handle(payload, brain=DEFAULT_BRAIN, state_dir=DEFAULT_DIR):
    """(stdout text, log row)."""
    event = payload.get('hook_event_name')
    cwd = payload.get('cwd') or ''
    info = {}
    row = {'time': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'event': event,
           'session': payload.get('session_id'), 'cwd': cwd}
    if event == 'PreCompact':
        index, ids = build_index(collect(cwd, brain, info))
        try:
            os.makedirs(state_dir, exist_ok=True)
            with open(_state_path(state_dir, payload.get('session_id')), 'w', encoding='utf-8') as fh:
                json.dump({'ids': ids, 'sha': _sha(index)}, fh)
        except OSError:
            pass
        row.update(ids=len(ids), chars=len(index), sources=info['sources'], trigger=payload.get('trigger'))
        return (GUIDANCE + '\n\n' + index) if index else GUIDANCE, row
    if event == 'SessionStart':
        index, ids = build_index(collect(cwd, brain, info))
        row.update(ids=len(ids), chars=len(index), sources=info['sources'], source=payload.get('source'))
        if not index:
            return '', row
        return json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': index}}), row
    if event == 'PostCompact':
        summary = payload.get('compact_summary')
        present = isinstance(summary, str) and bool(summary.strip())
        ids, origin = None, 'precompact'
        try:
            with open(_state_path(state_dir, payload.get('session_id')), encoding='utf-8') as fh:
                ids = json.load(fh)['ids']
        except (OSError, ValueError, KeyError):
            ids, origin = build_index(collect(cwd, brain))[1], 'rebuilt'
        dropped = dropped_ids(ids, summary) if present else []
        row.update(ids=len(ids), dropped=dropped, summary_present=present,
                   summary_chars=len(summary) if isinstance(summary, str) else 0, index_from=origin,
                   trigger=payload.get('trigger'))
        return '', row
    row['skip'] = f'event {event!r} not handled'
    return '', row


def _append(path, row):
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
        payload = json.loads(raw or '{}')
        state_dir = _opt(argv, '--state-dir') or DEFAULT_DIR
        out, row = handle(payload, _opt(argv, '--brain') or DEFAULT_BRAIN, state_dir)
        _append(_opt(argv, '--log') or os.path.join(state_dir, 'context-log.jsonl'), row)
        if out:
            sys.stdout.write(out)
    except Exception:
        pass  # never block compaction or a session start
    return 0


if __name__ == '__main__':
    sys.exit(main())
