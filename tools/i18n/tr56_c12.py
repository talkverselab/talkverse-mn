#!/usr/bin/env python3
"""필수 회화 묶음 c12 를 Opus 5.6(claude -p, debug 계정)으로 20개 언어 번역. 언어마다 content_work/<코드>/c12.json → assemble_content 검사.
  python3 tools/i18n/tr56_c12.py <작업폴더> [코드 …]"""
import json, os, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
NAMES = {'en':'English','ja':'Japanese','vi':'Vietnamese','zh-Hant':'Traditional Chinese (Taiwan)','th':'Thai','id':'Indonesian','ms':'Malay','fil':'Filipino (Tagalog)','my':'Burmese','km':'Khmer','lo':'Lao','hi':'Hindi','uz':'Uzbek (Latin script)','kk':'Kazakh (Cyrillic script)','es':'Spanish','pt':'Portuguese (Brazil)','de':'German','fr':'French','it':'Italian','nl':'Dutch'}
codes = sys.argv[2:] or list(NAMES)
src = json.loads((R/'data/i18n/content_chunks/c12.json').read_text())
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
    head = (f"다음은 번역 지침입니다(파일 경로 이야기는 무시하고 규칙만 따르세요).\n\n{brief}\n\n"
            f"대상 언어: {NAMES[c]} (코드 {c}). 앱 화면에서 이미 쓰는 번역어: {json.dumps(terms, ensure_ascii=False)} — 같은 말을 쓰세요. "
            "편 제목 「<주제> 필수 회화 · <부제>」의 「필수 회화」 부분은 위 「토크버스 필수 회화」 번역어에서 브랜드를 뺀 꼴에 맞추세요. "
            "사람 이름은 로마자(Saraa, Bat, Nomin, Temuulen, Dorj, Tsetsgee, Baatar, Oyun 등). 이 10편은 몽골어 문법 함정(-н 이 붙는 수사, мянга 를 빼는 값, 아버지 이름+-ийн, ах·эгч·дүү·та·чи, 띠, 격 어미 모음조화, 시제 어미)을 웃음으로 외우게 하는 회화이니 낱말 풀이와 설명은 대상 언어 학습자에게 그 함정이 보이게 옮기세요.\n\n"
            f"입력은 {len(src)}개 항목의 JSON 목록입니다. 출력은 같은 길이·같은 순서의 번역 문자열 JSON 목록 하나만(다른 글 없이).\n\n")
    out = run(head + json.dumps(src, ensure_ascii=False), c)
    for attempt in range(2):
        wd = R/f'data/i18n/content_work/{c}'; wd.mkdir(parents=True, exist_ok=True)
        (wd/'c12.json').write_text(json.dumps(out, ensure_ascii=False, indent=0))
        r = subprocess.run([sys.executable, str(R/'tools/i18n/assemble_content.py'), c, 'c12'], capture_output=True, text=True)
        msg = (r.stdout + r.stderr).strip()
        if r.returncode == 0: print(msg, flush=True); break
        print(c, '고침', msg[-300:], flush=True)
        if attempt: print(c, '실패', flush=True); break
        fix = head + "앞서 낸 번역 목록에서 아래 검사 오류가 났습니다. 오류 난 번호만 고쳐 전체 목록을 다시 내세요(같은 길이).\n오류:\n" + msg + "\n\n원문:\n" + json.dumps(src, ensure_ascii=False) + "\n\n앞서 낸 번역:\n" + json.dumps(out, ensure_ascii=False)
        out = run(fix, c + '_fix')
