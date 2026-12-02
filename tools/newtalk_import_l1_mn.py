#!/usr/bin/env python3
"""새 L1 채팅 회화 20편(data/newtalk/l1/final/*.md) → 앱 편 파일 app/assets/data/dialogues/R1/chat/<id>.json.
대사는 final 그대로(여기서 바꾸지 않는다). 독음은 check_dialogues.py --fix-rd, 메모는 넣을 낱말 가운데 그 줄에 나온 것의 뜻."""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools/freq')); import cliff_mn as C
META = {  # 제목 · 이모지
 1: ('오늘 왔다고?', '👋'), 2: ('사랑해는 이렇게', '✍️'), 3: ('거기도 닫았어', '🚪'), 4: ('내일 같이 가 보자', '🌄'), 5: ('차를 두고 왔어', '🚗'),
 6: ('벌써 죽었어', '🎮'), 7: ('아내 아니고', '👨‍👩‍👧‍👦'), 8: ('걱정돼', '💊'), 9: ('침대 밑에 있었어', '👛'), 10: ('둘 다 가고 싶어', '🗳️'),
 11: ('나도 6개월 전에 왔어', '❄️'), 12: ('죽지 마', '🎬'), 13: ('지금 허락했어', '🏖️'), 14: ('백만이라고?', '💸'), 15: ('같이 세계를', '🌍'),
 16: ('네가 여기 있었으면', '🌇'), 17: ('성장할 수 있는 직장', '📱'), 18: ('적당히 하자', '🏃'), 19: ('벌써 사 놨어', '🎁'), 20: ('가방을 안 내놨어요', '🚐'),
}
A = json.load(open(R / 'data/freq/cliff_analysis_mn.json'))
EMO = set('neutral polite stiff cheerful amused teasing excited surprised shout tsukkomi annoyed sad worried flustered shy gentle'.split())
gloss = {w[1]: w[3] for l in A['levels'] for w in l['list'] if w[3]}
tk = lambda t: {x for w in re.findall(r'[А-Яа-яЁёӨөҮү]+', t) for x in C.tokens(w.lower().replace('ё', 'е')) if not x.startswith('-')}  # 접사 토큰은 빼고 기본형끼리만 견준다
out = R / 'app/assets/data/dialogues/R1/chat'; out.mkdir(parents=True, exist_ok=True)
for n, p in enumerate(json.load(open(R / 'data/newtalk/l1/plan.json')), 1):
    names = re.findall(r'[А-ЯӨҮЁ][а-яөүё]+', p['who'])
    sp = {'A': '{name}'}; [sp.__setitem__('BC'[i], nm) for i, nm in enumerate(names)]
    turns = []
    for num, s, emo, tl, ko in re.findall(r'^([1-8]) ([ABC]) \((\w+)\): (.+?) / (.+)$', (R / f"data/newtalk/l1/final/{p['id']}.md").read_text(encoding='utf-8'), re.M):
        note = ' · '.join(f'{w} = {gloss[w]}' for w in p['words'] if w in gloss and tk(w) & tk(tl))
        turns.append(dict(num=int(num), speaker=s, tl=tl, rd='', ko=ko, note=note, tags=[], new=[], emotion=emo if emo in EMO else 'worried' if emo in ('scared', 'afraid') else 'neutral'))
    assert len(turns) == 8 and ''.join(t['speaker'] for t in turns) == p['order'], p['id']
    e = dict(id=p['id'], region='R1', island='chat', kind='chat', draft=True, purpose=['chat'], domain=['chat'], title=META[n][0], emoji=META[n][1], scene=p['scene'],
             speakers=sp, register='polite' if p['register'] == '존대' else 'chat', twist=p['twist'], twist_type=p['twist_type'], flags=[], expressions=[], goal=' · '.join(p['words']), turns=turns)
    (out / f"{p['id']}.json").write_text(json.dumps(e, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('편', len(list(out.glob('*.json'))))
