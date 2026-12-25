#!/usr/bin/env python3
"""깔린 앱(빌드 64 이하)의 회화 낱말 칩용 열쇠 — 그 앱은 한국어 뜻을 「/」에서 먼저 자르고 번역을 찾아서
「있다/이다」→「있다」가 번역에 없으면 한국어가 그대로 나온다. 잘린 앞쪽 열쇠에 번역의 앞쪽을 넣어 준다.

  python3 tools/i18n/chip_keys.py      # content_tr/<코드>/words.json 에 더함(이미 있는 열쇠는 그대로) → pack_content.py --upload
"""
import csv
import glob
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def old_first(ko):
    return re.split(r'[,;·/]', ko)[0].strip()


def short(v):
    m = re.match(r'(?:\([^)]*\)|[^,;·/(])+', v)
    return m.group(0).strip() if m else v


def main():
    kos = [r['ko'] for r in csv.DictReader(open(REPO / 'app/assets/data/freq/mn_words.csv', encoding='utf-8'))]
    ui = json.loads((REPO / 'data/i18n/ui_src.json').read_text(encoding='utf-8'))['s']
    for d in sorted(glob.glob(str(REPO / 'data/i18n/content_tr/*'))):
        m = {}
        for p in sorted(glob.glob(d + '/*.json')):
            m.update({k: v for k, v in json.loads(Path(p).read_text(encoding='utf-8')).items() if v})
        p = Path(d) / 'words.json'
        w = json.loads(p.read_text(encoding='utf-8'))
        n = 0
        for ko in kos:
            f = old_first(ko)
            if f != ko and f not in m and f not in ui and m.get(ko):
                m[f] = w[f] = short(m[ko])
                n += 1
        p.write_text(json.dumps(w, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
        print(Path(d).name, n)


if __name__ == '__main__':
    main()
