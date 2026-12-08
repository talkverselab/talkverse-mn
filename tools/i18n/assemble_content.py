#!/usr/bin/env python3
"""뜻풀이 번역 담당이 쓴 번호순 목록 data/i18n/content_work/<코드>/<묶음>.json → 번역 원고 data/i18n/content_tr/<코드>/<묶음>.json, 그리고 스스로 검사.

  python3 tools/i18n/assemble_content.py <코드> <묶음>      예: en c3

content_chunks/<묶음>.json 과 같은 길이·같은 순서의 문자열 목록이어야 한다. 번역하지 않는 항목은 "".
"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'data/i18n'
HAN = re.compile('[가-힣ㄱ-ㅎㅏ-ㅣ]'); PH = re.compile(r'\{[^{}]*\}')
key = lambda x: '|' + x.rsplit('|', 1)[1] if '|' in x else x
code, chunk = sys.argv[1], sys.argv[2]
src = json.loads((R / f'content_chunks/{chunk}.json').read_text(encoding='utf-8'))
tr = json.loads((R / f'content_work/{code}/{chunk}.json').read_text(encoding='utf-8'))
if not isinstance(tr, list) or len(tr) != len(src): sys.exit(f'길이가 다름: 원본 {len(src)} · 번역 {len(tr) if isinstance(tr, list) else "목록 아님"}')
bad, out, empty = [], {}, 0
for i, (row, v) in enumerate(zip(src, tr)):
    ko = row['ko']
    if not isinstance(v, str): bad.append((i, '문자열 아님')); continue
    if not v: empty += 1
    elif HAN.search(PH.sub('', v)): bad.append((i, '한글 남음: ' + v[:50]))
    elif sorted(map(key, PH.findall(ko))) != sorted(map(key, PH.findall(v))): bad.append((i, '자리표 다름: ' + ko[:30] + ' → ' + v[:50]))
    elif ko.count(' = ') and v.count('=') < ko.count(' = '): bad.append((i, '낱말 풀이 짝이 모자람(줄이 밀렸거나 짝이 빠짐): ' + ko[:40] + ' → ' + v[:50]))
    out[ko] = v
for b in bad: print('✗', *b)
if bad: sys.exit(f'{len(bad)}개 어긋남 — 고친 뒤 다시')
(R / f'content_tr/{code}').mkdir(parents=True, exist_ok=True)
(R / f'content_tr/{code}/{chunk}.json').write_text(json.dumps(out, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
print(f'{code} {chunk}: 통과 — {len(src)}개 중 빈 값 {empty}')
