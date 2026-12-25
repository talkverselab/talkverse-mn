#!/usr/bin/env python3
"""문화 점검 고친 줄(12-25) 넣기.  python3 data/review/apply_culture_fix.py [--write]  — 글자만 바꾸고 rd 는 normalize_pron 으로."""
import glob, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'scripts'))
from normalize_pron import transliterate
F = json.loads((R / 'data/review/culture_fix_20261225.json').read_text())
P = {json.load(open(f))['id']: f for f in glob.glob(str(R / 'app/assets/data/dialogues/R*/*/*.json'))}
D = {}
g = lambda i: D.setdefault(i, json.load(open(P[i], encoding='utf-8')))
def dump(d, f): open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=IND(f)) + ('\n' if RAW[f].endswith('\n') else ''))
RAW = {f: open(f, encoding='utf-8').read() for f in P.values()}
def IND(f):
    l = RAW[f].split('\n')[1]; return len(l) - len(l.lstrip())
n = 0
for e in F['edits']:
    t = next(t for t in g(e['id'])['turns'] if t['num'] == e['num'])
    if e['tl'] != t['tl']: t['rd'] = transliterate(e['tl']); n += 1
    for k in ('tl', 'ko', 'note', 'emotion', 'segs'):
        if k in e: t[k] = e[k]
for m in F['meta']:
    for k in ('title', 'scene', 'goal', 'expressions'):
        if k in m: g(m['id'])[k] = m[k]
if '--write' in sys.argv:
    for i, d in D.items(): dump(d, P[i])
print(len(D), '편', len(F['edits']), '줄, 몽골어 바뀜', n)
