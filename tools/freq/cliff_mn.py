#!/usr/bin/env python3
"""몽골어 절벽구간 분석(2026-12-01 방식, 공통 계산 = vi tools/freq/cliff_levels.py 와 같은 끊는 법).

  python3 tools/freq/cliff_mn.py            → data/freq/cliff_analysis_mn.json (+ data/freq/mn_freq.csv 다시 만듦)

- 빈도표: data/freq/mn_wordforms.json(낱말꼴별 횟수) → data/freq/mn_lemma_map.json(형태소 사전으로 기본형에 묶음, tools/freq/lemma_map_mn.py)으로 기본형 + 접사 토큰. 사전에 없는 꼴(이름·오타)은 뺀다.
  옛 규칙 기반 쪼개기(split, 2026-11-03 — 49·71·185·522)는 어형이 안 묶여 뒤 구간이 부풀었다(12-01 사용자 지적).
- 회화: app/assets/data/dialogues/R*/ 150편을 같은 규칙으로 쪼개 순위와 맞춘다. 줄 = 한 턴, 구두점·{name} 제거.
- 분석만. 앱의 구간·단원·기록 키는 바꾸지 않는다.
"""
import collections, csv, glob, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from normalize_pron import transliterate  # noqa: E402

AFF = {
    'abl': ('аас оос ээс өөс', 0), 'dat': ('ад од эд өд', 0), 'dat1': ('д т', 0), 'acc': ('ыг ийг', 0), 'gen': ('ын ийн ний', 0),
    'ins': ('аар оор ээр өөр гаар гээр', 0), 'com': ('тай той тэй', 0), 'dir': ('руу рүү луу лүү', 0), 'pl': ('ууд үүд нууд нүүд нар', 0),
    'refl': ('аа оо ээ өө', 0), 'prog': ('гаа гоо гээ гөө', 1),
    'pres': ('на но нэ нө', 1), 'pastp': ('сан сон сэн сөн', 1), 'past': ('лаа лоо лээ лөө', 1), 'hab': ('даг дог дэг дөг', 1),
    'cond': ('вал вол вэл вөл бал бол бэл бөл', 1), 'imp': ('аарай оорой ээрэй өөрэй', 1), 'desid': ('маар моор мээр мөөр', 1),
    'conv': ('аад оод ээд өөд гаад гээд', 1), 'convj': ('ж ч', 1), 'inf': ('ах ох эх өх х', 1), 'neg': ('гүй', 1), 'vol': ('ъя ъё ъе', 1),
}
AFF_KO = {'dat': ('-д/-т', '~에·에게'), 'inf': ('-х', '~할·~하기(기본형 어미)'), 'pres': ('-на', '~해(현재·미래)'), 'gen': ('-ын/-ийн', '~의'),
          'refl': ('-аа', '자기 ~(재귀 소유)'), 'acc': ('-ыг/-ийг', '~을·를'), 'convj': ('-ж/-ч', '~하고·~해서'), 'pastp': ('-сан', '~했어·~한'),
          'neg': ('-гүй', '~않다·없다'), 'com': ('-тай', '~와·~을 가진'), 'prog': ('-гаа', '~하고 있는'), 'ins': ('-аар', '~로'),
          'abl': ('-аас', '~에서·부터'), 'conv': ('-аад', '~하고 나서'), 'past': ('-лаа', '방금 ~했어'), 'hab': ('-даг', '늘 ~하는'),
          'pl': ('-ууд/нар', '~들'), 'cond': ('-вал', '~하면'), 'dir': ('руу', '~쪽으로'), 'desid': ('-маар', '~하고 싶은'),
          'imp': ('-аарай', '~하세요'), 'vol': ('-ъя', '~하자')}
F = sorted([(f, k, v) for k, (fs, v) in AFF.items() for f in fs.split()], key=lambda x: -len(x[0]))
NO = set('хаана тэгээд яагаад хэзээ хаашаа ингээд тэгэхээр гэхдээ болохоор учраас бөгөөд одоо маргааш өчигдөр өнөөдөр энд тэнд хамт үнэхээр заавал үргэлж дахин сайхан сайн мэнд баяртай тавтай хоёулаа бүгдээрээ тийм үгүй бас мөн зүгээр дараа холбоо хажууд дахиад хэдийгээр гадаа гэж бол юм за шүү гэнэ ямар хэрэв ганцаараа'.split())
PC = {'би': 'миний:gen намайг:acc надад:dat надаас:abl надтай:com минь:', 'чи': 'чиний:gen чамайг:acc чамд:dat чамаас:abl чамтай:com чинь:',
      'та': 'таны:gen таныг:acc танд:dat танаас:abl тантай:com', 'тэр': 'түүний:gen түүнийг:acc түүнд:dat түүнээс:abl түүнтэй:com',
      'энэ': 'үүний:gen үүнийг:acc үүнд:dat үүнээс:abl үүгээр:ins', 'бид': 'бидний:gen биднийг:acc бидэнд:dat биднээс:abl бидэнтэй:com',
      'тэд': 'тэдний:gen тэднийг:acc тэдэнд:dat тэднээс:abl тэдэнтэй:com'}
PCASE = {x.split(':')[0]: (b, x.split(':')[1] or None) for b, v in PC.items() for x in v.split()}
V = 'аэиоуөүыяеюё'
vstem = lambda s: s[:-1] if len(s) >= 4 and s[-1] in 'аэоө' and s[-2] not in V else s


def split(w):
    if w in PCASE:
        b, k = PCASE[w]
        return b, ([k] if k else [])
    if w in NO or len(w) < 4:
        return w, []
    s, sufs, verbal = w, [], False
    for _ in range(2):
        for f, k, v in F:
            if s.endswith(f) and len(s) - len(f) >= (3 if len(f) >= 2 else 4):
                s = s[:-len(f)]; sufs.insert(0, k); verbal = verbal or v; break
        else:
            break
    return ((vstem(s) + '-') if verbal else s), sufs


LEMMA = None
WORD_ONLY = False


def tokens(w):
    """낱말꼴 → 토큰(기본형 + 접사). 사전에 없는 꼴은 [] (셈에서 뺌). WORD_ONLY 면 기본형만."""
    global LEMMA
    if LEMMA is None:
        LEMMA = json.load(open(ROOT / 'data/freq/mn_lemma_map.json', encoding='utf-8'))
    t = LEMMA.get(w)
    if not t:
        return []
    return t[:1] if WORD_ONLY else t


def ends(f, start, targets):
    base, s, out, ti = sum(f[start:]), 0, [], 0
    for i in range(start, len(f)):
        s += f[i]
        while ti < len(targets) and s / base * 100 >= targets[ti]:
            out.append(i); ti += 1
    return out


def main(save=True):
    cnt = json.load(open(ROOT / 'data/freq/mn_wordforms.json', encoding='utf-8'))
    T = collections.Counter()
    dropped = sum(c for w, c in cnt.items() if not tokens(w)); raw = sum(cnt.values())
    for w, c in cnt.items():
        for t in tokens(w):
            T[t] += c
    r = T.most_common()
    if save:
        with open(ROOT / 'data/freq/mn_freq.csv', 'w', newline='', encoding='utf-8') as fh:
            csv.writer(fh).writerows([['word', 'freq']] + [list(x) for x in r])
    if not save:
        a, b = ends(f := [c for _, c in r], 0, [55, 60]); (l1,) = ends(f, b, [55]); return [a, b, l1, *ends(f, l1, [60, 70, 80])], len(r), sum(f)
    f = [c for _, c in r]; tot = sum(f); rank = {k: i + 1 for i, (k, _) in enumerate(r)}
    a, b = ends(f, 0, [55, 60]); (l1,) = ends(f, b, [55]); l2, l3, l4 = ends(f, l1, [60, 70, 80])
    names = ['L0A', 'L0B', 'L1', 'L2', 'L3', 'L4']; E = [a, b, l1, l2, l3, l4]
    lev_of = lambda rk: next((i for i, e in enumerate(E) if rk <= e), 6)

    # 앱 단어장(1,500)에서 독음·뜻을 빌린다
    gloss = {}
    for row in csv.DictReader(open(ROOT / 'app/assets/data/freq/mn_words.csv', encoding='utf-8')):
        w = row['word'].lower().replace('ё', 'е'); cands = [w, split(w)[0]]
        if w.endswith('х'):
            cands += [w[:-1] + '-', w[:-2] + '-']
        if w.endswith('х'):
            cands += [vstem(w[:-1]) + '-', w[:-1] + '-'] + [vstem(w[:-2]) + '-', w[:-2] + '-']
        for c in cands:
            if c in rank and c not in gloss:
                gloss[c] = (row['word'], row['reading'], row['ko']); break

    def show(k):
        if k.startswith('-') and k[1:] in AFF_KO:
            return AFF_KO[k[1:]][0], '', AFF_KO[k[1:]][1]
        if k in gloss:
            return gloss[k]
        return k, transliterate(k.rstrip('-')), ''

    # 회화
    lines = []; seen = collections.Counter()
    for p in sorted(glob.glob(str(ROOT / 'app/assets/data/dialogues/R[0-4]/*/*.json'))):
        d = json.load(open(p, encoding='utf-8'))
        for t in d['turns']:
            ws = re.findall(r'[А-Яа-яЁёӨөҮү]+', re.sub(r'\{[a-z_]+\}', ' ', t['tl']))
            tk = [x for w in ws for x in (tokens(w.lower().replace('ё', 'е')) or ['?'])]
            if tk:
                lv = [lev_of(rank[x]) if x in rank else 6 for x in tk]
                lines.append((d['region'], lv))
                for x in set(tk):
                    seen[x] += 1
    ntok = sum(len(l) for _, l in lines)
    out_levels, prev = [], 0
    for i, (n, e) in enumerate(zip(names, E)):
        share = sum(f[prev:e]) / tot * 100
        items = [k for k, _ in r[prev:e]]
        out_levels.append({
            'level': n, 'from': prev + 1, 'to': e, 'words': e - prev, 'share': round(share, 2), 'cum': round(sum(f[:e]) / tot * 100, 2),
            'per100': round(share / (e - prev) * 100, 2),
            'talkKnown': round(sum(x <= i for _, l in lines for x in l) / ntok * 100, 1),
            'talkLines': round(sum(all(x <= i for x in l) for _, l in lines) / len(lines) * 100, 1),
            'talkHas': round(sum(k in seen for k in items) / len(items) * 100, 1),
            'list': [[prev + j + 1, *show(k), r[prev + j][1]] for j, k in enumerate(items)],
        })
        prev = e
    by_region = {}
    for reg in sorted({g for g, _ in lines}):
        ls = [l for g, l in lines if g == reg]; nt = sum(len(l) for l in ls)
        by_region[reg] = {'lines': len(ls), 'known': [round(sum(x <= i for l in ls for x in l) / nt * 100, 1) for i in range(6)],
                          'full': [round(sum(all(x <= i for x in l) for l in ls) / len(ls) * 100, 1) for i in range(6)]}
    def curve(start):
        base = sum(f[start:]); s = 0; pts = []
        for i in range(start, len(f)):
            s += f[i]
            if (i - start) < 60 or (i - start) % max(1, (len(f) - start) // 400) == 0 or i + 1 in E or i == len(f) - 1:
                pts.append([i + 1, round(s / base * 100, 2)])
        return pts
    global WORD_ONLY
    WORD_ONLY = True; wo = main(save=False); WORD_ONLY = False
    top100 = sum(k.startswith('-') and k[1:] in AFF_KO for k, _ in r[:100])
    affshare = round(sum(c for k, c in r if k.startswith('-') and k[1:] in AFF_KO) / tot * 100, 1)
    out = {'tokens': tot, 'types': len(r), 'ends': E, 'old': [49, 71, 185, 522], 'prev': [48, 70, 643, 2420, 3233, 4550], 'rawTokens': raw, 'dropped': round(dropped / raw * 100, 1),
           'wordOnly': {'ends': wo[0], 'types': wo[1], 'tokens': wo[2]}, 'affTop100': top100, 'affShare': affshare, 'levels': out_levels, 'talk': {'episodes': 150, 'lines': len(lines), 'tokens': ntok, 'byRegion': by_region},
           'curves': {'all': curve(0), 'noL0': curve(b), 'noL0L1': curve(l1)}, 'glossed': len(gloss)}
    (ROOT / 'data/freq/cliff_analysis_mn.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    for l in out_levels:
        print(l['level'], f"{l['from']}~{l['to']}", l['words'], l['share'], l['cum'], l['per100'], '회화', l['talkKnown'], l['talkLines'], l['talkHas'])
    print('word-only', wo, 'aff top100', top100, 'aff share', affshare, 'dropped', out['dropped'])
    print(by_region, 'gloss', len(gloss), 'freq≤2 from rank', next(i + 1 for i, c in enumerate(f) if c <= 2), 'freq1 from', next(i + 1 for i, c in enumerate(f) if c <= 1))


if __name__ == '__main__':
    main()
