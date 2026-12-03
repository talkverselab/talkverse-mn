#!/usr/bin/env python3
"""검토 담당이 쓴 고침 목록 data/i18n/review/<코드>.fix.json({번호: 새 번역}) → data/i18n/tr/<코드>.json 에 반영.
  python3 tools/i18n/apply_fix.py <코드> [--check]     --check = 검사만 하고 쓰지 않는다. 번호는 review/ctx.json 순서."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'data/i18n'
HAN = re.compile('[가-힣ㄱ-ㅎㅏ-ㅣ]'); PH = re.compile(r'\{\d+\}')
code = sys.argv[1]; ctx = json.loads((R / 'review/ctx.json').read_text(encoding='utf-8'))
fix = json.loads((R / f'review/{code}.fix.json').read_text(encoding='utf-8'))
d = json.loads((R / f'tr/{code}.json').read_text(encoding='utf-8')); bad = []; n = 0
for i, v in fix.items():
    kind, ko, _ = ctx[int(i)]
    if not isinstance(v, str): bad.append((i, '문자열 아님')); continue
    if v:
        if HAN.search(v): bad.append((i, '한글 남음: ' + v[:40]))
        elif sorted(PH.findall(ko)) != sorted(PH.findall(v)): bad.append((i, '자리표 다름: ' + ko[:30] + ' → ' + v[:40]))
        elif ko.count('\n') != v.count('\n'): bad.append((i, '줄바꿈 수 다름'))
    if d[kind].get(ko, '') != v: n += 1
    d[kind][ko] = v
for b in bad: print('✗', *b)
if bad: sys.exit(f'{len(bad)}개 어긋남 — 고친 뒤 다시')
if '--check' not in sys.argv: (R / f'tr/{code}.json').write_text(json.dumps(d, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
print(f'{code}: 통과 — 고침 {n}개' + (' (검사만)' if '--check' in sys.argv else ''))
