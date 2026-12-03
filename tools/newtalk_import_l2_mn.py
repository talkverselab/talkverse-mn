#!/usr/bin/env python3
"""새 L2 회화(data/newtalk/l2/final/*.md, 검수 반영이 끝난 편) → 앱 편 파일 app/assets/data/dialogues/R2/chat/<id>.json.
대사는 final 그대로(여기서 바꾸지 않는다). 독음은 check_dialogues.py --fix-rd. 무료 = 앞 다섯 편(FREE).
리뷰에서 고친 줄이 생기면 final 을 고치고 이 도구를 다시 돌린다."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent; D = R / 'data/newtalk/l2'
EMO = set('neutral polite stiff cheerful amused teasing excited surprised shout tsukkomi annoyed sad worried flustered shy gentle'.split())
EMOJI = {1: '🛗', 2: '👋', 3: '🚌', 4: '🤝', 5: '🚕', 6: '🎟️', 7: '⏰', 8: '🤧', 9: '🔋', 10: '🏡',
         11: '📞', 12: '🙈', 13: '💸', 14: '💘', 15: '🍻', 16: '🎧', 17: '🎬', 18: '🏃', 19: '🏞️', 20: '🧶',
         21: '🏖️', 22: '🌙', 23: '📚', 24: '🎤', 25: '🏠', 26: '👖', 27: '🧣', 28: '🍜', 29: '🥟', 30: '🧥'}
DOM = {'만남': 'life', '연애': 'love', '친구': 'friends', '취미': 'life', '일·공부': 'work', '쇼핑·맛집': 'life'}
FREE = 5
LINE = re.compile(r'^(\d+) ([ABC]) \((\w+)\): (.+?) / (.+?)(?:\s+\[.+?\])?$', re.M)
out = R / 'app/assets/data/dialogues/R2/chat'; out.mkdir(parents=True, exist_ok=True)
plan = {p['id']: p for p in json.load(open(D / 'plan.json'))}; done = 0
for k, f in enumerate(sorted((D / 'final').glob('l2_talk_*.md'))):
    p = plan[f.stem]; txt = f.read_text(encoding='utf-8'); n = int(f.stem[-2:])
    nm = re.findall(r'[А-ЯӨҮЁ][а-яөүё]+', p['who'])
    turns = [dict(num=int(a), speaker=s, tl=tl, rd='', ko=ko, note='', tags=[], new=[], emotion=emo if emo in EMO else 'worried' if emo in ('nervous', 'scared') else 'neutral') for a, s, emo, tl, ko in LINE.findall(txt)]
    assert len(turns) == 12 and ''.join(t['speaker'] for t in turns) == p['order'], f.stem
    e = dict(id=f.stem, region='R2', island='chat', kind='talk', draft=True, purpose=['chat'], domain=[DOM[p['domain']]], title=re.search(r'^제목: (.+)$', txt, re.M)[1].strip(), emoji=EMOJI[n],
             scene=p['scene'], speakers={'A': '{name}', 'B': nm[0] if nm else p['who'], **({'C': re.search(r'C = (.+)$', p['who'])[1]} if 'C = ' in p['who'] else {})}, register='polite' if '존대' in p['register'] else 'chat', twist=0, twist_type='', flags=[], expressions=[], goal='', turns=turns)
    if k < FREE: e = {'id': e.pop('id'), 'region': e.pop('region'), 'free': True, **e}
    (out / f'{f.stem}.json').write_text(json.dumps(e, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); done += 1
print('편', done)
