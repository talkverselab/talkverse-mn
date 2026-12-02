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
# 예정 회화 수와 예상 커버(사용자 12-02 mn 창: 옛 회화는 거의 L3 로, L1·L2 는 새로 씀 — 50편으로 되나)
# 추정 = 자연히 섞여 나오는 낱말(지금 회화에서 무작위로 뽑은 편들의 평균) + 편마다 일부러 넣는 새 낱말(L1 5개 · L2 9개 — vi 경험의 한도)
import glob, random, statistics
tk = lambda text: {x for w in re.findall(r'[А-Яа-яЁёӨөҮү]+', re.sub(r'\{[a-z_]+\}', ' ', text)) for x in C.tokens(w.lower().replace('ё', 'е'))}
l0set = set().union(*[tk(x['tl']) for x in L0['sentences']])
old = collections.defaultdict(list)
for p in sorted(glob.glob(str(R / 'app/assets/data/dialogues/R[0-4]/*/*.json'))):
    d = json.load(open(p, encoding='utf-8')); old[d['region']].append(set().union(*[tk(t['tl']) for t in d['turns']]))
B = [set(order[E[1]:E[2]]), set(order[E[2]:E[3]]), set(order[E[3]:E[4]])]
random.seed(1)
def natural(n1, n2, band):
    v = []
    for _ in range(300):
        s = set(l0set)
        for e in random.sample(old['R1'], min(n1, len(old['R1']))): s |= e
        pool2 = old['R2'] + old['R3']
        for e in random.sample(pool2, min(n2, len(pool2))): s |= e
        v.append(len(s & band))
    return statistics.mean(v)
def est(n1, n2):
    a = min(len(B[0]), round(natural(n1, 0, B[0]) + 5 * n1)); b = min(len(B[1]), round(natural(n1, n2, B[1]) + 9 * n2))
    return {'n1': n1, 'n2': n2, 'l1': a, 'l2': b}
allold = set().union(*[e for v in old.values() for e in v])
data['forecast'] = {'bands': [len(x) for x in B], 'l0has': [len(l0set & B[0]), len(l0set & B[1])], 'plan': est(30, 20),
                    'alts': [est(30, n) for n in (20, 30, 40, 50)] + [est(20, 30)], 'oldEps': sum(len(v) for v in old.values()), 'oldL3': len(allold & B[2]), 'oldL2': len(allold & B[1])}
html = (R / 'tools/freq/cliff_artifact_mn.html').read_text(encoding='utf-8').replace('/*DATA*/', json.dumps(data, ensure_ascii=False))
(out / 'index.html').write_text(html, encoding='utf-8')
print(len(html), (out / 'words.json').stat().st_size)
