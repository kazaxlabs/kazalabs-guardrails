"""T1-R7 replay (D115-D117): does R7's claim finder still fire on real claims and stay quiet on false fires?

    python -I score_t1_r7.py --repo <clone> --corpus <t1-r7-corpus.jsonl> --labels <t1-r7-labels.json>

For each labelled row, runs stop_hook.split_claims on the text R7 read at the block. A row "fires" when any claim
word is left. Exit 0 only if every must-fire row fires, false fires on must-stay-quiet rows are <= the ceiling,
and no labelled row is unscorable (missing text counts as a failure). Unlabelled rows are reported, not scored.
Agent-authored scorer over agent-authored code (EG-7); the labels are the owner's. Standard library only.
"""
import json
import sys


def opt(argv, name):
    return argv[argv.index(name) + 1] if name in argv else None


def main(argv):
    repo, corpus, labels_path = opt(argv, '--repo'), opt(argv, '--corpus'), opt(argv, '--labels')
    if not (repo and corpus and labels_path):
        print(__doc__, file=sys.stderr)
        return 2
    sys.path.insert(0, repo)
    from kazalabs_guardrails.stop_hook import split_claims
    labels = json.load(open(labels_path, encoding='utf-8'))
    rows = {}
    for line in open(corpus, encoding='utf-8'):
        r = json.loads(line)
        rows[(r['session'], r['time'])] = r
    fails, unscorable = [], []
    for kind in ('must_fire', 'must_stay_quiet'):
        for item in labels[kind]:
            r = rows.get((item['session'], item['time']))
            if not r or not r.get('text'):
                unscorable.append(item['n'])
                print(f"{kind} #{item['n']} unscorable")
                continue
            found, skipped = split_claims(r['text'])
            fires = bool(found)
            ok = fires if kind == 'must_fire' else not fires
            print(f"{kind} #{item['n']} {'fire' if fires else 'quiet'} {'ok' if ok else 'WRONG'} claims={sorted(set(found))} skipped={sorted(set(skipped))}")
            if not ok:
                fails.append((kind, item['n']))
    labelled = {(i['session'], i['time']) for k in ('must_fire', 'must_stay_quiet') for i in labels[k]}
    for key, r in rows.items():
        if key not in labelled:
            found = split_claims(r['text'])[0] if r.get('text') else None
            print(f"unscored #{r['n']} {'no text' if found is None else ('fire ' + str(sorted(set(found))) if found else 'quiet')}")
    misses = [n for k, n in fails if k == 'must_fire']
    false_fires = [n for k, n in fails if k == 'must_stay_quiet']
    print(f"N corpus {len(rows)}; labelled {len(labelled)} (must-fire {len(labels['must_fire'])}, must-stay-quiet {len(labels['must_stay_quiet'])})")
    print(f"must-fire misses: {misses}; false fires: {false_fires} (ceiling {labels['ceiling']}); unscorable: {unscorable}")
    ok = not misses and len(false_fires) <= labels['ceiling'] and not unscorable
    print('T1-R7:', 'pass' if ok else 'fail')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
