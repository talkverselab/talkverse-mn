#!/usr/bin/env python3
"""절벽구간 분석 아티팩트(몽골어) — data/freq/cliff_analysis_mn.json → data/freq/artifact/index.html + words.json.
  python3 tools/freq/cliff_mn.py && python3 tools/freq/cliff_artifact_mn.py"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
A = json.load(open(R / 'data/freq/cliff_analysis_mn.json', encoding='utf-8'))
out = R / 'data/freq/artifact'
(out / 'words.json').write_text(json.dumps([{'level': l['level'], 'list': l['list']} for l in A['levels']], ensure_ascii=False), encoding='utf-8')
E = A['ends']
data = {'levels': [{k: v for k, v in l.items() if k != 'list'} for l in A['levels']], 'ends': E, 'old': A['old'], 'tokens': A['tokens'], 'types': A['types'],
        'talk': A['talk'], 'curves': A['curves'], 'glossed': A['glossed'], **{k: A[k] for k in ('rawTokens', 'dropped', 'wordOnly', 'affTop', 'affShare', 'plan', 'top')}}
# L0 「자주 쓰는 문장」 초안과 L0 낱말 커버
import csv, re, sys, collections
sys.path.insert(0, str(R / 'tools/freq')); import cliff_mn as C
L0 = json.load(open(R / 'data/l0/mn_l0_draft.json', encoding='utf-8'))
order = [w for w, _ in list(csv.reader(open(R / 'data/freq/mn_freq.csv', encoding='utf-8')))[1:]]; rank = {k: i + 1 for i, k in enumerate(order)}
cnt = collections.Counter(); lv = collections.Counter()
for x in L0['sentences']:
    for w in re.findall(r'[А-Яа-яЁёӨөҮү]+', x['tl']):
        for k in C.tokens(w.lower().replace('ё', 'е')) or ['?']:
            cnt[k] += 1; lv[next((n for n, e in zip(['L0', 'L0', 'L1', 'L2', 'L3'], E) if rank.get(k, 10 ** 9) <= e), '밖')] += 1
names = {w[0]: w[1] for l in A['levels'][:2] for w in l['list']}
data['l0'] = {'days': L0['days'], 'sentences': [[x['day'], x['tl'], x['rd'], x['ko']] for x in L0['sentences']], 'target': E[1],
              'covered': sum(k in cnt for k in order[:E[1]]), 'uses': [[names[i + 1], cnt[k]] for i, k in enumerate(order[:E[1]])], 'mix': dict(lv)}
html = (R / 'tools/freq/cliff_artifact_mn.html').read_text(encoding='utf-8').replace('/*DATA*/', json.dumps(data, ensure_ascii=False))
(out / 'index.html').write_text(html, encoding='utf-8')
print(len(html), (out / 'words.json').stat().st_size)
