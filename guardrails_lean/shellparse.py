"""Quote-aware splitting of shell command text (build spec v2 R8, R12, R14).

Not a full shell parser on purpose: R12 and R14 fail safe, so this only has to
find segments and tokens well enough to clear simple read-only calls. Anything
it cannot read leaves a segment uncleared, which asks.
"""
import re

SEPARATORS = ('&&', '||', ';', '|', '&', '\n')
REDIRECT = re.compile(r'^(?:\d*|&)?(?:>>?|<)(?:&\d+)?(?P<target>.*)$')


class Token:
    __slots__ = ('value', 'quoted')

    def __init__(self, value, quoted):
        self.value = value
        self.quoted = quoted

    def __repr__(self):
        return f'Token({self.value!r}, quoted={self.quoted})'


def join_continuations(text, shell):
    """Bash `\\`+newline and PowerShell backtick+newline continue a line."""
    text = text.replace('\r\n', '\n')
    if shell == 'powershell':
        return text.replace('`\n', ' ')
    return text.replace('\\\n', ' ')


def split_segments(text, shell='bash'):
    """Split on &&, ||, ;, |, & and newline outside quotes, also when glued to a
    word, and on backticks in Bash. `>&`, `&>` and `<&` stay inside a segment."""
    text = join_continuations(text, shell)
    segs, cur, i, quote = [], [], 0, None
    while i < len(text):
        ch = text[i]
        if quote:
            cur.append(ch)
            if ch == quote:
                quote = None
            elif ch == '\\' and quote == '"' and shell == 'bash' and i + 1 < len(text):
                cur.append(text[i + 1])
                i += 1
            i += 1
            continue
        if ch in ('"', "'"):
            quote = ch
            cur.append(ch)
            i += 1
            continue
        if ch == '\\' and shell == 'bash' and i + 1 < len(text):
            cur.append(ch + text[i + 1])
            i += 2
            continue
        if ch == '`' and shell == 'bash':
            segs.append(''.join(cur))
            cur = []
            i += 1
            continue
        two = text[i:i + 2]
        if two in ('&&', '||'):
            segs.append(''.join(cur))
            cur = []
            i += 2
            continue
        if ch == '&':
            prev = text[i - 1] if i else ''
            nxt = text[i + 1] if i + 1 < len(text) else ''
            if prev in '<>' or nxt == '>':
                cur.append(ch)
                i += 1
                continue
        if ch in ';|&\n':
            segs.append(''.join(cur))
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    segs.append(''.join(cur))
    return [s for s in segs if s.strip()]


def tokenize(segment, shell='bash'):
    """Words of one segment, unquoted. A token is `quoted` when any part was quoted."""
    tokens, cur, quoted, have, i, quote = [], [], False, False, 0, None
    while i < len(segment):
        ch = segment[i]
        if quote:
            if ch == quote:
                if quote == "'" and shell == 'powershell' and segment[i + 1:i + 2] == "'":
                    cur.append("'")
                    i += 2
                    continue
                quote = None
            elif ch == '\\' and quote == '"' and shell == 'bash' and i + 1 < len(segment) and segment[i + 1] in '"\\$`':
                cur.append(segment[i + 1])
                i += 1
            elif ch == '`' and quote == '"' and shell == 'powershell' and i + 1 < len(segment):
                cur.append(segment[i + 1])
                i += 1
            else:
                cur.append(ch)
            i += 1
            continue
        if ch in ('"', "'"):
            quote, quoted, have = ch, True, True
            i += 1
            continue
        if ch.isspace():
            if have:
                tokens.append(Token(''.join(cur), quoted))
            cur, quoted, have = [], False, False
            i += 1
            continue
        if ch == '\\' and shell == 'bash' and i + 1 < len(segment):
            cur.append(segment[i + 1])
            have = True
            i += 2
            continue
        cur.append(ch)
        have = True
        i += 1
    if have:
        tokens.append(Token(''.join(cur), quoted))
    return tokens


def basename(value):
    """Lower-case program name: path and .exe/.cmd removed."""
    name = re.split(r'[\\/]', value)[-1].lower()
    for ext in ('.exe', '.cmd'):
        if name.endswith(ext):
            name = name[:-len(ext)]
    return name


def redirection(token):
    """(is_redirection, glued_target or '') for an unquoted token."""
    if token.quoted:
        return False, ''
    m = REDIRECT.match(token.value)
    if not m or not re.match(r'^(?:\d*|&)?(?:>>?|<)', token.value):
        return False, ''
    return True, m.group('target')


def all_segments(text, shell='bash', depth=0):
    """Segments of the command plus, recursively, segments inside quoted tokens
    that hold spaces or separators (R8: `bash -c "git push"`). Each item is
    (segment_text, tokens)."""
    out = []
    for seg in split_segments(text, shell):
        toks = tokenize(seg, shell)
        out.append((seg, toks))
        if depth < 3:
            for t in toks:
                if t.quoted and re.search(r'[\s;&|`]', t.value):
                    out += all_segments(t.value, shell, depth + 1)
    return out
