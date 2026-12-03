#!/usr/bin/env python3
"""젬마 바꿔쓰기 학습셋: 밑글(draft)·젬마 변형(gemma)·검토본(picked)·확정본(final) → data/train/paraphrase/mn.jsonl
  한 줄 = 회화 한 턴. 버린 까닭은 data/train/paraphrase/dropped_why_mn.tsv(편·줄·변형 번호·까닭)에서 읽는다.
  python3 tools/paraphrase_trainset_mn.py [--dump]   --dump = 까닭을 적어야 할 변형 목록을 찍는다"""
import json, re, sys, shutil, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent; D = R / 'data/newtalk/l2'; O = R / 'data/train/paraphrase'
LINE = re.compile(r'(\d+) ([AB]) \((\w+)\): (.+?) / (.+?)(?:\s+\[(.+?)\])?$')
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
def rows(p): return {int(m[1]): m for m in (LINE.match(l) for l in p.read_text(encoding='utf-8').splitlines()) if m}
SRC = {}; cur = None
for l in (D / 'pick/_src.txt').read_text(encoding='utf-8').splitlines():
    if l.startswith('## '): cur = l[3:5]; SRC[cur] = []
    elif cur and re.match(r'[GSCD]\|', l): SRC[cur].append(l[0])
WHY = {}
f = O / 'dropped_why_mn.tsv'
if f.exists():
    for l in f.read_text(encoding='utf-8').splitlines():
        if l and not l.startswith('#'):
            e, n, v, w = l.split('\t'); WHY[(e, int(n), int(v))] = w
out = []; cnt = collections.Counter(); dump = []
for g in sorted((D / 'gemma').glob('l2_talk_*.json')):
    i = g.stem; e = i[-2:]
    dr, pk, fn = rows(D / 'draft' / f'{i}.md'), rows(D / 'picked' / f'{i}.md'), rows(D / 'final' / f'{i}.md')
    gv = {l['n']: l['v'] for l in json.load(open(g))['lines']}
    for n in range(1, 13):
        code = SRC[e][n - 1]; src = {'G': 'g', 'S': 'g', 'C': 'gc', 'D': 'd'}[code]
        base, vs, picked, final = dr[n][4], gv.get(n, []), pk[n][4], fn[n][4]
        dropped = []
        for k, v in enumerate(vs):
            if src == 'g' and norm(v) == norm(picked): continue
            w = WHY.get((e, n, k + 1))
            if w: dropped.append({'text': v, 'why': w})
            elif src != 'g': dump.append(f'{e}\t{n}\t{k + 1}\t\t# {code} 밑글: {base} | 변형: {v} | 고른 것: {picked}')
        r = {'lang': 'mn', 'dialogue': i, 'turn': n, 'level': 'L2', 'speaker': dr[n][2], 'base': base, 'ko': fn[n][5],
             'variants': vs or None, 'final': final, 'source': src, 'dropped': dropped,
             'review': picked if norm(picked) != norm(final) else None, 'model': 'gemma4:31b-it-qat', 'date': '2026-12-03'}
        if norm(dr[n][5]) != norm(fn[n][5]): r['ko_base'] = dr[n][5]
        if code == 'S': r['same_as_base'] = True
        out.append(r); cnt[src] += 1; cnt['dropped'] += len(dropped); cnt['review'] += bool(r['review'])
if '--dump' in sys.argv: print('\n'.join(dump)); sys.exit()
(O / 'mn.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in out), encoding='utf-8')
T = pathlib.Path.home() / 'talkverse/train/paraphrase'; T.mkdir(parents=True, exist_ok=True)
shutil.copy(O / 'mn.jsonl', T / 'mn.jsonl')
print(len(out), '줄', dict(cnt), '까닭 없는 변형', len(dump))
