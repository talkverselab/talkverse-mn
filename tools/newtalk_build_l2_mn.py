#!/usr/bin/env python3
"""새 L2: 밑글(draft) + 줄 고르기(pick/_src.txt) → 검토본 data/newtalk/l2/picked/<id>.md (제미나이 검수 전).
줄 끝 [출처]: 젬마 / 젬마(밑글과 같음) / 젬마→Claude / 밑글.   python3 tools/newtalk_build_l2_mn.py"""
import re, json, pathlib, collections
D = pathlib.Path(__file__).resolve().parent.parent / 'data/newtalk/l2'
SRC = {'G': '젬마', 'S': '젬마(밑글과 같음)', 'C': '젬마→Claude', 'D': '밑글'}
(D / 'picked').mkdir(exist_ok=True); tot = collections.Counter(); n = 0
for blk in (D / 'pick/_src.txt').read_text(encoding='utf-8').split('\n## ')[1:]:
    num, *ls = blk.strip().split('\n'); i = f'l2_talk_{num.strip()}'
    dr = (D / 'draft' / f'{i}.md').read_text(encoding='utf-8').splitlines()
    head = [l for l in dr if not re.match(r'\d', l)]; body = [l for l in dr if re.match(r'\d', l)]
    assert len(ls) == len(body) == 12, (i, len(ls))
    out = head[:]
    for l, d in zip(ls, body):
        s, mn, *ko = l.split('|'); pre, rest = d.split(': ', 1); dmn, dko = rest.split(' / ')
        if s == 'S': assert mn == dmn, (i, mn, dmn)
        w = len(re.findall(r'[А-Яа-яЁёӨөҮү]+', mn)); assert w <= 9, (i, mn, w)
        out.append(f'{pre}: {mn} / {ko[0] if ko else dko}  [{SRC[s]}]'); tot[SRC[s]] += 1
    (D / 'picked' / f'{i}.md').write_text('\n'.join(out) + '\n', encoding='utf-8'); n += 1
print(n, '편', dict(tot))
