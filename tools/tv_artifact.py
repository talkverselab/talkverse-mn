#!/usr/bin/env python3
"""필수 회화(data/newdlg/TV/tv_*.json)를 한 장짜리 채팅형 페이지로 만든다. 사용: tools/tv_artifact.py <out.html>"""
import json, glob, html, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = {'Сараа': '사라', 'Бат': '바트', 'Номин': '노민', 'Тэмүүлэн': '테뮬렌'}
e = html.escape
eps = [json.load(open(p)) for p in sorted(glob.glob(ROOT + '/data/newdlg/TV/tv_*.json'))]
def who(d, k):
    v = d['speakers'].get(k, k)
    return '나' if v == '{name}' else (f"{v} · {NAME[v]}" if v in NAME else v)
def txt(s): return e(s.replace('{name}', '민'))
nav = ''.join(f'<a href="#{d["id"].replace("_","-")}">{d["id"][-2:]}</a>' for d in eps)
secs = []
for d in eps:
    theme, _, sub = d['title'].partition(' · ')
    rows = []
    for t in d['turns']:
        me = t['speaker'] == 'A'
        note = f'<p class="nt">{txt(t["note"])}</p>' if t.get('note') else ''
        rows.append(f'<li class="{"me" if me else "ot"}"><span class="sp">{e(who(d, t["speaker"]))}</span>'
                    f'<div class="bb"><p class="tl" lang="mn">{txt(t["tl"])}</p><p class="rd">{txt(t["rd"])}</p>'
                    f'<p class="ko">{txt(t["ko"])}</p>{note}</div></li>')
    by = 'Fable' if 'fable' in str(d.get('by', '')).lower() else str(d.get('by', ''))
    secs.append(f'''<section id="{d["id"].replace("_","-")}"><header><p class="no">{d["id"][-2:]} <span>{e(d.get("emoji",""))}</span></p>
<h2>{e(theme.replace(" 필수 회화",""))}</h2><p class="sub">{e(sub)}</p>
<p class="why"><b>고른 까닭</b> {e(d.get("why",""))}</p><p class="sc">{txt(d.get("scene",""))}</p>
<p class="meta">{len(d["turns"])}줄 · 작성 {e(by)}</p></header><ol>{"".join(rows)}</ol></section>''')
page = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>몽골어 필수 회화</title>
<meta name="claude:search" content="몽골어 학습 앱의 필수 회화 {len(eps)}편을 한 장에 모은 원고 보기 페이지. 편마다 주제와 고른 까닭이 머리에 있고, 대사는 채팅 말풍선으로 몽골어 원문·한글 발음·한국어 뜻·낱말 풀이를 보여 준다. 위쪽 번호를 눌러 편을 옮겨 다닌다.">
<meta name="claude:viewport-fit-sides" content="cover">
<style>
:root{{--bg:#f4f1ea;--card:#fffdf8;--fg:#1d2a33;--mut:#66747d;--line:#ddd6c8;--acc:#2b87bc;--me:#d9ecf7;--ot:#fffdf8;--red:#c44536}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#12181d;--card:#1a232a;--fg:#e8edf0;--mut:#93a2ac;--line:#2c3a44;--acc:#6bb8e3;--me:#1d3b4d;--ot:#1a232a;--red:#e8735f;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#12181d;--card:#1a232a;--fg:#e8edf0;--mut:#93a2ac;--line:#2c3a44;--acc:#6bb8e3;--me:#1d3b4d;--ot:#1a232a;--red:#e8735f;color-scheme:dark}}
html{{padding-block:env(safe-area-inset-top,0px) env(safe-area-inset-bottom,0px)}}body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}}
.wrap{{max-width:680px;margin:0 auto;padding-block:0 48px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}}
h1{{font-size:22px;margin:20px 0 2px}} .lead{{color:var(--mut);margin:0 0 10px}}
nav{{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:var(--bg);display:flex;gap:6px;flex-wrap:wrap;padding:8px 0;border-bottom:1px solid var(--line)}}
nav a{{min-width:36px;text-align:center;padding:6px 0;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--fg);text-decoration:none;font-variant-numeric:tabular-nums;font-weight:600}}
nav a:hover{{border-color:var(--acc);color:var(--acc)}}
section{{min-height:100vh;padding:28px 0 12px;scroll-margin-top:52px;border-bottom:1px solid var(--line)}}
.no{{margin:0;color:var(--red);font-weight:700;letter-spacing:.04em}} .no span{{font-size:20px}}
h2{{font-size:26px;margin:2px 0 0}} .sub{{margin:0 0 12px;font-size:17px;color:var(--acc);font-weight:600}}
.why,.sc{{margin:0 0 8px;padding:10px 12px;border-radius:10px;background:var(--card);border:1px solid var(--line)}}
.why b{{color:var(--red);margin-right:6px}} .sc{{color:var(--mut)}} .meta{{margin:0 0 14px;color:var(--mut);font-size:13px}}
ol{{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}}
li{{display:flex;flex-direction:column;max-width:88%;min-width:0}} li.me{{align-self:flex-end;align-items:flex-end}}
.sp{{font-size:12px;color:var(--mut);margin:0 6px 2px}}
.bb{{padding:9px 12px;border-radius:14px;border:1px solid var(--line);background:var(--ot);overflow-wrap:anywhere}} .me .bb{{background:var(--me);border-color:transparent}}
.bb p{{margin:0}} .tl{{font-size:17px;font-weight:600}} .rd{{font-size:12.5px;color:var(--mut)}} .ko{{margin-top:4px!important}}
.nt{{margin-top:6px!important;padding-top:6px;border-top:1px dashed var(--line);font-size:12.5px;color:var(--mut)}}
</style></head><body>
<div class="wrap"><h1>몽골어 필수 회화</h1><p class="lead">토크버스 필수 회화 {len(eps)}편 · 원고 검토용(학습자 이름 자리는 「민」으로 보임)</p>
<nav aria-label="편 이동">{nav}</nav>{"".join(secs)}</div></body></html>'''
open(sys.argv[1], 'w').write(page)
print(len(eps), len(page))
