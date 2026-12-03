#!/usr/bin/env python3
"""번역 담당이 쓴 번호순 목록 data/i18n/work/<코드>.json → 번역 원고 data/i18n/tr/<코드>.json, 그리고 스스로 검사.

  python3 tools/i18n/assemble.py <코드>

work/src.json = [[종류, 한국어], …] 과 같은 길이·같은 순서의 문자열 목록이어야 한다. 번역하지 않는 항목은 "".
"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'data/i18n'
HAN = re.compile('[가-힣ㄱ-ㅎㅏ-ㅣ]'); PH = re.compile(r'\{\d+\}')
code = sys.argv[1]
src = json.loads((R / 'work/src.json').read_text(encoding='utf-8'))
tr = json.loads((R / f'work/{code}.json').read_text(encoding='utf-8'))
bad = []
notes = [l.split('\t') for l in (R / 'work/src_notes.tsv').read_text(encoding='utf-8').split('\n') if l]
STAR = {int(f[0]) for f in notes if '★' in f[3]}
if not isinstance(tr, list) or len(tr) != len(src): sys.exit(f'길이가 다름: 원본 {len(src)} · 번역 {len(tr) if isinstance(tr, list) else "목록 아님"}')
out = {'s': {}, 't': {}}; empty = 0
for i, ((kind, ko), v) in enumerate(zip(src, tr)):
    if not isinstance(v, str): bad.append((i, '문자열 아님')); continue
    if not v:
        empty += 1
        if i not in STAR: bad.append((i, '빈 값 — 옮겨야 하는 줄: ' + ko[:30]))
    elif i in STAR: bad.append((i, '★ 줄은 빈 값이어야 함: ' + ko[:30]))
    elif HAN.search(v): bad.append((i, '한글 남음: ' + v[:40]))
    elif sorted(PH.findall(ko)) != sorted(PH.findall(v)): bad.append((i, '자리표 다름: ' + ko[:30] + ' → ' + v[:40]))
    elif ko.count('\n') != v.count('\n'): bad.append((i, '줄바꿈 수 다름'))
    out[kind][ko] = v
for b in bad: print('✗', *b)
if bad: sys.exit(f'{len(bad)}개 어긋남 — 고친 뒤 다시')
(R / f'tr/{code}.json').write_text(json.dumps(out, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
print(f'{code}: 통과 — {len(src)}개 중 빈 값 {empty}')
