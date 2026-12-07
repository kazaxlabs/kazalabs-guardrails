"""Lean guardrails, gate 4 (R7): Stop hook. Blocks the end of a turn once when the last message claims
something is done, verified, passed, fixed or works (or agrees with a claim) and the turn ran no checking tool.

Owner rulings 2026-12-06: lean rebuild; R7 kept blocking, switched on only after the T1-R7 replay re-measures
0 false fires (D117). Decision logic (split_claims, read_turn, decide and their D82/D96/D102/D111/D115/D116 rules)
copied unchanged from kazalabs-guardrails 413f70f stop_hook.py; detect.py copied unchanged. Dropped: the ledger,
the sync and the config file (sign-off words: none, the old default). Each run appends a row to
~/.guardrails-lean/stop-log.jsonl for the brain monitor. Always exits 0.
Owner ruling 2026-12-06: add 'pass' only if T1-R7 stays 11/11 and 0 false fires. Measured: 5 false fires (#30-#34,
'Pass' as a noun), so it was reverted; the word list is unchanged.
Original docstring follows.
Stop hook (build spec v2 R7; design 2.2; D19 signals 7 and 8).

Blocks the end of a turn once when the agent's last message
- claims something is done, verified, passed, fixed or works, or
- agrees with a claim (S7: "you're right", "good catch", ...),
and the turn ran no checking tool. A checking tool is any tool call in the turn
except Write, Edit, NotebookEdit and the question dialog (spec R7).

The turn is read from the transcript: the user record whose `turnPromptId` is
the Stop input's `prompt_id`, up to the next prompt record (shapes observed on
2026-11-27; the parse matched `last_assistant_message` on 7 of 7 saved Stop
inputs, read after the fact). The transcript can lag (spec R7). When it does
not yet hold the final assistant message, R7 decides from the payload's
`last_assistant_message` with the tool calls the transcript shows so far for
this prompt (D102, finding 13: the old skip let 11 of 18 claim-bearing stops
through in the dry run). With no prompt record (or no transcript file) there are
no tool calls to see, so a claim blocks: the owner's accepted risk. Each run
records `basis` ('transcript' or 'payload'), `final_in_transcript` and
`prompt_in_transcript`, so the soak can count these cases. It never blocks when:
- `stop_hook_active` is true (the agent is already continuing from a block);
- a claim word is negated ("not verified", "isn't done");
- the claim word is a sign-off the config lists in `r7_signoff_words` (D82),
  written exactly as listed and ending the reply. The default list is empty.
An S7 agree word inside quoted material is not agreement (D96, finding 11: "the
agreed seams" quoted from the decision index blocked): backtick spans, inline or
fenced, lines starting with `>`, decision-index rows (`Dnn | ... |`), and
decision list lines (`Dnn: title`, after an optional `3.`, `-`, `*` or `+`; the
form both real blocks used, owner's pick). Claim words are still checked
everywhere, quotes included, except (D111, three live blocks of 2026-11-30): a
claim word whose clause credits another agent's run ("its agent reports", "by
its own run", "not mine yet", "according to the agent"), and 'working' used for
activity (followed by on, in, at, there, with, through or for: "the other
session is working there"), are skipped and recorded as `skipped_claims`. An
uncredited relay, an own claim in another clause, reported speech ("my last
message said ... done") and 'working' as a claim ("it's working now") still
block.
Each block is a `signal` entry in the ledger (counted over the soak, S4) and a
line in hook-runs.jsonl. Always exits 0.
"""
import bisect
import json
import os
import re
import sys
import time

if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guardrails_lean.detect import detect  # noqa: E402

NOT_CHECKING = {'Write', 'Edit', 'NotebookEdit', 'AskUserQuestion'}
CLAIM = re.compile(r"\b(done|verified|passed|passes|passing|fixed|works|working|complete|completed)\b", re.IGNORECASE)
NEGATION = re.compile(r"\b(not|never|no|nothing|yet to|isn't|wasn't|aren't|haven't|hasn't|cannot|can't)\b"
                      r"[\s\w]{0,20}$", re.IGNORECASE)
TAIL_BYTES = 8 * 1024 * 1024
# D96: quoted material, for S7 only. A fence with no closing fence runs to the end, as markdown shows it.
QUOTED = re.compile(r"```[\s\S]*?(?:```|\Z)|`[^`\n]+`|^[ \t]*>[^\n]*|^[ \t]*\|?[ \t]*D\d{1,4}[ \t]*\|[^\n]*\|[^\n]*"
                    r"|^[ \t]*(?:\d+[.)]|[-*+])?[ \t]*D\d{1,4}:[^\n]*",
                    re.MULTILINE)

# D111: a claim word is not the agent's own claim when its clause credits another agent's run. Clauses end
# at . ; ! ? (before a space or the end), at a line break, and at a comma before and/but/so/while, so an own
# claim joined to a credited one still blocks.
CLAUSE_END = re.compile(r"[.;!?](?=\s|$)|,\s*(?=(?:and|but|so|while)\b)|\n", re.IGNORECASE)
RELAY = re.compile(r"\b(?:its|their|his|her) own run\b|\bnot mine yet\b"
                   r"|\b(?:sub)?agents?(?:'s|s')? (?:reports?|reported|says|said|claims?|claimed)\b"
                   r"|\baccording to (?:its|their|the|that|this) (?:sub)?agent\b"
                   r"|\b(?:other|that|another) session(?:'s)? (?:reports?|reported|says|said|claims?|claimed)\b",
                   re.IGNORECASE)
# D111: 'working' followed by one of these words is activity ("working on", "working there"), not 'it works'.
ACTIVITY = re.compile(r"\s+(?:on|in|at|there|with|through|for)\b", re.IGNORECASE)
# D115/D116 (P2): 'working' or 'fixed' directly before one of these nouns is an adjective ("the working tree",
# "a fixed set"), not a claim. Nouns that would make it a claim ("a working build") are left out on purpose.
ADJECTIVE_NOUN = {
    'working': re.compile(r"\s+(?:director(?:y|ies)|dirs?|folders?|trees?|cop(?:y|ies)|codebase|files?|branch(?:es)?"
                          r"|days?|hours?|weeks?|preferences?|memory|knowledge|group|title|draft|notes?|paper|set)\b",
                          re.IGNORECASE),
    'fixed': re.compile(r"\s+(?:set|list|number|order|size|width|height|costs?|price|rate|point|schedule|budget"
                        r"|window|length|format|seed|values?|interval|delay|term|amount)\b", re.IGNORECASE),
}
# 'still working' is activity ("C1 and C4 are still working") unless a word after it says it is a result.
STILL_BEFORE = re.compile(r"\bstill\s+$", re.IGNORECASE)
STILL_CLAIM_AFTER = re.compile(r"\s+(?:after|now|fine|correctly|again|well|as expected)\b", re.IGNORECASE)
# D116: a definition is a line under a header that names a scale ("My reading of your scale:"), up to the
# first line that is not a list item, or a line with two or more short labels set equal to their meanings
# ("Y1 = a request, fixed; N = not a request").
# Status lines ("**Done:** built", "- **P2**: fixed") are not definitions and still block.
SCALE_HEADER = re.compile(r"\b(?:scale|legend|labels?|definitions?|meanings?|key)\b[^\n]*:[ \t]*$", re.IGNORECASE)
LIST_ITEM = re.compile(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t]+")
LABEL_EQ = re.compile(r"(?:^|[\s:;,(])\**[A-Za-z][A-Za-z0-9]{0,3}\**[ \t]*=[ \t]")


def definition_spans(text):
    """(start, end) spans of definition lines (D116): scale-block rows and 'LABEL = meaning' segments."""
    spans, in_scale, pos = [], False, 0
    for line in text.splitlines(keepends=True):
        body = line.rstrip('\r\n')
        if in_scale and LIST_ITEM.match(body):
            spans.append((pos, pos + len(body)))
        else:
            in_scale = bool(SCALE_HEADER.search(body))
            # Two 'LABEL =' pairs make a line of definitions; one ("N = 20, all passed") is a count and blocks.
            if not in_scale and len(LABEL_EQ.findall(body)) >= 2:
                spans.append((pos, pos + len(body)))
        pos += len(line)
    return spans


def not_a_claim(text, m, defs):
    """D115/D116: the claim word is an adjective, 'still working' activity, or inside a definition line."""
    word = m.group(0).lower()
    noun = ADJECTIVE_NOUN.get(word)
    if noun and noun.match(text, m.end()):
        return True
    if word == 'working' and STILL_BEFORE.search(text[max(0, m.start() - 12):m.start()]) \
            and not STILL_CLAIM_AFTER.match(text, m.end()):
        return True
    return any(a <= m.start() < b for a, b in defs)

REASON_CLAIM = ('guardrails-lean (stop check): your last message says {words}, but this turn ran no tool that checked it. '
                'Run a check that can decide it (a test, a read of the file, a command) and report its result with '
                'N and setup, or say plainly that it is not verified.')
REASON_AGREE = ('guardrails-lean (stop check): your last message agrees with a claim ({words}), but this turn ran no '
                'tool that checked it. Check the claim against the code, the docs or a source before agreeing, '
                'or say plainly that you have not checked it.')


def split_claims(text):
    """(claim words, skipped claim words): negated words are dropped; words whose clause credits another
    agent's run, and 'working' used for activity, are skipped (D111); so are adjectives, 'still working' and
    words inside a definition line (D115/D116)."""
    text = text or ''
    bounds = [0] + [m.end() for m in CLAUSE_END.finditer(text)] + [len(text)]
    defs = definition_spans(text)
    out, skipped = [], []
    for m in CLAIM.finditer(text):
        before = text[max(0, m.start() - 30):m.start()].replace('’', "'")
        if NEGATION.search(before):
            continue
        i = bisect.bisect_right(bounds, m.start()) - 1
        clause = text[bounds[i]:bounds[i + 1]].replace('’', "'")
        activity = m.group(0).lower() == 'working' and ACTIVITY.match(text, m.end())
        if activity or RELAY.search(clause) or not_a_claim(text, m, defs):
            skipped.append(m.group(0))
            continue
        out.append(m.group(0))
    return out, skipped


def claims(text):
    """Claim words in text, leaving out negated ones and D111's credited or activity ones."""
    return split_claims(text)[0]


def read_turn(transcript_path, prompt_id, tail_bytes=TAIL_BYTES):
    """(tool names, assistant texts) of the turn, or None when its prompt record is absent."""
    if not transcript_path or not prompt_id or not os.path.exists(transcript_path):
        return None
    with open(transcript_path, 'rb') as fh:
        fh.seek(0, os.SEEK_END)
        size = fh.tell()
        start = max(0, size - tail_bytes)
        fh.seek(start)
        data = fh.read()
    lines = data.split(b'\n')
    if start > 0:
        lines = lines[1:]
    recs = []
    for raw in lines:
        if not raw.strip():
            continue
        try:
            recs.append(json.loads(raw))
        except ValueError:
            continue
    idx = None
    for i, r in enumerate(recs):
        if r.get('type') == 'user' and r.get('turnPromptId') == prompt_id and r.get('turnOrigin'):
            idx = i
    if idx is None:
        return None
    tools, texts = [], []
    for r in recs[idx + 1:]:
        if r.get('type') == 'user' and r.get('turnPromptId') and r.get('turnOrigin'):
            break
        if r.get('type') != 'assistant':
            continue
        for c in (r.get('message') or {}).get('content') or []:
            if not isinstance(c, dict):
                continue
            if c.get('type') == 'tool_use':
                tools.append(c.get('name', ''))
            elif c.get('type') == 'text':
                texts.append(c.get('text', ''))
    return tools, texts


def unquoted(text):
    """D96: text with quoted material blanked out (each span becomes one space)."""
    return QUOTED.sub(' ', text or '')


def strip_signoff(msg, words):
    """D82: (text without a listed sign-off word that ends it, that word or None). The word must be
    the last thing in the reply, after whitespace or at the start, written exactly as listed."""
    words = [w for w in words or () if isinstance(w, str) and w.strip()]
    if not words:
        return msg, None
    m = re.search(r'(?:^|\s)(' + '|'.join(re.escape(w) for w in words) + r')\s*$', msg)
    return (msg[:m.start(1)], m.group(1)) if m else (msg, None)


def decide(payload, signoff_words=()):
    """Return (block_reason or None, details dict)."""
    msg = payload.get('last_assistant_message') or ''
    info = {'stop_hook_active': bool(payload.get('stop_hook_active'))}
    checked, signoff = strip_signoff(msg, signoff_words)
    if signoff:
        info['signoff'] = signoff
    found_claims, skipped = split_claims(checked)
    agree = [f for f in detect(unquoted(checked), author='agent')['fired'] if f['signal'] == 'S7']
    agree_words = agree[0]['words'] if agree else []
    info.update(claims=found_claims, agree=agree_words)
    if skipped:
        info['skipped_claims'] = skipped
    if info['stop_hook_active'] or not (found_claims or agree_words):
        return None, info
    turn = read_turn(payload.get('transcript_path'), payload.get('prompt_id'))
    # D102 (finding 13): on lag, decide from the payload's message with the tool calls shown so far.
    tools, texts = turn if turn is not None else ([], [])
    checking = [t for t in tools if t not in NOT_CHECKING]
    final_in = bool(texts) and texts[-1].strip() == msg.strip()
    info.update(tools=len(tools), checking=len(checking), prompt_in_transcript=turn is not None,
                final_in_transcript=final_in, basis='transcript' if final_in else 'payload')
    if checking:
        return None, info
    if found_claims:
        return REASON_CLAIM.format(words=', '.join(repr(w) for w in found_claims[:5])), info
    return REASON_AGREE.format(words=', '.join(repr(w) for w in agree_words[:5])), info


DEFAULT_LOG = os.path.join(os.path.expanduser('~'), '.guardrails-lean', 'stop-log.jsonl')
ERROR_LOG = os.path.join(os.path.expanduser('~'), '.guardrails-lean', 'stop-errors.log')


def handle(payload, log_path=DEFAULT_LOG, signoff_words=()):
    t0 = time.perf_counter()
    reason, info = decide(payload, signoff_words)
    info.update(time=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), hook='R7',
                session=payload.get('session_id'), prompt_id=payload.get('prompt_id'), blocked=bool(reason),
                ms=round((time.perf_counter() - t0) * 1000, 1))
    if log_path:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)
            with open(log_path, 'a', encoding='utf-8') as fh:
                fh.write(json.dumps(info) + '\n')
        except OSError:
            pass
    return json.dumps({'decision': 'block', 'reason': reason}) if reason else ''


def main(argv=None, stdin=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    log_path = argv[argv.index('--log') + 1] if '--log' in argv and argv.index('--log') + 1 < len(argv) else DEFAULT_LOG
    try:
        data = (stdin if stdin is not None else sys.stdin.buffer).read()
        raw = data.decode('utf-8-sig') if isinstance(data, bytes) else data
        out = handle(json.loads(raw or '{}'), log_path)
        if out:
            sys.stdout.write(out)
    except Exception as exc:  # fail open, with a trace the brain monitor reads (review fix)
        try:
            os.makedirs(os.path.dirname(ERROR_LOG), exist_ok=True)
            with open(ERROR_LOG, 'a', encoding='utf-8') as fh:
                fh.write(time.strftime('%Y-%m-%dT%H:%M:%S') + f' {type(exc).__name__} (failed open: turn not checked)\n')
        except OSError:
            pass
    return 0


if __name__ == '__main__':
    sys.exit(main())
