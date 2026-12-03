#!/bin/zsh
# 새 L2 회화를 Gemini 가 처음부터 쓴다(12-03 따라 말하기 기준으로 다시 — 규칙 write_shadow_mn.md, 뼈대 newtalk_plan_l2_mn.py).
#   GEMINI_CDP_PORT=9235 zsh tools/gemini_write_l2_mn.sh <id>...   뼈대 data/newtalk/l2/brief → 답 data/newtalk/l2/out/<id>.md
# 편마다 새 대화(규칙 + 뼈대). 12줄·화자 순서가 뼈대와 다르면 한 번 다시. 60초 간격. BLOCKED·LOGGEDOUT 이면 멈춤.
cd "$(dirname "$0")/.."
D=data/newtalk/l2; LOG=$D/run.log; TMP=$(mktemp -d)
ok() { python3 - "$1" <<'P'
import json,re,sys
i=sys.argv[1]; pl={p['id']:p for p in json.load(open('data/newtalk/l2/plan.json'))}[i]
got=''.join(m[1] for m in re.findall(r'^[\s*`]*(\d{1,2})\s+([ABC])\s*\(',open(f'data/newtalk/l2/out/{i}.md').read(),re.M))
sys.exit(0 if got==pl['order'] else 1)
P
}
for id in "$@"; do
  [[ -s $D/out/$id.md ]] && ok $id && { echo "skip $id"; continue; }
  { cat tools/prompts/write_shadow_mn.md; echo; echo "이번 편 뼈대:"; echo; cat $D/brief/$id.txt; } > $TMP/m.txt
  for try in 1 2; do
    r=$(GEMINI_AUTO=1 GEMINI_ANY=1 /usr/bin/python3 tools/gemini_send.py $TMP/m.txt $D/out/$id.md 2>&1 | tail -1)
    echo "$(date +%H:%M) $id $try $r" | tee -a $LOG
    case "$r" in BLOCKED*|LOGGEDOUT*) echo "멈춤" | tee -a $LOG; exit 3;; esac
    [[ -s $D/out/$id.md ]] && ok $id && break
    [[ $try -eq 2 ]] && { echo "$(date +%H:%M) $id 형식 안 맞음 — 남김" | tee -a $LOG; mv $D/out/$id.md $D/out/$id.bad 2>/dev/null; }
    /bin/sleep 60
  done
  /bin/sleep 60
done
echo "끝 $(ls $D/out/*.md 2>/dev/null | wc -l)편" | tee -a $LOG
