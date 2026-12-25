#!/usr/bin/env python3
"""회화 줄의 낱말 칩 자료(`lemmas` [[표면형, 기본형]] · `nolemmas` [표면형]) 검사(uk 12-26 WORDCHECK2 다).

  python3 tools/lemma_data.py         # 검사만(어긋나면 끝 코드 1)
  python3 tools/lemma_data.py --drop  # 어긋난 줄의 칩 자료를 지움 → 앱이 그 줄만 접사 분석으로 만든다

문장을 고치면 칩 자료도 고친다: 표면형은 문장에 있는 그대로, 기본형은 단어장(mn_words.csv)의 낱말, 단어장에 없으면 표면형 소문자.
단어장에 같은 글자가 있어도 이 문장에서 다른 뜻(그냥의 зүгээр, 사람 이름)이면 nolemmas 에 적는다.
두 글자 기능어(би·уу…)는 적지 않아도 된다."""
import csv
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'app/assets/data'


def bad(t, words):
    lem, no = t.get('lemmas'), t.get('nolemmas') or []
    if lem is None and not no:
        return None
    text = re.sub(r'\{[a-z_]+\}', '', t.get('tl') or t.get('es') or '')
    ws = {w for w in re.findall(r'[^\W\d_](?:[^\W\d_]|-)*|-+', text) if len(w) >= 2}
    out = []
    given = {l[0] for l in lem or []} | set(no)
    if given - ws:
        out.append(f'문장에 없는 칩 {given - ws}')
    miss = {w for w in ws - given if len(w) > 2 or w.lower() not in words}
    if miss:
        out.append(f'빠진 낱말 {miss}')
    for s, b, *_ in lem or []:
        if b.lower() not in words and b != s.lower():
            out.append(f'단어장에 없는 기본형 {s}→{b}')
    return out


def main():
    drop, n, k = '--drop' in sys.argv, 0, 0
    words = {r['word'].lower() for r in csv.DictReader(open(ROOT / 'freq/mn_words.csv', encoding='utf-8'))}
    for p in sorted(glob.glob(str(ROOT / 'dialogues/**/*.json'), recursive=True)):
        s = Path(p).read_text(encoding='utf-8')
        j = json.loads(s)
        for d in j.get('episodes') or ([j] if 'turns' in j else []):
            for t in d['turns']:
                b = bad(t, words)
                k += b is not None
                if not b:
                    continue
                n += 1
                print(d['id'], t['num'], ' · '.join(b))
                if drop:  # 형식을 지키려고 그 줄 묶음의 글자만 지운다
                    i = s.index(json.dumps(t.get('tl') or t.get('es'), ensure_ascii=False))
                    e = s.index('\n  }', i)
                    s = s[:i] + re.sub(r',\n\s*"(?:no)?lemmas": \[.*\](?=,?\n|$)', '', s[i:e]) + s[e:]
        if drop:
            json.loads(s)
            Path(p).write_text(s, encoding='utf-8')
    print(f'칩 자료 {k}줄 · 어긋남 {n}줄')
    sys.exit(1 if n and not drop else 0)


if __name__ == '__main__':
    main()
