#!/usr/bin/env python3
"""새 L1 채팅 회화 리뷰 페이지(사용자 12-02 「리뷰 받고 넣었어야 했는데 리뷰페이지 아티팩트로 만들어줘」).
  python3 tools/newtalk_review_page_mn.py → data/newtalk/review_page/index.html (아티팩트로 게시)
편마다 8줄: 몽골어·독음·한국어, Claude 가 고친 줄은 Grok 원문과 Gemini 지적을 같이 보인다. 줄마다 「고칠 것」 표시와 메모 → 「검토 결과 복사」."""
import glob, html, json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
plan = json.load(open(R / 'data/newtalk/l1/plan.json'))
gem = {}
for f in sorted(glob.glob(str(R / 'data/newtalk/l1/review/gemini_a*.md'))):
    for l in open(f, encoding='utf-8'):
        m = re.match(r'(l1_chat_\d+)\s+(\d)줄?\s*\|\s*([①②③④]+)\s*\|\s*(.*?)\s*\|', l)
        if m: gem[(m[1], int(m[2]))] = (m[3], m[4])
LINE = re.compile(r'^([1-8]) ([ABC]) \((\w+)\): (.+?) / (.+)$', re.M)
eps = []; nfix = 0
for p in plan:
    d = json.load(open(R / f"app/assets/data/dialogues/R1/chat/{p['id']}.json", encoding='utf-8'))
    raw = {int(a): (d_, k) for a, b, c, d_, k in LINE.findall((R / f"data/newtalk/l1/out/{p['id']}.md").read_text(encoding='utf-8'))}
    rows = []
    nm = lambda x: x.replace('{name}', 'Алекс') if any('А' <= c <= 'я' for c in x) else x.replace('{name}', '알렉스')  # 리뷰에서는 이름 자리를 정한 이름으로 보인다(사용자 12-02 「이름 그냥 정해서 진행해」) — 음성 남자판과 같은 이름
    for t in d['turns']:
        o = raw.get(t['num'], ('', '')); ch = o[0].strip() != t['tl'] or o[1].strip() != t['ko']; nfix += ch
        g = gem.get((p['id'], t['num']))
        rows.append(dict(n=t['num'], sp=t['speaker'], who='알렉스(나)' if t['speaker'] == 'A' else d['speakers'][t['speaker']], tl=nm(t['tl']), rd=t['rd'].replace('{name}', '알렉스'), ko=t['ko'].replace('{name}', '알렉스'),
                         old=(nm(o[0]), o[1].replace('{name}', '알렉스')) if ch else None, gem=g, tw=t['num'] == d['twist']))
    eps.append(dict(id=p['id'], title=d['title'], emoji=d['emoji'], scene=p['scene'], reg=p['register'], words=p['words'], rows=rows))
def row(ep, r):
    k = f"{ep['id']}:{r['n']}"
    x = ''
    if r['old']:
        x += f"<div class=was><span class=tag>Grok 원문</span> <span lang=mn>{e(r['old'][0])}</span> <span class=wk>{e(r['old'][1])}</span></div>"
    if r['gem']:
        x += f"<div class=why><span class=tag>Gemini {e(r['gem'][0])}</span> {e(r['gem'][1])}</div>"
    return (f"<li class='ln {'me' if r['sp'] == 'A' else ''}' data-k='{k}'><div class=hd><span class=no>{r['n']}</span><span class=sp>{e(r['who'])}</span>"
            + ("<span class='bd tw'>반전</span>" if r['tw'] else '') + ("<span class='bd fx'>Claude 고침</span>" if r['old'] else '')
            + f"<button type=button class=fl aria-pressed=false>고칠 것</button></div><div class=mn lang=mn>{e(r['tl'])}</div><div class=rd>{e(r['rd'])}</div><div class=ko>{e(r['ko'])}</div>{x}"
            + "<input class=memo type=text placeholder='어떻게 고칠지(비워도 됨)' hidden></li>")
body = ''.join(f"<section class=ep id={ep['id'].replace('_', '-')}><h2><span class=em>{ep['emoji']}</span> {int(ep['id'][-2:])}. {e(ep['title'])}</h2>"
               f"<p class=sc>{e(ep['scene'])} · {e(ep['reg'])}</p><p class=wd>넣을 낱말: <span lang=mn>{e(' · '.join(ep['words']))}</span></p><ol class=lines>{''.join(row(ep, r) for r in ep['rows'])}</ol>"
               f"<label class=epm>이 편 전체 의견<input type=text class=epmemo data-k='{ep['id']}' placeholder='예: 통째로 다시 쓰기, 장면 바꾸기'></label></section>" for ep in eps)
toc = ''.join(f"<a href='#{ep['id'].replace('_', '-')}'>{int(ep['id'][-2:])}</a>" for ep in eps)
page = f"""<!DOCTYPE html><html lang=ko><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>몽골어 L1 회화 리뷰</title>
<link rel=stylesheet href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;800&family=Noto+Sans+KR:wght@400;500;700;900&display=swap">
<style>
:root{{--bg:#f6f8f7;--card:#fff;--fg:#17211e;--mut:#5d6b66;--line:#dbe3df;--warn:#d9363e;--fix:#b58a00;--ok:#1f8a6b;--me:#eef5f2;--kr:"Noto Sans KR",system-ui,sans-serif;--mn:"Noto Sans","Noto Sans KR",system-ui,sans-serif}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#121816;--card:#1b2320;--fg:#e9efec;--mut:#9aa9a3;--line:#2c3733;--warn:#f0646b;--fix:#d9b23a;--ok:#4fc3a0;--me:#202b27;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#121816;--card:#1b2320;--fg:#e9efec;--mut:#9aa9a3;--line:#2c3733;--warn:#f0646b;--fix:#d9b23a;--ok:#4fc3a0;--me:#202b27;color-scheme:dark}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--fg);font-family:var(--kr);font-size:15px;line-height:1.6;padding:24px 16px 120px}}
main{{max-width:760px;margin:0 auto;display:flex;flex-direction:column;gap:22px}}
h1{{font-size:26px;font-weight:900;margin:0}}h2{{font-size:18px;margin:0 0 4px}}p{{margin:0}}.mut,.sc,.wd{{color:var(--mut);font-size:13px}}
.toc{{display:flex;flex-wrap:wrap;gap:6px}}.toc a{{min-width:34px;text-align:center;padding:5px 0;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg);text-decoration:none;font-size:13px;font-variant-numeric:tabular-nums}}
.toc a.has{{border-color:var(--warn);color:var(--warn);font-weight:700}}
.ep{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;scroll-margin-top:12px}}
.lines{{list-style:none;margin:12px 0 0;padding:0;display:flex;flex-direction:column;gap:8px}}
.ln{{border:1px solid var(--line);border-radius:8px;padding:9px 11px;min-width:0}}.ln.me{{background:var(--me)}}.ln.on{{border-color:var(--warn);box-shadow:inset 3px 0 0 var(--warn)}}
.hd{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:12px;color:var(--mut)}}.no{{font-variant-numeric:tabular-nums;font-weight:700}}.sp{{font-weight:700;color:var(--fg)}}
.bd{{font-size:11px;padding:1px 6px;border-radius:9px;border:1px solid currentColor}}.bd.fx{{color:var(--fix)}}.bd.tw{{color:var(--ok)}}
.fl{{margin-left:auto;font:inherit;font-size:12px;padding:4px 10px;border-radius:14px;border:1px solid var(--line);background:transparent;color:var(--mut);cursor:pointer}}
.fl[aria-pressed=true]{{background:var(--warn);border-color:var(--warn);color:#fff}}.fl:focus-visible,input:focus-visible,button:focus-visible{{outline:2px solid var(--ok);outline-offset:2px}}
.mn{{font-family:var(--mn);font-size:18px;font-weight:600;line-height:1.4;overflow-wrap:anywhere;margin-top:3px}}.rd{{font-size:12px;color:var(--mut)}}.ko{{font-size:15px}}
.was,.why{{font-size:12px;color:var(--mut);margin-top:5px;padding-top:5px;border-top:1px dashed var(--line);overflow-wrap:anywhere}}.was [lang=mn]{{font-family:var(--mn);text-decoration:line-through;text-decoration-thickness:1px}}
.tag{{font-weight:700}}.wk{{opacity:.8}}
input[type=text]{{width:100%;margin-top:7px;font:inherit;font-size:14px;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg)}}
.epm{{display:block;margin-top:12px;font-size:12px;color:var(--mut)}}
.bar{{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 16px}}.bar div{{max-width:760px;margin:0 auto;display:flex;align-items:center;gap:12px;flex-wrap:wrap}}
.bar button{{font:inherit;font-weight:700;padding:9px 16px;border-radius:8px;border:0;background:var(--ok);color:#fff;cursor:pointer}}#cnt{{font-size:13px;color:var(--mut)}}
textarea{{width:100%;min-height:120px;font:inherit;font-size:13px;padding:9px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--fg)}}
</style></head><body><main>
<header><h1>몽골어 L1 회화 리뷰</h1>
<p class=mut style="margin-top:6px">새 L1 채팅 회화 {len(eps)}편(8줄씩, {len(eps) * 8}줄)입니다. Grok이 쓰고 Gemini가 검수했고, 지적된 줄은 Claude가 고쳤습니다({nfix}줄 — 「Claude 고침」 표시, 아래에 Grok 원문과 Gemini 지적). 원어민 확인은 받지 않았습니다.</p>
<p class=mut style="margin-top:6px">고칠 줄은 「고칠 것」을 누르고 필요하면 메모를 적으세요. 다 보면 맨 아래 「검토 결과 복사」를 눌러 대화창에 붙여 주시면 됩니다. 표시는 이 브라우저에만 저장됩니다.</p></header>
<nav class=toc aria-label="편 목록">{toc}</nav>
{body}
<section class=ep><h2>검토 결과</h2><p class=mut>「검토 결과 복사」가 안 되면 아래 글을 직접 골라 복사하세요.</p><textarea id=out readonly aria-label="검토 결과"></textarea></section>
</main>
<div class=bar><div><button type=button id=copy>검토 결과 복사</button><span id=cnt></span></div></div>
<script>
const KEY='mn-l1-review-v1';let S={{}};try{{S=JSON.parse(localStorage.getItem(KEY)||'{{}}')}}catch(e){{}}
const save=()=>{{try{{localStorage.setItem(KEY,JSON.stringify(S))}}catch(e){{}}}};
function text(){{const o=[];document.querySelectorAll('.ep[id]').forEach(ep=>{{const id=ep.id.replace(/-/g,'_');const ls=[];
 ep.querySelectorAll('.ln').forEach(li=>{{const s=S[li.dataset.k];if(s&&s.on)ls.push('  '+li.dataset.k.split(':')[1]+'줄 「'+li.querySelector('.mn').textContent+'」'+(s.memo?' → '+s.memo:''))}});
 const em=(S[id]||{{}}).memo;if(ls.length||em){{o.push(id+(em?' — '+em:''));o.push(...ls)}}}});
 return o.length?'[몽골어 L1 회화 리뷰]\\n'+o.join('\\n'):'[몽골어 L1 회화 리뷰] 고칠 것 없음'}}
function paint(){{let n=0;document.querySelectorAll('.ln').forEach(li=>{{const s=S[li.dataset.k]||{{}};li.classList.toggle('on',!!s.on);li.querySelector('.fl').setAttribute('aria-pressed',s.on?'true':'false');
 const m=li.querySelector('.memo');m.hidden=!s.on;if(m.value!==(s.memo||''))m.value=s.memo||'';n+=s.on?1:0}});
 document.querySelectorAll('.epmemo').forEach(i=>{{const v=(S[i.dataset.k]||{{}}).memo||'';if(i.value!==v)i.value=v}});
 document.querySelectorAll('.toc a').forEach(a=>{{const ep=document.querySelector(a.getAttribute('href'));a.classList.toggle('has',!!ep.querySelector('.ln.on')||!!ep.querySelector('.epmemo').value)}});
 document.getElementById('cnt').textContent='고칠 것 '+n+'줄';document.getElementById('out').value=text()}}
document.addEventListener('click',ev=>{{const b=ev.target.closest('.fl');if(!b)return;const k=b.closest('.ln').dataset.k;S[k]=S[k]||{{}};S[k].on=!S[k].on;save();paint();if(S[k].on)b.closest('.ln').querySelector('.memo').focus()}});
document.addEventListener('input',ev=>{{const t=ev.target;if(t.classList.contains('memo')){{const k=t.closest('.ln').dataset.k;S[k]=S[k]||{{on:true}};S[k].memo=t.value}}else if(t.classList.contains('epmemo')){{S[t.dataset.k]={{memo:t.value}}}}else return;save();
 document.getElementById('out').value=text()}});
document.getElementById('copy').addEventListener('click',async ev=>{{const o=document.getElementById('out');o.value=text();try{{await navigator.clipboard.writeText(o.value);ev.target.textContent='복사됨'}}catch(e){{o.scrollIntoView({{block:'center'}});o.focus();o.select();ev.target.textContent='아래 글을 복사하세요'}}
 setTimeout(()=>ev.target.textContent='검토 결과 복사',2500)}});
paint();
</script></body></html>"""
(R / 'data/newtalk/review_page/index.html').write_text(page, encoding='utf-8')
print(len(page), '고친 줄', nfix, 'Gemini 지적 연결', sum(1 for ep in eps for r in ep['rows'] if r['gem']))
