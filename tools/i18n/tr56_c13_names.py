#!/usr/bin/env python3
"""회화 조연 이름 묶음 c13 를 Opus 5.6(claude -p, debug 계정)으로 20개 언어 번역. 언어마다 content_work/<코드>/c13.json → assemble_content 검사.
  python3 tools/i18n/tr56_c13.py <작업폴더> [코드 …]"""
import json, os, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
NAMES = {'en':'English','ja':'Japanese','vi':'Vietnamese','zh-Hant':'Traditional Chinese (Taiwan)','th':'Thai','id':'Indonesian','ms':'Malay','fil':'Filipino (Tagalog)','my':'Burmese','km':'Khmer','lo':'Lao','hi':'Hindi','uz':'Uzbek (Latin script)','kk':'Kazakh (Cyrillic script)','es':'Spanish','pt':'Portuguese (Brazil)','de':'German','fr':'French','it':'Italian','nl':'Dutch'}
codes = sys.argv[2:] or list(NAMES)
src = json.loads((R/'data/i18n/content_chunks/c13.json').read_text())
brief = (R/'data/i18n/TRANSLATE_CONTENT_BRIEF.md').read_text()
brief = brief.split('## 끝나면')[0]
def run(prompt, tag):
    p = W/f'{tag}.txt'; o = W/f'{tag}.out.json'; p.write_text(prompt)
    env = dict(os.environ, CLAUDE_CONFIG_DIR=str(Path.home()/'.claude-debug'))
    with open(p) as fi, open(o,'w') as fo:
        subprocess.run([str(Path.home()/'.local/bin/claude'),'-p','--model','claude-opus-5-6','--output-format','json'], stdin=fi, stdout=fo, env=env, cwd=W, timeout=3000)
    d = json.loads(o.read_text())
    models = list(d.get('modelUsage', {}))
    if any(m != 'claude-opus-5-6' for m in models) or not models: raise SystemExit(f'{tag}: 모델 {models} — 멈춤')
    r = d['result']; m = re.search(r'\[.*\]', r, re.S)
    return json.loads(m.group(0))
for c in codes:
    s = json.loads((R/f'data/i18n/tr/{c}.json').read_text())['s']
    terms = {k: s.get(k) for k in ['회화','필수','토크버스 필수 회화','문법','단계','복습'] if s.get(k)}
    ex = json.loads((R/f'data/i18n/content_out/{c}.json').read_text())['s'].get('바트', 'Bat')
    head = (f"대상 언어: {NAMES[c]} (코드 {c}). 몽골어 학습 앱 회화의 등장인물 이름표를 대상 언어 화면에 맞춰 적으세요. 뜻을 옮기지 말고 소리를 적습니다. "
            "ctx 는 몽골어 원래 이름(Linda·David 는 영어 이름)입니다 — 소리는 ctx 를 따르세요. "
            f"이 앱은 이 언어 화면에서 이름 Бат 을 「{ex}」로 적습니다. 같은 글자 체계로 적으세요(로마자면 Saraa·Dorj·Tsetsgee 처럼 흔한 로마자 표기: ө→u/ö 대신 u 또는 o, ү→u, х→kh, ц→ts, ч→ch, ж→j, ё→yo). "
            "영어 이름은 그 언어에서 흔히 적는 꼴로. 서로 다른 이름은 서로 다르게. 빈 값 없이, 이름만.\n\n"
            f"입력은 {len(src)}개 항목의 JSON 목록입니다. 출력은 같은 길이·같은 순서의 문자열 JSON 목록 하나만(다른 글 없이).\n\n")
    out = run(head + json.dumps(src, ensure_ascii=False), c)
    for attempt in range(2):
        wd = R/f'data/i18n/content_work/{c}'; wd.mkdir(parents=True, exist_ok=True)
        (wd/'c13.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))
        r = subprocess.run([sys.executable, str(R/'tools/i18n/assemble_content.py'), c, 'c13'], capture_output=True, text=True)
        msg = (r.stdout + r.stderr).strip()
        if r.returncode == 0: print(msg, flush=True); break
        print(c, '고침', msg[-300:], flush=True)
        if attempt: print(c, '실패', flush=True); break
        fix = head + "앞서 낸 번역 목록에서 아래 검사 오류가 났습니다. 오류 난 번호만 고쳐 전체 목록을 다시 내세요(같은 길이).\n오류:\n" + msg + "\n\n원문:\n" + json.dumps(src, ensure_ascii=False) + "\n\n앞서 낸 번역:\n" + json.dumps(out, ensure_ascii=False)
        out = run(fix, c + '_fix')
