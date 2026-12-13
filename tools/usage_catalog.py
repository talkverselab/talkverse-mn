#!/usr/bin/env python3
"""화면 열람 기록의 화면 목록을 app/tool/usage_catalog.json 으로 내보낸다(USAGE_LOG.md §앱 5, 2026-12-01).
  python3 tools/usage_catalog.py [빌드 번호]
화면 ID = app/lib/services/usage.dart, tier = app/lib/data/entitlement.dart 의 잠금과 같은 기준.
  회화: 편 id(옛 이야기 = L1_<id>). 무료 = R0·R1·옛 이야기 + 커리큘럼 무료 단계의 편.
  자주 쓰는 문장: l0/day<일차>(20문장씩) · l0/set_<묶음 id>(지도 상황 묶음, 12-13). 무료.
  언어감각: sense/<회 id>, 앞 freeSenseLevels 급 무료 · 문법: grammar/lesson<번호>, 앞 freeSteps 스텝 무료.
내용이 늘거나 잠금이 바뀌면 다시 내보내고 uk 세션에 알린다(올리기는 uk)."""
import glob, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent / 'app'
A = R / 'assets/data'
J = lambda p: json.load(open(A / p, encoding='utf-8'))
pages = []
add = lambda page, tier, title: pages.append({'page': page, 'tier': tier, 'title': title})
cur = J('curriculum_mn.json')
free_ids = {i for s in cur['stages'] if s.get('free', s['n'] == 1) for i in s['dialogueIds']}
for p in sorted(glob.glob(str(A / 'dialogues/R[0-4]/*/*.json'))):
    d = json.load(open(p, encoding='utf-8'))
    add(d['id'], 'free' if d.get('free') else 'pro', d['title'])
old = J('dialogues/L1.json')
for e in old['episodes']:
    if e.get('turns'):
        add(f"{old.get('level', 'L1')}_{e['id']}", 'free', e.get('title', e['id']))
for i, lv in enumerate(l for l in J('grammar/sense_course.json')['levels'] if l.get('lessons')):
    for ls in lv['lessons']:
        add(f"sense/{ls['id']}", 'free' if i < cur.get('freeSenseLevels', 5) else 'pro', f"S{lv['id'][1:]} {ls.get('title', '')}".strip())
steps = sorted(glob.glob(str(A / 'grammar/lesson*.json')), key=lambda p: int(re.search(r'lesson(\d+)', p)[1]))
for i, p in enumerate(steps):
    d = json.load(open(p, encoding='utf-8'))
    add(f"grammar/lesson{d.get('lesson', i + 1)}", 'free' if i < cur.get('freeSteps', 2) else 'pro', d.get('title', ''))
l0 = J('sentences/mn_l0.json')
for d, t in enumerate(l0['days'], 1):
    add(f'l0/day{d}', 'free', f'자주 쓰는 문장 {d}일차 {t}')
for b in J('sentences/mn_l0_bundles.json')['sets']:
    add(f"l0/set_{b['id']}", 'free', f"자주 쓰는 문장 지도 · {b['title']}")
bad = [p['page'] for p in pages if not re.fullmatch(r'[\w./:#-]{1,120}', p['page'], re.A)]
assert not bad, bad
assert len({p['page'] for p in pages}) == len(pages), '겹치는 화면 ID'
out = {'build': int(sys.argv[1]), 'pages': pages} if len(sys.argv) > 1 else {'pages': pages}
(R / 'tool').mkdir(exist_ok=True)
(R / 'tool/usage_catalog.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('화면', len(pages), {t: sum(p['tier'] == t for p in pages) for t in ('free', 'pro')})
