#!/usr/bin/env python3
"""회화의 절벽구간 커버률 — 구간 낱말(기본형, 접사 토큰은 뺌) 가운데 회화에 한 번 이상 나온 수.
  python3 tools/freq/talk_coverage_mn.py [--missing L1]   → data/freq/talk_coverage_mn.json
묶음: 앱 회화(app/assets/data/dialogues) · 새 L2(data/newtalk/l2 — final 이 있으면 그것, 없으면 gemini_out·draft)."""
import csv, json, re, sys, glob, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
LEM = json.load(open(R / 'data/freq/mn_lemma_map.json', encoding='utf-8'))
order = [r[0] for r in list(csv.reader(open(R / 'data/freq/mn_freq.csv', encoding='utf-8')))[1:]]
B = [('L0', 0, 42), ('L1', 42, 272), ('L2', 272, 1016), ('L3', 1016, 2130)]
band = {n: [w for w in order[a:b] if not w.startswith('-')] for n, a, b in B}
W = re.compile(r'[А-Яа-яЁёӨөҮү]+')
lem = lambda text: {LEM[w][0] for w in (x.lower() for x in W.findall(text)) if LEM.get(w)}

app = {}
for f in glob.glob(str(R / 'app/assets/data/dialogues/*/*/*.json')):
    d = json.load(open(f, encoding='utf-8')); app[d['id']] = lem(' '.join(t['tl'] for t in d['turns']))
new = {}
D = R / 'data/newtalk/l2'
for p in json.load(open(D / 'plan.json')):
    for sub in ('final', 'gemini_out', 'draft'):
        f = D / sub / f"{p['id']}.md"
        if f.exists():
            new[p['id']] = lem(' '.join(l.split(' / ')[0] for l in f.read_text(encoding='utf-8').splitlines() if re.match(r'\d+ [ABC] ', l))); break
sets = {'앱 회화': set().union(*app.values()), '새 L2': set().union(*new.values()) if new else set()}
sets['합계'] = sets['앱 회화'] | sets['새 L2']
out = {'episodes': {'앱 회화': len(app), '새 L2': len(new)}, 'bands': []}
print(f"앱 회화 {len(app)}편 · 새 L2 {len(new)}편")
for n, a, b in B:
    row = {'band': n, 'words': len(band[n]), **{k: sum(w in s for w in band[n]) for k, s in sets.items()}}
    out['bands'].append(row)
    print(n, row['words'], *(f"{k} {row[k]} ({row[k] * 100 // row['words']}%)" for k in sets))
out['missing'] = {n: [w for w in band[n] if w not in sets['합계']] for n in band}
(R / 'data/freq/talk_coverage_mn.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
if '--missing' in sys.argv:
    print(' · '.join(out['missing'][sys.argv[sys.argv.index('--missing') + 1]]))
