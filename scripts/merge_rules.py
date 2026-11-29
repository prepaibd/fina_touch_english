#!/usr/bin/env python3
"""Validate and merge rules + explanations into questions_all.txt and the app.

Usage: python3 -I scripts/merge_rules.py [--write]
Without --write it only validates. Reads data/rules/NN.json and
data/questions/explanations_*.txt (topic|number|rule_no|explanation).
"""
import json, re, sys, glob, shutil, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
QF = ROOT / "data/questions/questions_all.txt"
APP = ROOT / "app/English Final Revision.html"
BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")

rules = {int(p.stem): json.loads(p.read_text("utf-8")) for p in sorted((ROOT / "data/rules").glob("[0-9][0-9].json"))}
expl = {}
for f in sorted(glob.glob(str(ROOT / "data/questions/explanations_*.txt"))):
    for ln in pathlib.Path(f).read_text("utf-8").splitlines():
        if ln.strip():
            t, n, r, e = ln.split("|")
            expl[(int(t), int(n))] = (int(r), e.strip())

errors = []
for t, rs in rules.items():
    for i, r in enumerate(rs, 1):
        if len(r) != 4 or not all(isinstance(x, str) and x.strip() for x in r):
            errors.append(f"rule {t}.{i}: needs 4 non-empty strings")

lines = QF.read_text("utf-8").splitlines()
out, seen, changed = [], set(), 0
for ln in lines:
    p = ln.split("|")
    while len(p) < 7:
        p.append("")
    key = (int(p[0]), int(p[1]))
    if key in expl:
        r, e = expl[key]
        seen.add(key)
        if r < 1 or r > len(rules.get(key[0], [])):
            errors.append(f"{key}: rule {r} does not exist")
        opts = p[4].split("~") if p[4] else None
        if opts and p[5] not in opts:
            errors.append(f"{key}: answer not in options")
        p[6] = f"{e} 📘 নিয়ম {str(r).translate(BN)}"
        changed += 1
    out.append("|".join(p).rstrip("|") if not p[6] else "|".join(p))
for k in expl:
    if k not in seen:
        errors.append(f"{k}: explanation for a question that does not exist")


# ---- medical (past-question) explanations: data/medical/explanations_med_*.txt  (topic|idx|rule_no|text)
HTML0 = APP.read_text("utf-8")
mm = re.search(r"const MED=(\{.*?\});\n", HTML0, re.S)
MED = json.loads(mm.group(1))
med_changed = 0
for f in sorted(glob.glob(str(ROOT / "data/medical/explanations_med_*.txt"))):
    for ln in pathlib.Path(f).read_text("utf-8").splitlines():
        if not ln.strip():
            continue
        t, i, r, e = ln.split("|")
        t, i, r = int(t), int(i), int(r)
        if str(t) not in MED or i >= len(MED[str(t)]):
            errors.append(f"med {t}|{i}: no such medical question"); continue
        if r < 1 or r > len(rules.get(t, [])):
            errors.append(f"med {t}|{i}: rule {r} does not exist"); continue
        item = MED[str(t)][i]
        item[5] = f"{e.strip()} 📘 নিয়ম {str(r).translate(BN)}"
        med_changed += 1
print(f"medical explanations applied: {med_changed}")
print(f"rules topics: {sorted(rules)}  explanations: {len(expl)}  applied: {changed}")
if errors:
    print("\n".join(errors)); sys.exit(1)
print("validation OK")
if "--write" not in sys.argv:
    sys.exit(0)

(ROOT / "archive").mkdir(exist_ok=True)
shutil.copy(APP, ROOT / "archive/English_Final_Revision_before_rules.html")
shutil.copy(QF, ROOT / "archive/questions_all_before_rules.txt")
QF.write_text("\n".join(out) + "\n", "utf-8")

html = APP.read_text("utf-8")
raw_new = "\n".join(out)
html, n = re.subn(r"(const RAW=String\.raw`)(.*?)(`;)", lambda m: m.group(1) + raw_new + m.group(3), html, count=1, flags=re.S)
assert n == 1, "RAW block not found"
m = re.search(r"(const RULES = \{\n)(.*?)(\n\};)", html, re.S)
entries = re.findall(r"^(\d+):\[.*?(?=^\d+:\[|\Z)", m.group(2) + "\n", re.S | re.M)
raw_entries = {int(mm.group(1)): mm.group(0).rstrip().rstrip(",") for mm in re.finditer(r"^(\d+):\[.*?(?=^\d+:\[|\Z)", m.group(2) + "\n", re.S | re.M)}
for t in sorted(rules):  # replaces an existing topic's rules, or adds the topic
    raw_entries[t] = f"{t}:[\n" + ",\n".join(" " + json.dumps(r, ensure_ascii=False) for r in rules[t]) + "]"
html = html[:m.start(2)] + ",\n".join(raw_entries[k] for k in raw_entries) + html[m.end(2):]
html, n2 = re.subn(r"const MED=\{.*?\};\n", lambda m: "const MED=" + json.dumps(MED, ensure_ascii=False, separators=(",", ":")) + ";\n", html, count=1, flags=re.S)
assert n2 == 1, "MED block not found"
APP.write_text(html, "utf-8")
print("written; backups in archive/")
