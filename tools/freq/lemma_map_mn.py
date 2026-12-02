#!/usr/bin/env python3
"""낱말꼴 → (기본형, 접사 토큰) 대응표를 만든다 — 형태소 사전(hunspell 형식 mn_MN.aff/.dic, 저장소에 넣지 않음)으로 묶는다.
  <venv>/bin/python tools/freq/lemma_map_mn.py <사전 경로(확장자 없이)>   → data/freq/mn_lemma_map.json
- 대상: data/freq/mn_wordforms.json 의 낱말꼴 + 회화 150편의 낱말꼴.
- 사전에 없는 꼴(사람 이름·외래 고유명·오타·감탄 소리)은 null — 셈에서 뺀다(NOTICES 12-01 「반드시 원형으로 묶어 센다」).
- 용언은 어간에 「-」를 붙여 적는다. 접사 토큰(격·어미)은 떼어 낸 꼬리를 알려진 접사 꼴로 읽어 붙인다(일본어 방식, 2026-11-03 사용자 지시)."""
import glob, json, pathlib, re, sys
from spylls.hunspell import Dictionary
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/freq'))
from cliff_mn import AFF, PCASE, NO  # noqa: E402
FORMS = sorted([(f, k.replace('dat1', 'dat')) for k, (fs, _) in AFF.items() for f in fs.split()] + [(f, 'gen') for f in ('н', 'ы', 'ий')] + [(f, 'acc') for f in ('г',)], key=lambda x: -len(x[0]))
KEEP = NO | set('сайн дээр байна биш гэж бол юм нь л ч уу үү вэ бэ шүү дээ даа биз өө за'.split())


FIX = {'руу': ['руу'], 'рүү': ['руу'], 'луу': ['руу'], 'лүү': ['руу'], 'энийг': ['энэ', '-acc'], 'тэрнийг': ['тэр', '-acc'], 'тэрний': ['тэр', '-gen'],
       'хүсч': ['хүс-', '-convj'], 'юум': ['юм'], 'биздээ': ['биз'], 'яахав': ['яа-', '-inf']}


def tail(rem):
    """꼬리 글자열을 접사 토큰으로(뒤에서부터, 최대 3개). 다 못 읽으면 읽은 만큼만."""
    out = []
    for _ in range(3):
        for f, k in FORMS:
            if rem.endswith(f):
                out.insert(0, '-' + k); rem = rem[:-len(f)]; break
        else:
            break
    return out, rem == '' or len(rem) <= 2


def main(dic):
    d = Dictionary.from_files(dic)
    words = set(json.load(open(ROOT / 'data/freq/mn_wordforms.json', encoding='utf-8')))
    for p in glob.glob(str(ROOT / 'app/assets/data/dialogues/R[0-4]/*/*.json')):
        for t in json.load(open(p, encoding='utf-8'))['turns']:
            words |= {w.lower().replace('ё', 'е') for w in re.findall(r'[А-Яа-яЁёӨөҮү]+', re.sub(r'\{[a-z_]+\}', ' ', t['tl']))}
    l0 = ROOT / 'data/l0/mn_l0_draft.json'  # L0 「자주 쓰는 문장」 초안의 낱말꼴도 같은 사전으로
    if l0.exists():
        for x in json.load(open(l0, encoding='utf-8'))['sentences']:
            words |= {w.lower().replace('ё', 'е') for w in re.findall(r'[А-Яа-яЁёӨөҮү]+', x['tl'])}
    out = {}
    for w in sorted(words):
        if w in PCASE:
            b, k = PCASE[w]; out[w] = [b] + (['-' + k] if k else []); continue
        if w in FIX:
            out[w] = FIX[w]; continue
        fs = list(d.lookuper.good_forms(w))
        if not fs and 'е' in w:  # 빈도표는 ё 를 е 로 합쳐 두었다 — ё 로 되돌려 찾는다(хоер = хоёр)
            for i, ch in enumerate(w):
                if ch == 'е':
                    v = w[:i] + 'ё' + w[i + 1:]
                    fs = list(d.lookuper.good_forms(v))
                    if fs:
                        fs = [type('F', (), {'stem': f.stem.replace('ё', 'е'), 'suffix': f.suffix})() for f in fs]; break
        fs = [f for f in fs if f.stem and f.stem[0].islower()]  # 대문자로만 있는 표제어 = 고유명
        if not fs:
            out[w] = None; continue
        self_ = any(f.stem == w for f in fs)
        if w in KEEP and self_:
            out[w] = [w]; continue
        aff = [f for f in fs if f.stem != w and w.startswith(f.stem)]
        verb = [f for f in aff if f.suffix and str(f.suffix.flag).startswith('F')]
        if verb:
            st = min((f.stem for f in verb), key=len); toks, _ = tail(w[len(st):])
            out[w] = [st + '-'] + toks; continue
        best = None
        for f in sorted(aff, key=lambda f: len(f.stem)):
            toks, ok = tail(w[len(f.stem):])
            if ok and toks and not (self_ and len(w) - len(f.stem) == 1):
                best = [f.stem] + toks; break
        out[w] = best or ([w] if self_ or not aff else [min((f.stem for f in aff), key=len)])
    (ROOT / 'data/freq/mn_lemma_map.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    print('낱말꼴', len(out), '사전에 없음', sum(v is None for v in out.values()))


if __name__ == '__main__':
    main(sys.argv[1])
