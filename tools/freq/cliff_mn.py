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


def load_freq():
    cnt = json.load(open(ROOT / 'data/freq/mn_wordforms.json', encoding='utf-8'))
    T = collections.Counter(); dropped = 0
    for w, c in cnt.items():
        tk = tokens(w)
        if not tk:
            dropped += c
        for t in tk:
            T[t] += c
    return T.most_common(), dropped, sum(cnt.values())


def cut(f):
    """확정(사용자 2026-12-02 mn 창 「2,130에서 끊어서」·「소수언어는 L3까지」) = 한국어 확정안 방식.
    상위 5,000개의 합을 100%로: L0A·L0B 55·60% → L1 = 나머지의 55% → L2 = 그 나머지의 60% → L3 = 그 나머지의 60%. L3 뒤는 구간 밖."""
    f = f[:5000]
    a, b = ends(f, 0, [55, 60]); (l1,) = ends(f, b, [55]); (l2,) = ends(f, l1, [60]); (l3,) = ends(f, l2, [60])
    return [a, b, l1, l2, l3]


def main():
    global WORD_ONLY
    WORD_ONLY = True; rw, _, _ = load_freq(); wo = {'ends': cut([c for _, c in rw]), 'types': len(rw), 'tokens': sum(c for _, c in rw)}; WORD_ONLY = False
    r, dropped, raw = load_freq()
    with open(ROOT / 'data/freq/mn_freq.csv', 'w', newline='', encoding='utf-8') as fh:
        csv.writer(fh).writerows([['word', 'freq']] + [list(x) for x in r])
    full = [c for _, c in r]; f = full[:5000]; tot = sum(full) + dropped; rank = {k: i + 1 for i, (k, _) in enumerate(r)}
    names = ['L0A', 'L0B', 'L1', 'L2', 'L3']; E = cut(full)
    lev_of = lambda rk: next((i for i, e in enumerate(E) if rk <= e), 5)

    gloss = {}
    for row in csv.DictReader(open(ROOT / 'app/assets/data/freq/mn_words.csv', encoding='utf-8')):
        w = row['word'].lower().replace('ё', 'е'); cands = [w] + (LEMMA.get(w) or [])[:1]
        if w.endswith('х'):
            cands += [w[:-1] + '-', w[:-2] + '-']
        for c in cands:
            if c in rank and c not in gloss:
                gloss[c] = (row['word'], row['reading'], row['ko']); break

    def show(k):
        if k.startswith('-') and k[1:] in AFF_KO:
            return AFF_KO[k[1:]][0], '', AFF_KO[k[1:]][1]
        if k in gloss:
            return gloss[k]
        return k, transliterate(k.rstrip('-')), ''

    lines, seen, epi = [], set(), collections.defaultdict(list)
    for p in sorted(glob.glob(str(ROOT / 'app/assets/data/dialogues/R[0-4]/*/*.json'))):
        d = json.load(open(p, encoding='utf-8')); ep = set(); nw = 0
        for t in d['turns']:
            ws = re.findall(r'[А-Яа-яЁёӨөҮү]+', re.sub(r'\{[a-z_]+\}', ' ', t['tl'])); nw += len(ws)
            tk = [x for w in ws for x in (tokens(w.lower().replace('ё', 'е')) or ['?'])]
            if tk:
                lines.append((d['region'], [lev_of(rank[x]) if x in rank else 5 for x in tk])); ep |= set(tk)
        seen |= ep; epi[d['region']].append((nw, {x for x in ep if rank.get(x, 10 ** 9) <= E[3]}))
    ntok = sum(len(l) for _, l in lines)
    levels, prev = [], 0
    for i, (n, e) in enumerate(zip(names, E)):
        share = sum(f[prev:e]) / tot * 100; items = [k for k, _ in r[prev:e]]
        levels.append({'level': n, 'from': prev + 1, 'to': e, 'words': e - prev, 'share': round(share, 2), 'cum': round(sum(f[:e]) / tot * 100, 1),
                       'cum5k': round(sum(f[:e]) / sum(f) * 100, 1), 'per100': round(share / (e - prev) * 100, 2),
                       'talkKnown': round(sum(x <= i for _, l in lines for x in l) / ntok * 100, 1),
                       'talkLines': round(sum(all(x <= i for x in l) for _, l in lines) / len(lines) * 100, 1),
                       'talkHas': round(sum(k in seen for k in items) / len(items) * 100, 1),
                       'list': [[prev + j + 1, *show(k), r[prev + j][1]] for j, k in enumerate(items)]})
        prev = e
    by_region = {}
    for reg in sorted({g for g, _ in lines}):
        ls = [l for g, l in lines if g == reg]; nt = sum(len(l) for l in ls)
        by_region[reg] = {'lines': len(ls), 'known': [round(sum(x <= i for l in ls for x in l) / nt * 100, 1) for i in range(5)],
                          'full': [round(sum(all(x <= i for x in l) for l in ls) / len(ls) * 100, 1) for i in range(5)]}

    # 「L1 30편 + L2 20편이면 L2 끝까지의 낱말을 덮나」 — 지금 회화에서 가장 잘 덮는 편을 골라 잰 값
    def greedy(pool, n, have):
        pool = list(pool)
        for _ in range(min(n, len(pool))):
            best = max(pool, key=lambda x: len(x[1] - have)); pool.remove(best); have = have | best[1]
        return have
    h1 = greedy(epi['R1'], 30, set()); h2 = greedy(epi['R2'] + epi['R3'], 20, h1); allh = set().union(*[x[1] for v in epi.values() for x in v])
    band = lambda h: sum(rank[x] > E[2] for x in h)
    plan = {'target': E[3], 'band': E[3] - E[2], 'l1only': len(h1), 'best50': len(h2), 'best50band': band(h2), 'all150': len(allh), 'all150band': band(allh),
            'perEp': {k: [round(sum(x[0] for x in v) / len(v)), round(sum(band(x[1]) for x in v) / len(v), 1)] for k, v in sorted(epi.items())}}

    def curve(start):
        base = sum(f[start:]); s = 0; pts = []
        for i in range(start, len(f)):
            s += f[i]
            if (i - start) < 60 or (i - start) % max(1, (len(f) - start) // 400) == 0 or i + 1 in E or i == len(f) - 1:
                pts.append([i + 1, round(s / base * 100, 2)])
        return pts
    out = {'tokens': sum(full), 'types': len(r), 'top': len(f), 'rawTokens': raw, 'dropped': round(dropped / raw * 100, 1), 'ends': E, 'old': [49, 71, 185, 522],
           'prev': [48, 70, 643, 2420, 3233, 4550], 'prev2': [31, 43, 289, 1122, 1507, 2126], 'wordOnly': wo, 'plan': plan,
           'affTop': sum(k.startswith('-') for k, _ in r[:E[1]]), 'affShare': round(sum(c for k, c in r if k.startswith('-') and k[1:] in AFF_KO) / sum(full) * 100, 1),
           'levels': levels, 'talk': {'episodes': sum(len(v) for v in epi.values()), 'lines': len(lines), 'tokens': ntok, 'byRegion': by_region},
           'curves': {'all': curve(0), 'noL0': curve(E[1]), 'noL0L1': curve(E[2]), 'noL0L1L2': curve(E[3])}, 'glossed': len(gloss)}
    (ROOT / 'data/freq/cliff_analysis_mn.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    for l in levels:
        print(l['level'], f"{l['from']}~{l['to']}", l['words'], l['cum5k'], l['cum'], l['per100'], '회화', l['talkKnown'], l['talkLines'], l['talkHas'])
    print('word-only', wo, 'plan', plan, 'aff in L0', out['affTop'])


if __name__ == '__main__':
    main()
