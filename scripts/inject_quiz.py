#!/usr/bin/env python3 -I
"""Validate data/quiz/NN.json and inject them into the app as `const QZ`.

Usage: python3 -I scripts/inject_quiz.py [--write]
Each NN.json is a list of [kind, question, [options], answer_index, explanation]
  kind: "b" book-style, "p" past-exam style, "r" rule application
Without --write it only validates.
"""
import json, glob, os, re, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = os.path.join(root, 'app', 'English Final Revision.html')
nrules = {}
for f in glob.glob(os.path.join(root, 'data/rules/*.json')):
    nrules[int(os.path.basename(f)[:2])] = len(json.load(open(f)))
qz, bad, seen = {}, 0, set()
for f in sorted(glob.glob(os.path.join(root, 'data/quiz/[0-9][0-9].json'))):
    tid = int(os.path.basename(f)[:2]); items = json.load(open(f))
    for i, x in enumerate(items):
        k, q, o, a, e = x
        err = None
        if k not in 'bpr': err = 'kind'
        elif len(o) != 4 or len(set(o)) != 4: err = 'need 4 distinct options'
        elif not isinstance(a, int) or not 0 <= a < 4: err = 'answer index'
        elif not e.strip(): err = 'explanation'
        else:
            m = re.search(r'📘 নিয়ম ([০-৯]+)', e)
            if m:
                n = int(m.group(1).translate(str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789')))
                if n > nrules.get(tid, 0): err = f'rule {n} missing'
        if (tid, q, tuple(o)) in seen: err = 'duplicate question'
        seen.add((tid, q, tuple(o)))
        if err: bad += 1; print(f'{os.path.basename(f)} #{i+1}: {err}: {q[:50]}')
    import random
    rng = random.Random(tid * 1000 + 7); out = []
    for k, q, o, a, e in items:  # fixed seed: shuffle options so the answer is not always in the same slot
        idx = list(range(4)); rng.shuffle(idx)
        out.append([k, q, [o[i] for i in idx], idx.index(a), e])
    qz[tid] = out
print(f'{sum(len(v) for v in qz.values())} questions in {len(qz)} topics, {bad} problems')
if bad: sys.exit(1)
if '--write' in sys.argv:
    s = open(app, encoding='utf-8').read()
    blob = '/*QZ-START*/const QZ=' + json.dumps({str(k): v for k, v in qz.items()}, ensure_ascii=False, separators=(',', ':')) + ';/*QZ-END*/'
    if '/*QZ-START*/' in s:
        s = re.sub(r'/\*QZ-START\*/.*?/\*QZ-END\*/', lambda m: blob, s, flags=re.S)
    else:
        i = s.index('\nconst MED='); j = s.index('\n', i + 1)
        s = s[:j + 1] + blob + '\n' + s[j + 1:]
    open(app, 'w', encoding='utf-8').write(s); print('written')
