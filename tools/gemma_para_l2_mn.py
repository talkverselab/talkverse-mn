#!/usr/bin/env python3
"""Claude 밑글(data/newtalk/l2/draft/<id>.md)을 GB10 젬마에 보내 줄마다 바꿔 말한 문장 2개를 받는다 → data/newtalk/l2/gemma/<id>.json
  python3 tools/gemma_para_l2_mn.py <id>…     한 번에 한 편, 제한 30분, 실패하면 5분 뒤 한 번 더. 서버 설정은 건드리지 않는다."""
import json, re, sys, time, pathlib, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent; D = R / 'data/newtalk/l2'
URL = 'http://100.84.94.23:11434/api/chat'
PLAN = {p['id']: p for p in json.load(open(D / 'plan.json'))}
SYS = ('Чи Улаанбаатарт өссөн 20 настай монгол хүн. Чиний ажил бол яриа хэлцлийн мөр бүрийг ижил утгатай, '
       'жинхэнэ ярианы хэлээр өөрөөр хэлж өгөх.')
ASK = '''아래는 몽골어 학습용 회화 한 편이다(성우가 읽고 학습자가 소리 내어 따라 말한다).
장면: {scene}
인물: A = 학습자({{name}} 자리 그대로) · B = {who}
말투: {reg}

{body}

줄마다 **같은 뜻·같은 화자·같은 말투로 바꿔 말한 몽골어 문장 2개**를 써라.
- 울란바토르 20대가 입으로 실제 하는 말. 문어체·번역투 금지.
- 키릴 글자만(라틴 문자·한자·한글 금지), 낱말 9개 이하, 1~2문장.
- 앞뒤 줄과 이어져야 한다. 뜻을 바꾸거나 새 정보를 넣지 않는다. `{{name}}` 은 그대로 둔다.
- 밑글과 낱말 순서만 바꾼 것이 아니라 실제로 다르게 말하는 표현으로.
답은 JSON 만: {{"lines":[{{"n":1,"v":["…","…"]}}, … ,{{"n":12,"v":["…","…"]}}]}}'''


def ask(p, body, want):
    tail = '' if len(want) == 12 else f"\n이번에는 {', '.join(map(str, want))}번 줄만 답한다(다른 줄은 앞뒤 흐름 참고용)."
    req = {'model': 'gemma4:31b-it-qat', 'stream': False, 'think': False, 'format': 'json',
           'options': {'temperature': 0.7, 'num_ctx': 4096},
           'messages': [{'role': 'system', 'content': SYS},
                        {'role': 'user', 'content': ASK.format(scene=p['scene'], who=p['who'], reg=p['register'], body=body) + tail}]}
    r = json.load(urllib.request.urlopen(urllib.request.Request(URL, json.dumps(req).encode(), {'Content-Type': 'application/json'}), timeout=1800))
    return {int(l['n']): l['v'] for l in json.loads(r['message']['content'])['lines'] if isinstance(l.get('v'), list) and l['v']}


def one(i):
    """12줄을 한 번에 묻고, 일부만 오면(젬마가 가끔 몇 줄에서 끊는다) 빠진 줄만 한 번 더 묻는다. 그래도 빠진 줄은 빈 칸(밑글을 씀)."""
    p = PLAN[i]; body = (D / 'draft' / f'{i}.md').read_text(encoding='utf-8')
    body = '\n'.join(l.split(' / ')[0] + '   (뜻: ' + l.split(' / ')[1] + ')' for l in body.splitlines() if re.match(r'\d', l))
    t = time.time(); got = ask(p, body, list(range(1, 13)))
    miss = [n for n in range(1, 13) if n not in got]
    if miss: got.update({n: v for n, v in ask(p, body, miss).items() if n in miss})
    j = {'lines': [{'n': n, 'v': got.get(n, [])} for n in range(1, 13)]}
    (D / 'gemma').mkdir(exist_ok=True)
    (D / 'gemma' / f'{i}.json').write_text(json.dumps(j, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return f"{round(time.time() - t)} s 빈 줄 {sum(not l['v'] for l in j['lines'])}"


for i in sys.argv[1:]:
    if (D / 'gemma' / f'{i}.json').exists(): print('skip', i); continue
    for attempt in (1, 2):
        try:
            print(time.strftime('%H:%M'), i, 'OK', one(i), flush=True); break
        except Exception as e:
            print(time.strftime('%H:%M'), i, 'FAIL', attempt, repr(e)[:200], flush=True)
            if attempt == 1: time.sleep(300)
