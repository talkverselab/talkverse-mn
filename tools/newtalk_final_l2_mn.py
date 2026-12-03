#!/usr/bin/env python3
"""새 L2: 검토본(picked) + 제미나이 지적 반영(FIX) → 확정본 data/newtalk/l2/final/<id>.md
제미나이 답은 data/newtalk/l2/gemini_check/<id>.md. 검수를 안 거친 편은 확정본을 만들지 않는다.  python3 tools/newtalk_final_l2_mn.py"""
import re, pathlib, collections
D = pathlib.Path(__file__).resolve().parent.parent / 'data/newtalk/l2'
N = {'l2_talk_11': 4, 'l2_talk_12': 5, 'l2_talk_13': 3, 'l2_talk_14': 3, 'l2_talk_15': 5}  # 편마다 제미나이 지적 수
FIX = {  # (편, 줄): (몽골어 또는 None, 한국어 또는 None) — 제미나이 지적 가운데 받아들인 것
 ('11', 3): ('Би ч гэсэн гэртээ зүгээр хэвтээд л байна.', None),
 ('11', 9): (None, '뭐 좀 먹을까? 나 배고파졌어.'),
 ('11', 11): ('Болно. Гэхдээ хоцрохгүй биз дээ?', '돼. 근데 안 늦는 거지?'),
 ('12', 2): (None, '미안, 요즘 좀 바빴어.'),
 ('12', 6): ('Тийм, өнгөрсөн сард ажлаасаа гарчихсан.', '응, 지난달에 그만뒀어.'),
 ('12', 11): ('Сайн байна. Чи заавал чадна аа.', None),
 ('12', 12): (None, '고마워. 나중에 밥 살게.'),
 ('13', 1): ('{name}, нэг юм гуйх гээд.', None),
 ('13', 5): (None, '오만 투그릭만 빌려줘.'),
 ('13', 10): ('За за, одоо шилжүүлье.', None),
 ('14', 6): ('Чи тэрийг хараад л инээгээд байдаг.', '넌 걔만 보면 웃고 있잖아.'),
 ('14', 10): (None, '말 안 하면 나중에 많이 후회해.'),
 ('15', 2): (None, '누구야? 나 너 모르는데.'),
 ('15', 10): ('Ирэх амралтын өдөр хамт хоол идье.', '다음 주말에 같이 밥 먹자.'),
 ('15', 11): ('За, би тэрнээс асуугаад хэлье.', None),
}
# 받아들이지 않은 지적: 14편 9줄(「Чамд сайн биш бол」은 사람이 바뀜 — 「Үгүй гэвэл」 그대로) · 15편 2줄 몽골어(뜻은 맞음, 번역만 반말로) · 15편 8줄(번역 어감, 그대로)
(D / 'final').mkdir(exist_ok=True); tot = collections.Counter(); n = 0
for f in sorted((D / 'picked').glob('l2_*.md')):
    i = f.stem
    if not (D / 'gemini_check' / f'{i}.md').exists(): continue
    out = []
    for l in f.read_text(encoding='utf-8').splitlines():
        m = re.match(r'(\d+) ([ABC]) \((\w+)\): (.+?) / (.+?)  \[(.+)\]$', l)
        if not m: out.append(l); continue
        k, sp, em, mn, ko, src = m.groups(); fx = FIX.get((i[-2:], int(k)))
        if fx:
            if fx[0]: mn = fx[0]; src += '→제미나이 지적 반영'
            if fx[1]: ko = fx[1]
        assert len(re.findall(r'[А-Яа-яЁёӨөҮү]+', mn)) <= 9
        tot[src] += 1; out.append(f'{k} {sp} ({em}): {mn} / {ko}  [{src}]')
    (D / 'final' / f'{i}.md').write_text('\n'.join(out) + '\n', encoding='utf-8'); n += 1
print(n, '편 · 제미나이 지적', sum(N.values()), '· 반영', len(FIX), dict(tot))
