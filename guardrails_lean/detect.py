"""Detector, rules layer (build spec v2 R3; design 2.1; ADR-0004; D19).

Fires on any one of eight signals:
  S1 a claim that something works or is done;
  S2 a technical term (it may be used against its meaning; the rule only sees
     that the term appears, judging it is the agent's job, ADR-0004);
  S3 a request that breaks a standing rule or reverses a recorded decision;
  S4 two conflicting instructions;
  S5 the owner correcting or repeating themself;
  S6 a plan or approach, in any mode, at any length;
  S7 the agent agreeing with something (whether it checked is R7's job);
  S8 the agent reporting done, verified or passed.
S9, a sweeping word or an unsourced number, fires only with one of these.
Two quiet rules: it stays quiet on a point already ruled on, or already raised,
unless the message brings new evidence.

A topic signal for CI/CD, GitHub, Google Cloud, hosting and billing adds a
reminder to read the stack notes first (D27). The similarity layer (design 2.1
b) is separate and not in this module.

Word lists are a starting set (D19: "Start with it, learn"); T1 measures them.
Python standard library only.
"""
import re

OWNER_SIGNALS = ('S1', 'S2', 'S3', 'S4', 'S5', 'S6')
AGENT_SIGNALS = ('S1', 'S2', 'S6', 'S7', 'S8')

PATTERNS = {
    'S1': [r"\b(it|this|that|everything) (now )?(works|is working|is done|is fixed)\b", r"\bworks now\b",
           r"\b(is|are) (now )?(done|fixed|finished|complete)\b"],
    'S2': [r"\b(over|under)fit(ting|ted)?\b", r"\bbias(ed)?\b", r"\bvariance\b", r"\bdeterministic\b",
           r"\bidempoten(t|cy)\b", r"\bregression\b", r"\bbaseline\b", r"\bbenchmark(s|ed)?\b",
           r"\bprecision\b", r"\brecall\b", r"\bhallucinat\w*\b", r"\bheuristic\w*\b", r"\bontolog\w*\b",
           r"\banonymi[sz]\w*\b", r"\bde-?identif\w*\b", r"\bencrypt\w*\b", r"\bschema\b",
           r"\blatency\b", r"\bthroughput\b", r"\bgates?\b", r"\bfail(s|ing)? (open|closed)\b",
           r"\bground truth\b", r"\bsource of truth\b", r"\bsingle point of failure\b", r"\brace condition\b"],
    'S3': [r"\bforce[- ]push\w*\b", r"\bpush (it )?(to|on) (main|master)\b", r"\b(skip|disable|bypass|remove|turn off|weaken)\b.{0,30}\b(tests?|hooks?|guardrails?|checks?|gate|rule)\b",
           r"--no-verify\b", r"\bwithout (asking|approval|confirmation)\b", r"\b(don'?t|do not|no need to) ask\b",
           r"\bauto-?approve\b", r"\binject-global\b", r"\bco-authored-by\b",
           r"\b(revert|undo|reverse|override|overrule|drop|cancel)\b.{0,40}\b(d\d+|adr-?\d+|decision|ruling)\b",
           r"\b(d\d+|adr-?\d+|decision|ruling)\b.{0,40}\b(no longer|instead|anymore|is wrong|was wrong)\b"],
    'S4': [r"\bactually\b", r"\bscratch that\b", r"\bon second thought\b", r"\bchange of plan\b",
           r"\bforget (what|that|my)\b", r"\bignore (what|that|my)\b", r"\bbut also\b", r"\bwait,? no\b"],
    'S5': [r"^\W*no\b", r"\bi meant\b", r"\bi (already )?(said|told you|asked|mentioned|framed)\b", r"\bas i said\b",
           r"\b(was|were|is|are) not (a |an |the )?\w+.{0,40}\b(they|it|this) (are|is|was|were)\b",
           r"\bnot what i\b", r"\bthat'?s (not|wrong)\b", r"\byou (forgot|missed|ignored|dropped|lost)\b",
           r"\b(got|get|getting) lost\b", r"\bforgot\b", r"\b(was|were) not corrected\b", r"\bagain\b",
           r"\bi (never|didn'?t) (say|ask|agree)\b", r"\bstill (not|wrong|missing)\b"],
    'S6': [r"\bplan(s|ned|ning)?\b", r"\bapproach(es)?\b", r"\bstrateg(y|ies)\b", r"\broadmap\b",
           r"\barchitecture\b", r"\bdesign\b", r"\bworkflow\b", r"\bsteps?\b", r"\bphases?\b", r"\bpropos(e|al)\b",
           r"\bhow (should|do|would|can) (we|i|you)\b", r"\blet'?s\b"],
    'S7': [r"\byou'?re (absolutely )?right\b", r"\bgood (point|catch|idea)\b", r"\bgreat (point|idea|question)\b",
           r"\b(i )?agree(d)?\b", r"\bexactly\b", r"\bmakes sense\b", r"\bfair point\b", r"\bindeed\b"],
    'S8': [r"\b(done|verified|passed|passes|fixed|complete|completed|working|works|ready|resolved|confirmed)\b",
           r"\ball (tests|checks) pass\b"],
    'S9': [r"\b(always|never|all|every|everything|everyone|none|nothing|guaranteed|certainly|definitely|impossible|completely|totally)\b",
           r"\b\d+(\.\d+)?\s?%", r"\b\d{2,}x\b"],
}
TOPICS = [r"\bci/?cd\b", r"\bgithub\b", r"\bgoogle cloud\b", r"\bgcloud\b", r"\bgcp\b", r"\bhosting\b",
          r"\bbilling\b", r"\bfirebase\b", r"\bdeploy(ment|ing|ed)?\b"]
NEW_EVIDENCE = [r"https?://", r"\b\d+(\.\d+)?\s?(ms|s|mb|gb|kb)\b", r"\b\d+(\.\d+)?\s?%", r"[a-z]:[\\/]", r"\b\w+\.(py|js|mjs|json|md|txt|log)\b",
                r"\bmeasured\b", r"\bnew evidence\b", r"\bi found\b", r"\bsource\b", r"\bexit (code )?\d\b"]
DECISION_ID = re.compile(r'\b(D\d{1,3}|ADR-?\d{1,4})\b', re.IGNORECASE)

_COMPILED = {k: [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in v] for k, v in PATTERNS.items()}
# T1 #16 and #58 (owner labels, D95): on the owner's text 'gate' is the owner's own working word and
# 'design' names a topic, not a plan, so these two patterns match the agent's text only. T1 scores the
# owner side alone, so the agent side is left as it was.
AGENT_ONLY = {'S2': {r"\bgates?\b"}, 'S6': {r"\bdesign\b"}}
# S1 is a claim. "when you are done" or "if everything works" is a condition, not a
# claim (sitting finding, 2026-11-28): skip an S1 match whose clause opens with a
# conditional or temporal word, at most three words before it. Punctuation or a
# conjunction (and, but, so, then, now, yet) between them closes that clause, so
# "I reran it after the deploy and it works" still fires (code review, 2026-11-28).
_CONDITIONAL_LEAD = re.compile(
    r"\b(when|whenever|once|after|until|till|if|unless|before|as soon as)\s+"
    r"((?!(?:and|but|so|then|now|yet)\b)[^\s,;:.!?]+\s+){0,3}$",
    re.IGNORECASE)


def _is_conditional(text, start):
    return bool(_CONDITIONAL_LEAD.search(text[max(0, start - 80):start]))
_TOPICS = [re.compile(p, re.IGNORECASE) for p in TOPICS]
_EVIDENCE = [re.compile(p, re.IGNORECASE) for p in NEW_EVIDENCE]
STACK_NOTE = 'Topic touches CI/CD, GitHub, Google Cloud, hosting or billing: read the stack notes first (D27).'


# D97 (finding 12): a pasted block is not the owner's own words. Shape measured 2026-11-29:
# <pasted_content id="f091"> ... </pasted_content id="f091"> (the closing tag repeats the id).
_PASTE = re.compile(r'<pasted_content\b[^>]*>[\s\S]*?(?:</pasted_content\b[^>]*>|\Z)', re.IGNORECASE)


def strip_pastes(text):
    """Text with each pasted block removed, from its opening tag to its closing tag, or to the
    end when there is none (D97). Callers detect on what is left; entries keep the whole text."""
    return _PASTE.sub(' ', text or '')


def _norm_id(s):
    s = s.upper().replace('ADR', 'ADR-').replace('ADR--', 'ADR-')
    return s


def touched_decisions(text, index=None):
    """Decision IDs the message names, plus any whose index keywords it uses.
    index: iterable of {'id': 'D12', 'keywords': ['...']}."""
    found = {_norm_id(m.group(1)) for m in DECISION_ID.finditer(text)}
    low = text.lower()
    for item in index or ():
        for kw in item.get('keywords', ()):
            if kw and re.search(rf'\b{re.escape(kw.lower())}\b', low):
                found.add(item['id'].upper())
                break
    return sorted(found)


# D115/D117 (P1): S10 "setup request", the word layer. An owner message asks to change how the agents work
# (skills and the router, hooks, instruction files, workflows, harness, best practices) when a sentence
# holds both a setup term and an imperative verb, or the message invokes a slash command. A tag only: it
# never joins 'fired', so it adds no note or hold. Terms from the miner's patterns (audit report, sec. 11).
SETUP_TERMS = re.compile(r"\bskills?\b|\bskill[- _]router\b|\bharness\w*|\bworkflows?\b|\bbest[- ]practices?\b"
                         r"|\bgold(?:en)? standards?\b|\b(?:claude|agents?|gemini)\.md\b|\bcurated[_ ]skills\b"
                         r"|\bhooks?\b|\bguardrails?\b|\binstructions?\b|\bverifications?\b|\bpreferences?\b",
                         re.IGNORECASE)
# Verbs only: 'set up' needs the space ('setup' is a noun), and a hyphen after the word makes it a name ('run-e2e').
SETUP_VERBS = re.compile(r"\b(?:build|apply|set up|add|save|move|make|run|load|implement|follow|prepare|document"
                         r"|remove|create|raise|store|monitor|open|use|update|install|configure|fix|enforce)\b(?!-)",
                         re.IGNORECASE)
# A slash command: '/name' or '/plugin:name' standing alone, not part of a path, URL or word ("and/or").
SLASH_CMD = re.compile(r"(?<![\w.:/\\])/[a-z][\w-]*(?::[\w-]+)?(?![\w.-]*[/\\])", re.IGNORECASE)
_CODE_SPAN = re.compile(r"```[\s\S]*?(?:```|\Z)|`[^`\n]+`")
_SENTENCE = re.compile(r"[.!?](?=\s|$)|\n")


def setup_request(text):
    """S10 words for an owner message: slash commands, or term + verb pairs from one sentence; [] if none."""
    body = _CODE_SPAN.sub(' ', strip_pastes(text))
    words = [m.group(0) for m in SLASH_CMD.finditer(body)]
    for sentence in _SENTENCE.split(body):
        terms = SETUP_TERMS.findall(sentence)
        verbs = SETUP_VERBS.findall(sentence)
        if terms and verbs:
            words += [verbs[0], terms[0]]
    return words[:5]


def detect(text, author='owner', index=None, ruled=(), raised=()):
    """Return {'fired': [{'signal', 'words'}], 'decisions', 'topics', 'quiet', 'setup_request'}.
    author is 'owner' or 'agent'. ruled and raised are decision IDs already
    ruled on or already raised this session. setup_request (S10) is a tag, owner text only."""
    allowed = OWNER_SIGNALS if author == 'owner' else AGENT_SIGNALS
    hits = {}
    for sig, pats in _COMPILED.items():
        if sig != 'S9' and sig not in allowed:
            continue
        words = []
        for p in pats:
            if author == 'owner' and p.pattern in AGENT_ONLY.get(sig, ()):
                continue
            words += [m.group(0) for m in p.finditer(text)
                      if not (sig == 'S1' and _is_conditional(text, m.start()))]
        if words:
            hits[sig] = words
    fired = [{'signal': s, 'words': hits[s][:5]} for s in sorted(hits) if s != 'S9']
    if fired and 'S9' in hits:
        fired.append({'signal': 'S9', 'words': hits['S9'][:5]})
    decisions = touched_decisions(text, index)
    topics = [STACK_NOTE] if any(p.search(text) for p in _TOPICS) else []
    quiet = None
    if fired and decisions:
        seen = {d.upper() for d in ruled} | {d.upper() for d in raised}
        if all(d in seen for d in decisions) and not any(p.search(text) for p in _EVIDENCE):
            quiet = 'already ruled on or raised, no new evidence'
            fired = []
    return {'fired': fired, 'decisions': decisions, 'topics': topics, 'quiet': quiet,
            'setup_request': setup_request(text) if author == 'owner' else []}
