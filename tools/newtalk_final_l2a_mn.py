#!/usr/bin/env python3
"""새 L2 1~10편: 검수 모델이 쓴 원고(data/newtalk/l2/gemini_out)를 한 번 읽고 어색한 줄만 고쳐 확정본 data/newtalk/l2/final/<id>.md 로.
FIX = (편, 줄): (몽골어 또는 None, 한국어 또는 None, 감정 또는 None) — 2026-12-03 밤 Claude 가 읽고 고친 것(원어민·검수 모델 확인 없음)."""
import re, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / 'data/newtalk/l2'
FIX = {
 (2, 2): (None, '{name}이야? 이게 웬일이야!', None), (2, 7): ('Зүгээр л байна, чи яаж байна?', '그냥 잘 지내, 넌 어때?', None),
 (3, 3): ('Би Төв талбай руу явах гэсэн юм.', None, None),
 (4, 2): (None, '네, 안녕하세요? 저는 아누진이에요.', None), (4, 8): (None, '저는 사무실에서 일해요. 무슨 일 하세요?', None),
 (5, 6): ('Цагтаа амжихгүй бол яана аа?', '제시간에 못 가면 어쩌죠?', None), (5, 11): ('Тэнгэр бүрхэг байна, орж магадгүй шүү.', '하늘이 흐리네요, 올지도 몰라요.', None),
 (5, 12): ('За, тэгвэл болгоомжтой явъя.', '네, 그럼 조심히 가요.', None),
 (6, 1): (None, None, 'shy'), (6, 7): (None, '그냥 같이 나가면 좋을 것 같아서.', None), (6, 9): (None, '맞아, 그래서 어쩔 건데?', None), (6, 12): (None, '응, 그러자, 기다릴게!', None),
 (7, 2): (None, '미안해 사라, 버스가 늦어져서.', None), (7, 4): ('Надад битгий гомдоорой л доо.', None, None), (7, 12): ('За, хурдан явъя!', '좋아, 빨리 가자!', None),
 (8, 3): ('Хүлээж бай, би эм аваад өгье.', '기다려, 내가 약 사다 줄게.', None), (8, 11): ('За, би явлаа, хэвтээд амарч бай.', '알겠어, 나 갈게, 누워서 쉬고 있어.', None),
 (8, 12): ('За, баярлалаа, болгоомжтой ирээрэй.', None, 'gentle'),
 (9, 1): ('Чи өчигдөр яагаад алга болчихсон юм бэ?', None, None),
 (10, 1): ('Чи яагаад ингэж сандраад байгаа юм бэ? Зүгээр л ор.', '너 왜 이렇게 긴장해? 그냥 들어와.', None), (10, 6): (None, '어서 와요, {name}. 들어와서 앉아요.', None),
 (10, 7): ('Ээж ээ, зам түгжрээд жаахан удчихлаа.', '엄마, 길이 막혀서 조금 늦었어.', None), (10, 8): ('Сайн байна уу? Зам жаахан түгжрээд, уучлаарай.', None, None),
 (10, 10): (None, '괜찮아. 멀리서 오느라 힘들었겠네.', None), (10, 11): (None, '그럼요, 얘 밤새 준비했잖아요.', None), (10, 12): ('Үгүй ээ, зүгээр ээ. Танд баярлалаа.', None, None),
}
LINE = re.compile(r'^(\d+) ([ABC]) \((\w+)\): (.+?) / (.+)$')
for n in range(1, 11):
    out = []
    for l in (D / f'gemini_out/l2_talk_{n:02d}.md').read_text(encoding='utf-8').splitlines():
        if l.startswith('제목:'): out.append(l.strip()); continue
        m = LINE.match(l.strip())
        if not m: continue
        k, s, emo, tl, ko = m.groups(); f = FIX.get((n, int(k)))
        if f: tl, ko, emo = f[0] or tl, f[1] or ko, f[2] or emo
        out.append(f'{k} {s} ({emo}): {tl} / {ko}  [{"검수 모델 원고→Claude 고침" if f else "검수 모델 원고"}]')
    assert len(out) == 13, (n, len(out))
    (D / f'final/l2_talk_{n:02d}.md').write_text('\n'.join(out) + '\n', encoding='utf-8')
print('확정 10편 · 고친 줄', len(FIX))
