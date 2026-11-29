#!/usr/bin/env python3
"""Per-topic coverage audit: book questions, missing/thin explanations, past-question chapters.

Usage: python3 -I scripts/audit_questions.py
"""
import json, re, collections, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = (ROOT / "app" / "English Final Revision.html").read_text(encoding="utf-8")
names = dict((int(i), n) for i, n in re.findall(r"\[(\d+),'([^']+)',\[\[", APP))

THIN = 25  # explanations shorter than this many chars count as thin
stats = collections.defaultdict(lambda: [0, 0, 0, 0])  # total, none, thin, mcq
for line in (ROOT / "data/questions/questions_all.txt").read_text(encoding="utf-8").splitlines():
    p = line.split("|")
    if len(p) < 6:
        continue
    t = int(p[0]); s = stats[t]
    s[0] += 1
    exp = p[6].strip() if len(p) > 6 else ""
    if not exp: s[1] += 1
    elif len(exp) < THIN: s[2] += 1
    if p[4].strip(): s[3] += 1

print(f"{'#':>2} {'topic':38} {'qs':>4} {'mcq':>4} {'no-exp':>6} {'thin':>5}")
tot = [0, 0, 0, 0]
for t in sorted(stats):
    s = stats[t]
    print(f"{t:>2} {names.get(t, '?')[:38]:38} {s[0]:>4} {s[3]:>4} {s[1]:>6} {s[2]:>5}")
    tot = [a + b for a, b in zip(tot, s)]
print(f"{'':>2} {'TOTAL':38} {tot[0]:>4} {tot[3]:>4} {tot[1]:>6} {tot[2]:>5}")

d = json.loads((ROOT / "data/medical_past_questions/MediEnglish.json").read_text(encoding="utf-8"))
cm = ROOT / "data/rules/chapter_map.json"
mapped = json.loads(cm.read_text(encoding="utf-8")) if cm.exists() else {}
ch = collections.Counter(q["chapter"] for q in d["questions"])
print("\nPast-question chapters not in data/rules/chapter_map.json:")
for c, n in ch.most_common():
    if c not in mapped:
        print(f"  {n:>3} {c}")
