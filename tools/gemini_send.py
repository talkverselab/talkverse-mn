#!/usr/bin/python3
"""Gemini(M4 Chrome, GEMINI_CDP_PORT 기본 9226 — ssh -L 터널)에 프롬프트 파일을 보내고 답을 저장한다.
  /usr/bin/python3 tools/gemini_send.py <프롬프트> <저장>
건마다 전용 백그라운드 탭을 열고 끝나면 닫는다(새 창은 M4 화면을 가린다) — 그래서 여러 건을 동시에 돌릴 수 있다(tools/gemini_batch.py).
마지막 줄: OK <저장> | TIMEOUT | NOINPUT | BLOCKED(Google 로봇 확인) | NOSEND | BADMODEL <모델> | LOGGEDOUT(구글 로그아웃 — 사람이 로그인할 때까지 멈춤) | REFUSED <답 앞부분>
모델은 Pro 여야 한다(2026-11-06: 기본 Flash-Lite 는 거절·끊긴 답이 많았다 — 화면 왼쪽 아래 선택기에서 3.1 Pro). 저장 파일 첫 줄에 모델을 남긴다.
왜 전용 창인가(2026-11-06): 한 탭을 새 채팅으로 돌리면 옛 채팅이 남은 사이에 글을 넣었다가 화면이 바뀌며 글이 사라져, 질문 없이 5분을 기다리는 TIMEOUT 이 났다."""
import json, os, sys, time, urllib.request
sys.path.insert(0, '/Users/talkverse/Hanja/tools'); import grok_cdp as g
import websocket
PORT = os.environ['GEMINI_CDP_PORT']  # 기본 포트 없음 — M4 9226 은 베트남어 전용 크롬이라 쓰지 않는다(uk 12-02); g.PORT = PORT; g.BASE = 'http://127.0.0.1:' + PORT
src, dst = sys.argv[1], sys.argv[2]
ANS = "[...document.querySelectorAll('model-response')].map(e=>e.innerText)"
BOX = "document.querySelector('rich-textarea .ql-editor, div[contenteditable=true]')"
BUSY = "!!document.querySelector('button[aria-label*=\"중지\"], button[aria-label*=\"Stop\"]')"
SEND = "(()=>{const b=document.querySelector('button.send-button, button[aria-label*=\"보내기\"], button[aria-label*=\"Send\"]');if(b)b.click()})()"
MODEL = "[...document.querySelectorAll('button')].map(b=>((b.getAttribute('aria-label')||'').match(/현재 (.+?) 모드/)||[])[1]||b.innerText.trim()).filter(t=>/Flash|Pro|Argon|Neon|자동|Hydrogen|카본|Carbon|심층 분석|일상생활|코드/.test(t))[0]||''"  # 2026-11-22: 모델 단추가 「모드 선택 도구 열기, 현재 Neon 모드 사용 중」으로 바뀜


def browser(method, **params):
    v = json.load(urllib.request.urlopen(g.BASE + '/json/version'))['webSocketDebuggerUrl']
    ws = websocket.create_connection(v.replace(':9222/', ':' + PORT + '/').replace('localhost', '127.0.0.1'), timeout=30, suppress_origin=True)
    ws.send(json.dumps({'id': 1, 'method': method, 'params': params}))
    while True:
        m = json.loads(ws.recv())
        if m.get('id') == 1:
            ws.close(); return m.get('result', m)


def run(c):
    for _ in range(40):  # 입력창·모델 단추가 뜰 때까지
        time.sleep(0.5)
        model = (c.ev(MODEL) or '').strip()
        if model and c.ev("!!" + BOX): break
    else:
        return 'BLOCKED' if 'google.com/sorry' in (c.ev('location.href') or '') else 'NOINPUT'
    # 2026-11-23: 「자동 모드」가 한도가 아니라 구글 로그아웃 화면이었다(uk 확인) — 「로그인」 단추가 보이면 LOGGEDOUT(재시도하지 않음)
    if c.ev("[...document.querySelectorAll('a,button')].filter(e=>/^(로그인|Sign in)$/.test((e.innerText||'').trim())).length>0&&!document.querySelector('[aria-label*=\"Google 계정\"],[aria-label*=\"Google Account\"]')"): return 'LOGGEDOUT'
    if os.environ.get('GEMINI_AUTO'):  # 자동 모드 그대로 보낸다(사용자 11-25 vi 창 「심층 분석 안해도 충분히 분석해줘」, uk 12-02) — 모델을 고르지 않음(결제 안내가 뜸)
        pass
    elif not any(x in model for x in ('Argon', 'Pro', 'Neon', '심층 분석')):
        # 2026-12-02: 새 탭은 늘 「자동」으로 열린다 — 이 탭에서 「심층 분석」을 고른다(한도면 메뉴에 「한도」 문구 → 그대로 BADMODEL)
        c.ev("(()=>{const b=[...document.querySelectorAll('button')].find(b=>(b.getAttribute('aria-label')||'').includes('모드 선택'));if(b)b.click()})()"); time.sleep(2)
        st = c.ev("(()=>{const e=[...document.querySelectorAll('[role=menuitem],[role=menuitemradio],.mat-mdc-menu-item')].find(e=>e.innerText.includes('심층 분석'));if(!e)return 'none';const t=e.innerText.replace(/\\s+/g,' ');if(/한도/.test(t))return 'LIMIT';e.click();return 'ok'})()")
        time.sleep(2); model = (c.ev(MODEL) or '').strip()
        if c.ev("/업그레이드/.test([...document.querySelectorAll('[role=dialog],mat-dialog-container,.cdk-overlay-pane')].map(e=>e.innerText).join(' '))"):
            return 'BADMODEL 업그레이드 안내 — 이 계정으로는 「심층 분석」을 고를 수 없음(요금제·한도, 사람이 확인)'
        if st != 'ok': return 'BADMODEL ' + model + ' ' + str(st)
    if not os.environ.get('GEMINI_AUTO') and ('Lite' in model or not any(x in model for x in ('Argon', 'Pro', 'Neon', '심층 분석'))): return 'BADMODEL ' + model  # 2026-11-22 Argon 이 목록에서 빠지고 「4 Neon」만 남음 — 최상위라 받음  # 2026-11-11 한도 뒤 Flash 로 떨어져 빈 답(오류 0) — Argon·Pro 만 받음
    c.ev("document.title='[몽골어 mn] Gemini 검수 — '+document.title")  # 창 이름으로 어느 세션 것인지 보이게
    c.ev(BOX + ".focus()")
    c.call('Input.insertText', text=open(src, encoding='utf-8').read().strip()); time.sleep(1)
    for _ in range(5):
        c.ev(SEND); time.sleep(3)
        if c.ev("document.querySelectorAll('user-query').length"): break
    else:
        return 'NOSEND'
    last, stable, blank = '', 0, 0
    for k in range(100):  # 3편 묶음 답은 길다(최대 약 8분)
        time.sleep(5)
        path = c.ev('location.pathname') or ''
        busy = c.ev(BUSY)
        els = [x for x in (c.ev(ANS) or []) if len(x.strip()) > 40]
        cur = els[-1] if els else ''
        # 생성이 끝났는데 본문이 비면 바로 새로 고친다. 채팅 주소(/app/…)가 생기기 전에 고치면 채팅이 사라진다.
        blank = blank + 1 if not busy and not cur and '/app/' in path else 0
        if blank >= 2:
            blank = 0; c.call('Page.reload'); time.sleep(6); continue
        if cur and cur == last and not busy:
            stable += 1
            if stable >= 2: break
        else: stable = 0
        last = cur
    if not last:
        return 'TIMEOUT %s q %s r %s' % (c.ev('location.pathname'), c.ev("document.querySelectorAll('user-query').length"), c.ev("document.querySelectorAll('model-response').length"))
    if not os.environ.get('GEMINI_ANY') and sum(m in last for m in '①②③④⑤') < 5:  # GEMINI_ANY=1 — 회화 검수 꼴이 아닌 답(L0 문장 검수 등)도 받는다  # 검수 항목이 없는 답은 저장하지 않는다
        return 'REFUSED ' + last.strip()[:60].replace('\n', ' ')
    open(dst, 'w', encoding='utf-8').write(f'<!-- Gemini 모델: {model} -->\n' + last.strip() + '\n')
    return 'OK ' + dst


# 공용 크롬에서 다른 세션 탭과 섞이지 않게 자기 창을 따로 쓴다(사용자 12-02 「탭 나누자 헷갈린다」·「창이 계속 떠 있는 편이 좋아」).
# 창 이름이 「[몽골어 mn]」으로 시작하는 창이 있으면 그 창을 다시 쓰고(새 대화로), 없으면 새 창을 연다. 끝나도 닫지 않는다 —
# 작업을 다 마치면 `GEMINI_CLOSE=1 … gemini_send.py` 로 그 창만 닫는다.
MARK = '[몽골어 mn]'
mine = [t for t in json.load(urllib.request.urlopen(g.BASE + '/json/list')) if t.get('type') == 'page' and t.get('title', '').startswith(MARK)]
if os.environ.get('GEMINI_CLOSE'):
    for t in mine:
        urllib.request.urlopen(g.BASE + '/json/close/' + t['id']).read()
    print('CLOSED', len(mine)); sys.exit(0)
if mine:
    tid = mine[0]['id']
    c0 = g.CDP({'webSocketDebuggerUrl': f'ws://127.0.0.1:{PORT}/devtools/page/{tid}'}); c0.call('Page.navigate', url='https://gemini.google.com/app'); time.sleep(4)
else:
    tid = browser('Target.createTarget', url='https://gemini.google.com/app', newWindow=True, background=True)['targetId']
c = g.CDP({'webSocketDebuggerUrl': f'ws://127.0.0.1:{PORT}/devtools/page/{tid}'})
try:
    r = run(c)
finally:
    try:
        c.ev("document.title.startsWith('%s')||(document.title='%s Gemini 검수 — '+document.title)" % (MARK, MARK))
    except Exception:
        pass
print(r); sys.exit(0 if r.startswith('OK') else 1)
