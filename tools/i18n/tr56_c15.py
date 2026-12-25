#!/usr/bin/env python3
"""필수 회화 1편 8번 줄(전화번호 끝자리를 말하지 않게) 뜻풀이·메모 2개를 한 번에 20개 언어로 번역 → content_work/<코드>/c15.json → assemble_content 검사.
  python3 tools/i18n/tr56_c15.py <작업폴더>"""
import json, os, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]
W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
codes = sorted(p.stem for p in (R/'data/i18n/tr').glob('*.json'))
src = [x['ko'] for x in json.loads((R/'data/i18n/content_chunks/c15.json').read_text())]
near = ['십이, 삼십사...', '안 온 사람한테 전화해 볼게요. 명단에 번호가 있어요.', 'залгах = 전화 걸다 · жагсаалт = 명단 · дугаар = 번호']
ctx = {c: {k: json.loads((R/f'data/i18n/content_tr/{c}/c12.json').read_text()).get(k) for k in near} for c in codes}
brief = (R/'data/i18n/TRANSLATE_CONTENT_BRIEF.md').read_text().split('## 끝나면')[0]
prompt = (f"번역 지침(파일 경로 이야기는 무시하고 규칙만 따르세요):\n\n{brief}\n\n상황: 가이드가 명단을 보고 손님에게 전화를 겁니다. 앞줄에서 「십이, 삼십사...」까지 읽었고, 이 줄에서 「오십육」까지만 소리 내어 읽은 뒤 끝 두 자리는 말하지 않고 누릅니다. "
          "둘째 항목은 낱말 풀이 메모입니다(몽골어·숫자·「 · 」 구분은 그대로, 뜻만 번역).\n앞뒤 줄의 이미 쓰는 번역(말투·낱말·숫자 적는 법을 맞추세요):\n"
          f"{json.dumps(ctx, ensure_ascii=False)}\n\n번역할 두 항목:\n{json.dumps(src, ensure_ascii=False)}\n\n출력은 {{언어코드: [첫째 번역, 둘째 번역]}} JSON 하나만, 언어코드 {len(codes)}개 모두: {', '.join(codes)}")
env = dict(os.environ)
env.setdefault('CLAUDE_CONFIG_DIR', str(Path.home()/'.claude-world'))
r = subprocess.run([str(Path.home()/'.local/bin/claude'), '-p', '--model', 'claude-opus-5-6', '--output-format', 'json'], input=prompt, capture_output=True, text=True, env=env, cwd=W, timeout=1500)
(W/'out.json').write_text(r.stdout)
d = json.loads(r.stdout); models = list(d.get('modelUsage', {}))
if models != ['claude-opus-5-6']: raise SystemExit(f'모델 {models} — 멈춤')
out = json.loads(re.search(r'\{.*\}', d['result'], re.S).group(0))
assert sorted(out) == codes, set(codes) ^ set(out)
for c in codes:
    wd = R/f'data/i18n/content_work/{c}'; wd.mkdir(parents=True, exist_ok=True)
    (wd/'c15.json').write_text(json.dumps(out[c], ensure_ascii=False, indent=0))
    q = subprocess.run([sys.executable, str(R/'tools/i18n/assemble_content.py'), c, 'c15'], capture_output=True, text=True)
    print(c, 'OK' if q.returncode == 0 else '실패 ' + (q.stdout+q.stderr)[-300:], out[c], flush=True)
