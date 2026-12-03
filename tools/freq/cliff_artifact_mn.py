#!/usr/bin/env python3
"""절벽구간 분석 아티팩트(몽골어) — data/freq/cliff_analysis_mn.json → data/freq/artifact/index.html + words.json.
  python3 tools/freq/cliff_mn.py && python3 tools/freq/cliff_artifact_mn.py"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
A = json.load(open(R / 'data/freq/cliff_analysis_mn.json', encoding='utf-8'))
out = R / 'data/freq/artifact'
# (낱말 목록은 페이지에 직접 넣는다)
_unused = lambda *a, **k: None; _unused(json.dumps([{'level': l['level'], 'list': l['list']} for l in A['levels']], ensure_ascii=False), encoding='utf-8')
E = A['ends']
data = {'levels': [{k: v for k, v in l.items() if k != 'list'} for l in A['levels']], 'ends': E, 'old': A['old'], 'tokens': A['tokens'], 'types': A['types'],
        'talk': A['talk'], 'curves': A['curves'], 'glossed': A['glossed'], **{k: A[k] for k in ('rawTokens', 'dropped', 'wordOnly', 'affTop', 'affShare', 'plan', 'top')}}
# L0 「자주 쓰는 문장」 초안과 L0 낱말 커버
import csv, re, sys, collections
sys.path.insert(0, str(R / 'tools/freq')); import cliff_mn as C
L0 = json.load(open(R / 'data/l0/mn_l0_draft.json', encoding='utf-8'))
order = [w for w, _ in list(csv.reader(open(R / 'data/freq/mn_freq.csv', encoding='utf-8')))[1:]]; rank = {k: i + 1 for i, k in enumerate(order)}
cnt = collections.Counter(); lv = collections.Counter()
for x in L0['sentences']:
    for w in re.findall(r'[А-Яа-яЁёӨөҮү]+', x['tl']):
        for k in C.tokens(w.lower().replace('ё', 'е')) or ['?']:
            cnt[k] += 1; lv[next((n for n, e in zip(['L0', 'L0', 'L1', 'L2', 'L3'], E) if rank.get(k, 10 ** 9) <= e), '밖')] += 1
names = {w[0]: w[1] for l in A['levels'][:2] for w in l['list']}
data['l0'] = {'days': L0['days'], 'sentences': [[x['day'], x['tl'], x['rd'], x['ko']] for x in L0['sentences']], 'target': E[1],
              'covered': sum(k in cnt for k in order[:E[1]]), 'uses': [[names[i + 1], cnt[k]] for i, k in enumerate(order[:E[1]])], 'mix': dict(lv)}
# 예정 회화 수와 예상 커버(사용자 12-02 mn 창: 옛 회화는 거의 L3 로, L1·L2 는 새로 씀 — 50편으로 되나)
# 추정 = 자연히 섞여 나오는 낱말(지금 회화에서 무작위로 뽑은 편들의 평균) + 편마다 일부러 넣는 새 낱말(L1 5개 · L2 9개 — vi 경험의 한도)
import glob, random, statistics
tk = lambda text: {x for w in re.findall(r'[А-Яа-яЁёӨөҮү]+', re.sub(r'\{[a-z_]+\}', ' ', text)) for x in C.tokens(w.lower().replace('ё', 'е'))}
l0set = set().union(*[tk(x['tl']) for x in L0['sentences']])
old = collections.defaultdict(list); turns = collections.defaultdict(list)
for p in sorted(glob.glob(str(R / 'app/assets/data/dialogues/R[0-4]/*/*.json'))):
    d = json.load(open(p, encoding='utf-8')); ts = [tk(t['tl']) for t in d['turns']]
    old[d['region']].append(set().union(*ts)); turns[d['region']] += ts
B = [set(order[E[1]:E[2]]), set(order[E[2]:E[3]]), set(order[E[3]:E[4]])]
random.seed(1)
def natural(n1, t1, n2, t2, band):
    """L0 문장 + L1 n1편(t1턴) + L2 n2편(t2턴)에 자연히 섞여 나오는 구간 낱말 수 — 지금 회화의 턴을 무작위로 뽑아 평균."""
    v = []; pool = turns['R2'] + turns['R3']
    for _ in range(200):
        s = set(l0set)
        for e in random.sample(turns['R1'], min(n1 * t1, len(turns['R1']))): s |= e
        for e in (random.sample(pool, n2 * t2) if n2 * t2 <= len(pool) else random.choices(pool, k=n2 * t2)): s |= e
        v.append(len(s & band))
    return statistics.mean(v)
TARGET = {8: 6, 12: 9, 16: 12}  # 편마다 일부러 넣는 새 낱말(턴당 0.75개 — vi 경험의 한도)
def est(n1, n2, t2):
    a = min(len(B[0]), round(natural(n1, 8, 0, 0, B[0]) + TARGET[8] * n1)); b = min(len(B[1]), round(natural(n1, 8, n2, t2, B[1]) + TARGET[t2] * n2))
    return {'n1': n1, 'n2': n2, 't2': t2, 'l1': a, 'l2': b}
need = {}
for t2 in (12, 16):
    need[t2] = next(n for n in range(20, 81) if est(20, n, t2)['l2'] >= 0.95 * len(B[1]))
allold = set().union(*[e for v in old.values() for e in v])
data['forecast'] = {'bands': [len(x) for x in B], 'l0has': [len(l0set & B[0]), len(l0set & B[1])], 'plans': [est(20, 30, 12)], 'need': need, 'target': TARGET,
                    'alts': [est(20, n, t) for t in (12, 16) for n in (20, 30, 40, 50)], 'oldEps': sum(len(v) for v in old.values()), 'oldL3': len(allold & B[2])}

# ── 페이지: 베트남어 「절벽구간과 진행률」과 같은 틀·같은 색(사용자 12-02 「베트남어와 똑같은 형식」·「색깔까지」) ──
# 차례: ① 레벨의 뜻과 회화 목표 ② 레벨별 낱말 목표 ③ 구간 표·끊는 법·구간별 특징 ④ 그래프 3개(3,000 낱말까지) ⑤ 낱말 목록
# 그 뒤에 mn 창에서 따로 정한 것: 그래프 4 · 예정 다이얼로그 수와 예상 커버율 · L0 문장 목록
import html as H, datetime
e = H.escape
CSS = """<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;800&family=Noto+Sans+KR:wght@400;500;700;900&display=swap">
<style>
/* 배치: 베트남어 페이지와 같은 틀 — 레벨·낱말 목표 표, 구간 두 줄 막대와 표, 누적 그래프, 구간별 낱말 타일 */
:root{--bg:#f6f8f7;--card:#fff;--fg:#17211e;--mut:#5d6b66;--line:#dbe3df;
--c0:#d9363e;--c1:#e07a1c;--c2:#b58a00;--c3:#1f8a6b;--c4:#7d8a94;--c5:#2f6fb5;--c6:#7a55b8;--rest:#cfd6d3;
--kr:"Noto Sans KR",system-ui,sans-serif;--vi:"Noto Sans","Noto Sans KR",system-ui,sans-serif}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121816;--card:#1b2320;--fg:#e9efec;--mut:#9aa9a3;--line:#2c3733;--c0:#f0646b;--c1:#f09a4a;--c2:#d9b23a;--c3:#4fc3a0;--c4:#93a1ab;--c5:#6aa5e6;--c6:#ab8be6;--rest:#3a4541;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#121816;--card:#1b2320;--fg:#e9efec;--mut:#9aa9a3;--line:#2c3733;--c0:#f0646b;--c1:#f09a4a;--c2:#d9b23a;--c3:#4fc3a0;--c4:#93a1ab;--c5:#6aa5e6;--c6:#ab8be6;--rest:#3a4541;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font-family:var(--kr);font-size:15px;line-height:1.65;padding-block:28px 56px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
main{max-width:920px;margin:0 auto;display:flex;flex-direction:column;gap:28px}
h1{font-size:28px;font-weight:900;margin:0;text-wrap:balance}
h2{font-size:18px;font-weight:700;margin:0 0 10px}
p{margin:0;max-width:62ch} .mut{color:var(--mut)}
.c0{background:var(--c0)}.c1{background:var(--c1)}.c2{background:var(--c2)}.c3{background:var(--c3)}.c4{background:var(--c4)}.c5{background:var(--c5)}.c6{background:var(--c6)}.rest{background:var(--rest)}
.bars{display:grid;grid-template-columns:auto 1fr;gap:10px 12px;align-items:center}
.bars .lab{font-size:13px;color:var(--mut);white-space:nowrap}
.bar{display:flex;height:34px;border-radius:6px;overflow:hidden;gap:2px;min-width:0}
.bar span{display:flex;align-items:center;justify-content:center;min-width:3px}
.bar b{color:#fff;font-size:12px;font-weight:700}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px}
.tw{overflow-x:auto}
table{border-collapse:collapse;width:100%;min-width:640px;font-variant-numeric:tabular-nums}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
thead th{font-size:12px;color:var(--mut);font-weight:500;vertical-align:bottom;white-space:normal}
tbody th,th:first-child{text-align:left} tbody th{font-weight:700}
.grp{border-left:1px solid var(--line)}
.lv{border-top:1px solid var(--line);padding:10px 0}
summary{cursor:pointer;display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;font-size:16px}
summary:focus-visible{outline:2px solid var(--c3);outline-offset:3px}
.sm{font-size:13px;color:var(--mut)}
.tiles{list-style:none;margin:12px 0 4px;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:8px}
.tiles li{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:7px 8px;display:flex;flex-direction:column;min-width:0}
.rk{font-size:10px;color:var(--mut);font-variant-numeric:tabular-nums}
.vi{font-family:var(--vi);font-weight:600;font-size:17px;line-height:1.3;overflow-wrap:anywhere}
.rd{font-size:12px;color:var(--mut)} .ko{font-size:12px;overflow-wrap:anywhere}
svg{width:100%;height:auto;display:block}.g{stroke:var(--line);stroke-width:1}.cut{stroke:var(--fg);stroke-width:1;stroke-dasharray:3 3}.ax{fill:var(--mut);font-size:11px;font-family:var(--kr)}.leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;margin:8px 0 0}.fig{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}.tiles li.x{opacity:.55;border-style:dashed}.tiles li.x .vi{text-decoration:line-through;text-decoration-thickness:1px}</style>
<style>.mt{display:inline-block;width:70px;height:8px;border-radius:4px;background:var(--line);overflow:hidden;vertical-align:middle;margin-right:6px}.mt span{display:block;height:100%}.mv{font-size:12px;color:var(--mut)}td.m{white-space:nowrap;text-align:left}
.sub{display:block;font-size:11px;color:var(--mut);font-weight:400}td.tx{text-align:left;white-space:normal;min-width:120px}td .sub{display:block;font-size:11px;color:var(--mut)}table.s td,table.s th{text-align:left;white-space:normal}table.s td:first-child{white-space:nowrap;color:var(--mut)}</style>"""
LVS = ['L0', 'L1', 'L2', 'L3']; col = {'L0': 'c0', 'L1': 'c2', 'L2': 'c3', 'L3': 'c5', '밖': 'c4'}
dot = lambda k: f'<span class="dot {col[k]}"></span>'
meter = lambda a, b, c: f'<div class="mt"><span class="{c}" style="width:{min(a / b * 100 if b else 0, 100):.0f}%"></span></div><span class="mv">{a:,}/{b:,} · {(a / b * 100 if b else 0):.0f}%</span>'
Lv = A['levels']
# L0A·L0B 를 L0 하나로(사용자 12-03, uk 공지) — 분석 파일은 두 줄 그대로 두고 여기서 합쳐 보여 준다
_a, _b = Lv[0], Lv[1]
Lv = [{**_b, 'level': 'L0', 'from': _a['from'], 'words': _a['words'] + _b['words'], 'share': _a['share'] + _b['share'],
       'per100': (_a['share'] + _b['share']) / (_a['words'] + _b['words']) * 100, 'list': _a['list'] + _b['list']}] + Lv[2:]
F = data['forecast']; Z = data['l0']; nS = len(Z['sentences']); nOld = F['oldEps']
PL = F['plans'][0]; GOALN = {'L1': PL['n1'], 'L2': PL['n2']}
band = {'L0': set(order[:E[1]]), 'L1': B[0], 'L2': B[1], 'L3': B[2]}
upto = {'L0': l0set, 'L1': l0set, 'L2': l0set, 'L3': l0set | allold}   # 지금: 새 L1·L2 회화 0편, 옛 회화는 L3
anyw = l0set | allold
MEAN = {'L0': ('화자들이 가장 많이 쓰는 문장', '자주 쓰는 문장'), 'L1': ('챗으로 갈 수 있는 교두보', '짧은 채팅(8턴)'),
        'L2': ('친구를 만들 수 있는 교두보', '긴 채팅·대화(12턴)'), 'L3': ('일상 회화 가능', '도메인별 회화(턴 수 제한 없음)')}
def drow(l):
    m = MEAN[l]
    if l == 'L0': return f'<tr><th>{dot(l)}L0</th><td class="tx">{m[0]}</td><td class="tx">{m[1]}</td><td>문장 {nS}개</td><td class="m">—</td><td class="tx">녹음 있음(남·여 목소리)</td></tr>'
    if l == 'L3': return f'<tr><th>{dot(l)}L3</th><td class="tx">{m[0]}</td><td class="tx">{m[1]}</td><td>{nOld}편<span class="sub">옛 {nOld} · 새 0</span></td><td class="m">—</td><td class="tx">녹음 있음({nOld}편)</td></tr>'
    return f'<tr><th>{dot(l)}{l}</th><td class="tx">{m[0]}</td><td class="tx">{m[1]}</td><td>0편<span class="sub">옛 0 · 새 0</span></td><td class="m">{meter(0, GOALN[l], col[l])}</td><td class="tx">회화를 쓴 뒤 만듦</td></tr>'
def wrow(l):
    n = len(band[l]); goal = round(n * .95); up = len(upto[l] & band[l]); an = len(anyw & band[l])
    now = f'문장 {nS}개' if l == 'L0' else (f'{nOld}편' if l == 'L3' else '0편')
    plan = now if l == 'L0' else (f'{nOld}편<span class="sub">옛 회화 거의 전부</span>' if l == 'L3' else f'{GOALN[l]}편<span class="sub">옛 0 + 새 {GOALN[l]}</span>')
    return (f'<tr><th>{dot(l)}{l}</th><td>{now}</td><td>{plan}</td><td>{n:,}</td><td>0</td><td>{goal:,}</td><td class="m">{meter(up, goal, col[l])}</td>'
            f'<td>{max(goal - up, 0):,}</td><td class="m">{meter(an, n, col[l])}</td></tr>')
tot = A['tokens'] + round(A['rawTokens'] * A['dropped'] / 100)
bars = ('<div class="bars" style="margin-top:6px"><span class="lab">낱말 수</span><div class="bar">' + ''.join(f'<span class="{col[l["level"]]}" style="flex:{l["words"]}" title="{l["level"]}"></span>' for l in Lv)
        + '</div><span class="lab">덮는 몫</span><div class="bar">' + ''.join(f'<span class="{col[l["level"]]}" style="flex:{l["share"]:.1f}" title="{l["level"]}"><b>{l["level"]}</b></span>' for l in Lv)
        + f'<span class="rest" style="flex:{100 - Lv[-1]["cum"]:.1f}"></span></div></div>')
crow = ''.join(f'<tr><th>{dot(l["level"])}{l["level"]}</th><td>{l["from"]:,}~{l["to"]:,}위</td><td>{l["words"]:,}</td><td>{l["share"]:.1f}%p</td><td>{l["cum"]:.1f}%</td><td>{l["per100"]:.1f}</td><td class="grp">{l["talkKnown"]:.1f}%</td></tr>' for l in Lv)
fr = lambda l: f'{l["list"][0][4]:,}~{l["list"][-1][4]:,}번'
FEAT = [  # 구간별 특징 — 숫자는 빈도표에서, 설명은 낱말을 보고 적은 것
    ('L0', '말의 뼈대', f'격접사·어미와 대명사, 「있다·되다·말하다·알다·하다」와 대답. {Lv[0]["words"]}개 중 {data["affTop"]}개쯤이 접사·어미입니다. 「자주 쓰는 문장」으로 배우는 범위이고, 낱말 하나가 {fr(Lv[0])} 나옵니다.', '-ын · -д · -ыг · -на · -сан · -лаа · би · чи · байх · мэдэх · хэлэх · үгүй · за'),
    ('L1', '기본 동사와 묻는 말', f'오다·먹다·기다리다 같은 기본 동사, 누구·어디 같은 묻는 말, 가족·때·몸을 말하는 낱말. {fr(Lv[1])}.', 'ирэх · идэх · хүлээх · хэн · хаана · ах · шөнө · том · хэрэгтэй'),
    ('L2', '생활 낱말', f'옷·음식·배움·감정처럼 생활을 말하는 낱말과, 뜻이 더 좁은 동사. {fr(Lv[2])}.', 'сурах · эхлэх · цамц · талх · өчигдөр · зүүд · санаа · ашиглах'),
    ('L3', '장면 낱말', f'장면마다 다른 물건·직업·성질 이름. {fr(Lv[3])}뿐이라 한 편에 한두 번만 나오고, 순위가 우연에 가깝습니다.', 'осол · тахиа · дэвтэр · амралт · хулгайч · уул · соёл · зөвлөгөө'),
]
feat = ('<h2 style="margin-top:22px">구간별 특징</h2><div class="tw"><table><thead><tr><th>구간</th><th style="text-align:left">성격</th><th style="text-align:left">어떤 낱말인가</th><th style="text-align:left">보기</th></tr></thead><tbody>'
        + ''.join(f'<tr><th>{dot(n)}{n}</th><td class="tx"><b>{t}</b></td><td class="tx">{d}</td><td class="tx" lang="mn">{x}</td></tr>' for n, t, d, x in FEAT) + '</tbody></table></div>')
FQ = [int(c) for _, c in list(csv.reader(open(R / 'data/freq/mn_freq.csv', encoding='utf-8')))[1:]][:A['top']]
XM = 3000
def chart(x0, cuts, cols, lab):
    base = sum(FQ[x0:]); cum = []; t_ = 0
    for x in FQ[x0:XM]: t_ += x; cum.append(t_ / base * 100)
    Wd, Hh, l, r, t, b = 720, 300, 44, 14, 16, 34; pw = Wd - l - r; ph = Hh - t - b
    X = lambda rk: l + (rk - x0) / (XM - x0) * pw; Y = lambda p: t + ph - p / 100 * ph
    o = f'<svg viewBox="0 0 {Wd} {Hh}" role="img" aria-label="{lab}">'
    for p in (0, 20, 40, 60, 80, 100): o += f'<line x1="{l}" x2="{Wd - r}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" class="g"/><text x="{l - 6}" y="{Y(p) + 4:.1f}" class="ax" text-anchor="end">{p}%</text>'
    prev = x0
    for i, c in enumerate(cuts + [XM]):
        pts = [(X(prev), Y(0))] + [(X(k), Y(cum[k - x0 - 1] if k > x0 else 0)) for k in range(prev, c + 1, 2)] + [(X(c), Y(cum[c - x0 - 1])), (X(c), Y(0))]
        o += f'<polygon points="{" ".join(f"{a:.1f},{q:.1f}" for a, q in pts)}" fill="var(--{cols[i]})" opacity=".8"/>'
        if i < len(cuts):
            up = 22 + (16 if i % 2 else 0)
            o += f'<line x1="{X(c):.1f}" x2="{X(c):.1f}" y1="{Y(cum[c - x0 - 1]) - up:.1f}" y2="{Y(0):.1f}" class="cut"/><text x="{max(X(c), l + 34):.1f}" y="{Y(cum[c - x0 - 1]) - up - 4:.1f}" class="ax" text-anchor="middle">{c:,}위 · {cum[c - x0 - 1]:.0f}%</text>'
        prev = c
    o += f'<polyline points="{" ".join(f"{X(k):.1f},{Y(cum[k - x0 - 1]):.1f}" for k in range(x0 + 1, XM + 1, 3))}" fill="none" stroke="var(--fg)" stroke-width="1.6"/>'
    for xt in (x0 + 1, 1000, 2000, XM):
        if xt > x0: o += f'<text x="{X(xt):.1f}" y="{Hh - 12}" class="ax" text-anchor="middle">{xt:,}위</text>'
    return o + '</svg>'
leg = lambda ks: '<div class="leg">' + ''.join(f'<span>{dot(k)}{k if k != "밖" else "학습범위 밖"}</span>' for k in ks) + '</div>'
pc = lambda a, b: f'{a / b * 100:.0f}%'
def tiles(l):
    return '<ul class="tiles">' + ''.join(f'<li><span class="rk">{w[0]}</span><span class="vi" lang="mn">{e(str(w[1]))}</span><span class="rd">{e(str(w[2]))}</span><span class="ko">{e(str(w[3]))}</span></li>' for w in l['list']) + '</ul>'
words = ''.join(f'<details class="lv"><summary>{dot(l["level"])}<b>{l["level"]}</b><span class="sm">{l["from"]:,}~{l["to"]:,}위 · 학습 {l["words"]:,}개</span></summary>{tiles(l)}</details>' for l in Lv)
fc = ''.join(f'<tr><th>{dot(k)}{k}</th><td class="tx">{a}</td><td>{b}</td><td>{c:,}</td><td>{d:,}</td><td>{pc(d, c)}</td><td class="tx">{g}</td></tr>' for k, a, b, c, d, g in [
    ('L0', '자주 쓰는 문장', f'{nS}문장', Z['target'], Z['covered'], '문장에서 잰 값'),
    ('L1', '새로 쓰는 회화 · 8턴', f'{PL["n1"]}편', F['bands'][0], PL['l1'], f'추정 · L0 문장에서 이미 {F["l0has"][0]}개'),
    ('L2', '새로 쓰는 회화 · 12턴', f'{PL["n2"]}편', F['bands'][1], PL['l2'], f'추정 · L0 문장에서 이미 {F["l0has"][1]}개'),
    ('L3', '옛 회화 · 도메인별', f'{nOld}편(거의 전부)', F['bands'][2], F['oldL3'], '지금 회화에서 잰 값')])
ns = sorted({a['n2'] for a in F['alts']})
alt = ''.join(f'<tr><th>L2 {t}턴 · 편당 새 낱말 {F["target"][t]}개</th>' + ''.join(f'<td>{pc(next(a["l2"] for a in F["alts"] if a["t2"] == t and a["n2"] == n), F["bands"][1])}</td>' for n in ns) + f'<td>{F["need"][t]}편</td></tr>' for t in (12, 16))
days = ''.join(f'<details class="lv"{" open" if i == 0 else ""}><summary>{dot("L0")}<b>{i + 1}일차 · {e(t)}</b><span class="sm">{i * 20 + 1}~{i * 20 + 20}</span></summary><div class="tw"><table class="s"><tbody>'
               + ''.join(f'<tr><td>{n + 1}</td><td class="vi" lang="mn">{e(x[1])}</td><td class="rd">{e(x[2])}</td><td>{e(x[3])}</td></tr>' for n, x in enumerate(Z['sentences']) if x[0] == i + 1) + '</tbody></table></div></details>'
               for i, t in enumerate(Z['days']))
mix = Z['mix']; mt = sum(mix.values())
now = datetime.datetime.now().strftime('%Y년 %-m월 %-d일 %H:%M')
# 새 회화 쓰기·리뷰 진행률 — 손으로 고친다(바뀔 때마다 이 표와 날짜를 고치고 다시 게시). 리뷰 페이지 = tools/newtalk_review_page_mn.py
REVIEW_URL = 'https://claude.ai/artifact/JatMzDapyHfhWb6rTuHriw'
PROG_AT = '2026-12-03 20:30'
PROG = [  # 레벨, 묶음, 쓴 편/예정, 쓴 곳, 검수, 사용자 리뷰(끝난 편, 대상 편 — 대상 0 이면 리뷰 없음), 리뷰 메모, 앱
    ('L0', '자주 쓰는 문장 200', '200 / 200문장', '밑글 모델', '검수 모델 — 틀린 곳 0', (0, 0), '리뷰 대상 아님', '200문장 들어감 · 음성 400개'),
    ('L1', '채팅 20편 · 8줄', '20 / 20편', '집필 모델', '검수 모델 지적 → 82줄 고침', (20, 20), '65줄 반영 — 3편 통째, 19편 장면 바뀜', '20편 들어감'),
    ('L2', '새로 쓰는 30편 · 12줄 — 1~10편', '10 / 10편', '검수 모델이 직접 씀', '한 번 읽고 26줄 고침(검수 모델 검수는 안 함)', (0, 0), '리뷰 페이지에는 아직 안 올림', '10편 들어감 — 음성은 기기 음성'),
    ('L2', '새로 쓰는 30편 · 12줄 — 11~30편', '20 / 20편', '밑글 → 바꿔쓰기 모델 → 검토', '검수 모델 지적 98개 중 53개 반영', (0, 0), '240줄 = 바꿔쓰기 그대로 141 · 고침 92 · 밑글 7. 리뷰 페이지에는 아직 안 올림', '20편 들어감 · 음성 480개'),
    ('L3', '영역별 · 줄 수 제한 없음', '0편 (편 수 미정)', '같은 순서로 쓸 예정(반전 지시 없이)', '—', (0, 0), '리뷰 없이 출시하기로 함', '0편'),
]
def _bar(d, n):
    if not n: return '<span class="mut">—</span>'
    return f'<span style="display:inline-block;width:90px;height:8px;border-radius:4px;background:var(--line,#ddd);vertical-align:middle;overflow:hidden"><span style="display:block;height:100%;width:{d * 100 // n}%;background:var(--c3,#1f8a6b)"></span></span> <b>{d} / {n}편</b>'
_rd = sum(x[5][0] for x in PROG); _rn = sum(x[5][1] for x in PROG)
prog = (f'<section><h2>새 회화 리뷰 진행</h2><p>사용자 리뷰는 대상 {_rn}편 가운데 {_rd}편이 끝났습니다({PROG_AT} 기준). 리뷰는 <a href="{REVIEW_URL}">몽골어 회화 리뷰 페이지</a>에서 합니다. 지금 그 페이지에 올라 있는 L2 30편은 버린 옛 원고이고, 새로 쓴 L2는 아직 올리지 않았습니다.</p>'
        '<div class="tw" style="margin-top:10px"><table><thead><tr><th>레벨</th><th style="text-align:left">묶음</th><th>쓴 것</th><th style="text-align:left">쓴 곳</th><th style="text-align:left">검수</th><th style="text-align:left">사용자 리뷰</th><th style="text-align:left">리뷰 메모</th><th style="text-align:left">앱</th></tr></thead><tbody>'
        + ''.join(f'<tr><td><b>{a}</b></td><td style="text-align:left">{e(b)}</td><td>{e(c)}</td><td style="text-align:left">{e(d)}</td><td style="text-align:left">{e(g)}</td><td style="text-align:left;white-space:nowrap">{_bar(*r)}</td><td style="text-align:left">{e(m)}</td><td style="text-align:left">{e(ap)}</td></tr>' for a, b, c, d, g, r, m, ap in PROG)
        + '</tbody></table></div><p class="mut" style="margin-top:10px">검수에서 고친 몽골어는 원어민 확인을 받지 않았습니다. 회화는 레벨 낱말 목표보다 자연스러움을 먼저 둡니다.</p></section>')
# 지금 상태(uk 공지 12-03 저녁) — 손으로 고친다
TOP_CONV = '회화: 다 씀 50편 (L1 20 · L2 30, 모두 앱에 들어감) — L3는 편 수가 정해지지 않아 쓰지 않음'
TOP_BUILD = '빌드: 47 끝 (<a href="https://apps.talkverse.uk/xBHY8/959">설치 주소</a>)'
STATE = [
    ('회화 — 앱에 든 것', '200편 · 2,012줄', '옛 회화 150편 + 새 L1 채팅 20편 + 새 L2 30편. 그 밖에 L0 문장 200개.'),
    ('회화 — 새로 쓴 것', 'L1 20편 · L2 30편', 'L2 1~10편은 검수 모델이 쓴 원고를 읽고 26줄 고침(검수 전), 11~30편은 검수 반영 끝. 사용자 리뷰는 L1만 끝남.'),
    ('무료 범위', '화면 234개 = 무료 94 · 이용권 140', '무료: L0 문장 10일 전부 · 새 L1 채팅 10편 · 새 L2 앞 5편 · 옛 회화 57편 · 언어감각 10회 · 문법 2과. 시험 화면은 목록에 없음.'),
    ('화면 언어 — 화면 문구', '21개 언어 · 문구 827개', '한국어 + 번역 20개 언어. 영어 · 일본어 2개 언어는 처음부터 다시 옮김. 나머지 18개 언어는 옛 번역에서 11개 언어 1,114개를 고친 판(7개 언어는 고치기 전). 요일 · 성별 문구는 20개 언어 모두 바로잡음. 원어민 확인 없음.'),
    ('화면 언어 — 뜻풀이', '영어 1개 언어 끝 · 5,767문장', '회화 뜻 · 낱말 뜻 · 문법 설명. 다른 언어를 고르면 영어 뜻풀이가 나옴. 새 L2 30편의 뜻풀이는 아직 영어로 안 옮김.'),
    ('음성 — 녹음 있는 줄', '2,092줄', '회화 190편 1,892줄 + L0 문장 200개, 모두 남 · 여 두 목소리.'),
    ('음성 — 기기 음성으로 읽는 것', '새 L2 1~10편 120줄 · 낱말 카드 1,500개 · 언어감각 예문 · 문법 문제 · 표현 찾기', '녹음이 없어 휴대폰의 읽기 기능으로 냄.'),
    ('음성 — 대기', '120줄', '새 L2 1~10편. 나중에 한꺼번에 만들기로 표시만 해 둠.'),
    ('낱말 그림', '있음 1,331 · 없음 169', '앱 단어장 1,500개 기준. 장면 컷은 10장.'),
    ('마지막 빌드', '빌드 47 · 2026-12-03', '안드로이드. 새 L2 30편, 요일 · 성별 번역 고침, 영어 뜻풀이 대체가 들어감. 폰에서 눌러 보는 확인은 아직.'),
]
TODO = ['L3 회화를 몇 편 쓸지(지금은 옛 회화 150편이 그 자리)',
        '리뷰 페이지의 옛 L2 30편을 내리고 새 30편을 올릴지',
        '한국을 전제로 한 회화 두 편을 숨길지 다시 쓸지',
        '몽골어 앱에도 OPI 메뉴를 넣을지',
        '무료 범위를 새 기준으로 바꿀지, L0A · L0B 구분을 앱에서도 합칠지',
        '큰 화면(새 단어 · 문법 한 장 · 부록)을 어느 차례로 옮길지',
        'L1 20편을 새 순서로 다시 쓸지']
state = ('<section><h2>지금 상태</h2><p style="font-weight:700;margin:0 0 4px">' + e(TOP_CONV) + '</p><p style="font-weight:700;margin:0 0 8px">' + TOP_BUILD + '</p><p class="mut">' + PROG_AT + ' 기준입니다.</p><div class="tw" style="margin-top:10px"><table><thead><tr><th style="text-align:left">항목</th><th style="text-align:left">수</th><th style="text-align:left">설명</th></tr></thead><tbody>'
         + ''.join(f'<tr><td style="text-align:left"><b>{e(a)}</b></td><td style="text-align:left">{e(b)}</td><td style="text-align:left">{e(c)}</td></tr>' for a, b, c in STATE)
         + '</tbody></table></div><h2 style="margin-top:18px">사용자가 정할 것</h2><ol style="margin:8px 0 0 20px;padding:0">' + ''.join(f'<li style="margin:4px 0">{e(t)}</li>' for t in TODO) + '</ol></section>')
# 회화의 구간별 커버률(uk 공지 12-03) — tools/freq/talk_coverage_mn.py 가 센 값
CV = json.load(open(R / 'data/freq/talk_coverage_mn.json', encoding='utf-8'))
def _cv(r):
    cell = lambda k: f'<td class="m">{meter(r[k], r["words"], col[r["band"]])}</td>'
    return f'<tr><th>{dot(r["band"])}{r["band"]}</th><td>{r["words"]:,}</td>{cell("앱 회화")}{cell("새 L2")}{cell("합계")}</tr>'
cover = (f'<section><h2>회화의 구간별 커버률</h2><p>구간 낱말 가운데 회화에 한 번 이상 나온 낱말의 비율입니다. 앱에 들어 있는 회화 {CV["episodes"]["앱 회화"]}편과 새로 쓰는 L2 {CV["episodes"]["새 L2"]}편을 셌습니다.</p>'
         '<div class="tw" style="margin-top:10px"><table><thead><tr><th>구간</th><th>구간 낱말</th><th style="text-align:left">앱 회화</th><th style="text-align:left">새 L2</th><th style="text-align:left">합계</th></tr></thead><tbody>'
         + ''.join(_cv(r) for r in CV['bands']) + '</tbody></table></div>'
         '<p class="mut" style="margin-top:10px">낱말은 기본형으로 묶어 세고, 접사·어미는 구간 낱말 수에서 뺐습니다. 새 L2는 아직 앱에 넣지 않은 원고입니다. 회화는 커버률보다 자연스러움을 먼저 두므로, 말뭉치에만 많은 호칭·시사 낱말은 억지로 넣지 않습니다.</p></section>')
page = f"""<title>몽골어 절벽구간과 진행률</title>
{CSS}<main>
<header><h1>몽골어 절벽구간과 진행률</h1>
<p class="mut">{now} 기준입니다. 확정한 절벽구간 네 단계(L0 1~{E[1]}위 · L1 ~{E[2]:,} · L2 ~{E[3]:,} · L3 ~{E[4]:,}위, 기본형과 접사를 각각 한 낱말로 셈)로 회화와 낱말이 어디까지 됐는지 정리했고, 아래쪽에 구간을 끊은 방법과 그래프, 낱말 목록을 붙였습니다. 회화는 {nOld}편입니다.</p></header>
<section><h2>레벨의 뜻과 회화 목표</h2>
<div class="tw"><table><thead><tr><th>레벨</th><th style="text-align:left">뜻</th><th style="text-align:left">형식</th><th>지금 있는 것</th><th style="text-align:left">새로 쓰는 회화 / 목표</th><th style="text-align:left">음성</th></tr></thead><tbody>{''.join(drow(l) for l in LVS)}</tbody></table></div>
<p class="mut" style="margin-top:10px">레벨은 L3까지입니다. 옛 회화 {nOld}편은 장면(여행·생활·연애 등)을 먼저 정하고 쓴 것이라 거의 다 L3로 옮기고 도메인별로 묶습니다. L3는 턴 수 제한이 없습니다. L1·L2에는 쓸 만한 편만 남기고, 나머지는 절벽구간 낱말에 맞춰 새로 씁니다. 목표는 L1 {PL['n1']}편(8턴), L2 {PL['n2']}편(12턴)입니다. 새 회화는 L1 20편이 앱에 들어갔고 L2 30편은 원고만 있습니다(아래 「새 회화 리뷰 진행」). 아래 표의 「지금 있는 것」은 옛 회화 기준입니다.</p></section>
{state}
{prog}
{cover}
<section><h2>레벨별 낱말 목표</h2>
<div class="tw"><table><thead><tr><th>레벨</th><th>회화 편 수(지금)</th><th>회화 편 수(예정)</th><th>학습 낱말</th><th>제외</th><th>목표(95%)</th><th style="text-align:left">그 레벨까지 배우면서 만나는 낱말 / 목표</th><th>더 넣을 낱말</th><th style="text-align:left">전체 회화 어디에든 나오는 낱말</th></tr></thead><tbody>{''.join(wrow(l) for l in LVS)}</tbody></table></div>
<p class="mut" style="margin-top:10px">「그 레벨까지 배우면서 만나는 낱말」은 이런 뜻입니다. 예를 들어 L1 줄은, L0 문장과 L1 회화를 모두 공부한 사람이 L1 낱말 {len(band['L1'])}개 가운데 실제로 한 번이라도 본 낱말 수입니다. 지금은 새 L1·L2 회화가 없어서 L0 문장에서 만나는 수만 들어 있습니다. 목표 95%는 다른 언어의 기준을 그대로 적은 것이고, 몽골어에 적용할지는 아직 정하지 않았습니다. 오른쪽 칸은 레벨과 상관없이 L0 문장과 앱의 어느 회화에든 나오는 낱말 수입니다. 제외한 낱말은 없습니다. 사람 이름과 사전에 없는 꼴은 빈도표를 만들 때 이미 뺐습니다(토큰의 {A['dropped']}%).</p></section>
<h1 style="margin-top:14px">절벽구간</h1>
<section><h2>구간 — L0 · L1 · L2 · L3</h2>
{bars}
<div class="tw" style="margin-top:14px"><table><thead><tr><th>구간</th><th>빈도 순위</th><th>낱말 수</th><th>덮는 몫</th><th>전체 누적</th><th>낱말 100개당 %p</th><th class="grp">지금 회화 {nOld}편에서 아는 낱말(누적)</th></tr></thead><tbody>{crow}</tbody></table></div>{feat}
<p class="mut" style="margin-top:10px">학습 범위는 1~{E[4]:,}위이고, 그 뒤는 학습범위 밖입니다.</p>
<p class="mut" style="margin-top:6px">끊는 법: 빈도 상위 {A['top']:,}개의 합을 100%로 놓습니다. L0는 그 60%. L1은 L0를 뺀 나머지의 55%. L2는 L0 · L1을 뺀 나머지의 60%. L3는 L0 ~ L2를 뺀 나머지의 60%. 끝 순위는 문턱을 넘기 직전 순위입니다. 격접사·어미는 각각 한 낱말로 세고, 모든 어형은 사전으로 기본형에 묶었습니다.</p></section>
<section><h2>그래프 1 — L0 포함, 전체 낱말로</h2><div class="fig">{chart(0, [E[1]], ['c0', 'c4'], 'L0 포함')}{leg(['L0', '밖'])}</div>
<p class="mut" style="margin-top:8px">상위 {A['top']:,}개 전체를 100%로 놓았습니다. 60%에 닿기 직전인 {E[1]}위가 L0의 끝입니다. 회색은 L0 뒤의 낱말입니다.</p></section>
<section><h2>그래프 2 — L0 제외, {E[1] + 1}위부터 남은 낱말로</h2><div class="fig">{chart(E[1], [E[2]], ['c2', 'c4'], 'L0 제외')}{leg(['L1', '밖'])}</div>
<p class="mut" style="margin-top:8px">L0가 덮는 60%를 빼고 남은 40%를 100%로 놓았습니다. 그 55%에 닿는 {E[2]:,}위가 L1의 끝입니다.</p></section>
<section><h2>그래프 3 — L0 · L1 제외, {E[2] + 1}위부터 남은 낱말로</h2><div class="fig">{chart(E[2], [E[3], E[4]], ['c3', 'c5', 'c4'], 'L0·L1 제외')}{leg(['L2', 'L3', '밖'])}</div>
<p class="mut" style="margin-top:8px">L0 · L1이 덮는 82%를 빼고 남은 18%를 100%로 놓았습니다. 60%에 닿는 {E[3]:,}위가 L2의 끝이고, 그 뒤 {E[4]:,}위까지가 L3입니다.</p></section>
<section><h2>낱말 목록 — {E[4]:,}위가 기준</h2>
<p class="mut">{E[4] + 1:,}위부터는 「학습범위 밖」이라 싣지 않았습니다. 「-」로 시작하는 것은 접사, 뜻이 비어 있는 낱말은 아직 뜻풀이를 만들지 않은 것입니다(앱 단어장 1,500개에 있는 낱말만 뜻이 있습니다). 독음은 자동 변환이라 틀릴 수 있고, ё 는 е 로 합쳐 적었습니다.</p>
<div style="margin-top:14px">{words}</div>{leg(['L0', 'L1', 'L2', 'L3'])}</section>
<h1 style="margin-top:14px">몽골어에서 따로 정한 것</h1>
<section><h2>그래프 4 — L0 · L1 · L2 제외, {E[3] + 1:,}위부터 남은 낱말로</h2><div class="fig">{chart(E[3], [E[4]], ['c5', 'c4'], 'L0~L2 제외')}{leg(['L3', '밖'])}</div>
<p class="mut" style="margin-top:8px">L0 ~ L2를 뺀 나머지를 100%로 놓았습니다. 그 60%에 닿는 {E[4]:,}위에서 L3를 끊었습니다. 이 근처는 말뭉치에 한두 번만 나온 낱말이라 자리가 우연에 좌우됩니다.</p></section>
<section><h2>예정 다이얼로그 수와 예상 커버율</h2>
<p>새로 쓰는 회화는 L1 {PL['n1']}편(8턴), L2 {PL['n2']}편(12턴), 합계 {PL['n1'] + PL['n2']}편입니다. 예상 커버율은 L1 {pc(PL['l1'], F['bands'][0])}, L2 {pc(PL['l2'], F['bands'][1])}입니다.</p>
<div class="tw" style="margin-top:10px"><table><thead><tr><th>레벨</th><th style="text-align:left">형식</th><th>예정</th><th>학습 낱말</th><th>만나는 낱말</th><th>커버율</th><th style="text-align:left">근거</th></tr></thead><tbody>{fc}</tbody></table></div>
<div class="tw" style="margin-top:14px"><table><thead><tr><th>참고: L2 편 수를 바꾸면 (L1은 8턴 {PL['n1']}편)</th>{''.join(f'<th>{n}편</th>' for n in ns)}<th>95%에 필요한 편 수</th></tr></thead><tbody>{alt}</tbody></table></div>
<p class="mut" style="margin-top:10px">추정 방법: 자연히 섞여 나오는 낱말(지금 회화의 턴을 무작위로 뽑은 평균)에, 편마다 일부러 넣는 새 낱말을 더했습니다. 일부러 넣는 수는 턴당 0.75개(8턴 6개 · 12턴 9개 · 16턴 12개)로 잡았습니다. 이보다 많이 넣으면 대화가 앞뒤가 안 맞게 된다는 것이 다른 언어의 경험입니다. 옛 회화 중 L1·L2에 남길 편은 세지 않았습니다.</p></section>
<section><h2>L0 「자주 쓰는 문장」 {nS}개</h2>
<p>하루 20문장씩 {len(Z['days'])}일입니다. L0 낱말 {Z['target']}개 중 {Z['covered']}개가 문장에 한 번 이상 나옵니다. 문장 속 낱말은 L0 {pc(mix.get('L0', 0), mt)} · L1 {pc(mix.get('L1', 0), mt)} · L2 {pc(mix.get('L2', 0), mt)} · L3 {pc(mix.get('L3', 0), mt)} · 학습범위 밖 {pc(mix.get('밖', 0), mt)}입니다.</p>
<p class="mut" style="margin-top:6px">화자가 실제로 많이 쓰는 문장으로 골랐고, 길이는 맞추지 않았으며 L0 낱말이 여러 문장에 겹쳐 나옵니다. 앱에 들어가 있고 녹음도 있습니다. 외부 검수는 받지 않았습니다.</p>
<div style="margin-top:14px">{days}</div></section>
</main>"""
(out / 'index.html').write_text(page, encoding='utf-8')
print(len(page), (out / 'words.json').stat().st_size if (out / 'words.json').exists() else 0)
