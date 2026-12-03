#!/usr/bin/env python3
"""전 언어앱 공용 화면 문구 번역표(~/talkverse/_shared/menu, uk 관리)를 data/i18n/tr/<코드>.json 에 얹는다.
원문이 같으면 표의 번역(shared 먼저, app/mn 이 이김). 표의 값이 "" 이면 일부러 비운 것 —
화면에서 숨길 수 있는 글(한글만으로 된 것)은 비우고, 아니면 지금 번역을 둔다. 표에 없는 문구는 그대로."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parents[2] / 'data/i18n/tr'
M = Path.home() / 'talkverse/_shared/menu'
HIDE = re.compile(r'''^[가-힣ㄱ-ㅎㅏ-ㅣ\s\d.,!?~…"'“”‘’()\-·/:]+$''')
load = lambda p: json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
for p in sorted(R.glob('*.json')):
    tb = {**load(M / f'shared/{p.name}'), **load(M / f'app/mn/{p.name}')}
    d = load(p); n = e = kept = 0
    for sec in ('s', 't'):
        for k, v in d.get(sec, {}).items():
            if k not in tb or tb[k] == v: continue
            if tb[k] == '' and not (sec == 's' and HIDE.match(k)): kept += 1; continue
            d[sec][k] = tb[k]; n += 1; e += tb[k] == ''
    p.write_text(json.dumps(d, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
    print(f'{p.stem}: 바꿈 {n} (비움 {e}) · 표는 빈값이나 둠 {kept}')
