#!/usr/bin/env python3
"""무료 회화 편 표시 — 편 파일의 `"free": true` (PAYWALL_SPEC §2 개정 2026-12-03: L0 전부 · L1 절반 · L2·L3 다섯 편씩, 나머지는 이용권).
  python3 tools/free_mark_mn.py    → 편 파일을 고치고 data/review/free_episodes_mn.json 에 목록
고르는 법: L1(R1)은 주제마다 id 순으로 앞 절반. L2(R2)·L3(R3)은 주제마다 첫 편 하나씩 다섯 편. EXCLUDE 는 무료에서 빼고 다음 편을 넣는다.
무료 편을 바꾸려면 이 표(PICK·EXCLUDE)를 고쳐 다시 돌리고 `script_publish.py --publish` — 편 파일을 손으로 고치지 않는다."""
import json, glob, re, pathlib, collections
R = pathlib.Path(__file__).resolve().parent.parent
EXCLUDE = {'r1_survival_a2', 'r1_culture_a5'}  # 한국 사람 전제가 남은 편(12-03 점검) — 고치기 전에는 무료로 내세우지 않는다
R23 = {'R2': ['friends', 'life', 'love', 'travel', 'work'], 'R3': ['culture', 'friends', 'life', 'love', 'travel']}
by = collections.defaultdict(list)
for f in sorted(glob.glob(str(R / 'app/assets/data/dialogues/R[0-4]/*/*.json'))):
    d = json.load(open(f, encoding='utf-8')); by[(d['region'], d['island'])].append((d['id'], f))
free = set()
for (reg, isl), eps in by.items():
    ok = [i for i, _ in eps if i not in EXCLUDE]
    if reg == 'R1': free |= set(ok[:len(eps) // 2])
    elif isl in R23.get(reg, []): free.add(ok[0])
n = collections.Counter()
for (reg, isl), eps in by.items():
    for i, f in eps:
        s = open(f, encoding='utf-8').read(); s2 = re.sub(r'\n "free": (true|false),', '', s)
        if i in free: s2 = re.sub(r'(\n "region": "[^"]+",)', r'\1\n "free": true,', s2, count=1); n[reg] += 1
        if s2 != s: open(f, 'w', encoding='utf-8').write(s2)
        assert json.loads(s2).get('free', False) == (i in free), i
out = R / 'data/review/free_episodes_mn.json'; out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({'rule': 'L1 절반 · L2·L3 다섯 편씩', 'count': dict(n), 'free': sorted(free)}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('무료', dict(n), '· 편 수', {r: sum(len(e) for (x, _), e in by.items() if x == r) for r in ('R1', 'R2', 'R3')})
