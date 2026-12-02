#!/bin/zsh
# 새 L1 채팅 회화를 Grok 이 처음부터 쓴다(사용자 12-02 「그록에 요청해줘」 → 「새 회화 쓰기」). 뼈대 data/newtalk/l1/brief/<id>.txt → 답 data/newtalk/l1/out/<id>.md
#   GROK_HOST=m4 GROK_CDP_PORT=9235 GROK_CHAT=<방 id> zsh tools/grok_write_l1_mn.sh <id>...
# 방 첫 메시지에 규칙(tools/prompts/write_grok_l1_mn.md)을 글로 붙인다(첨부 없음). 8줄·화자 순서가 뼈대와 다르면 같은 방에서 한 번 다시. LIMIT 이면 멈춤.
cd "$(dirname "$0")/.."
D=data/newtalk/l1; LOG=$D/run.log; chat="${GROK_CHAT:-}"; TMP=$(mktemp -d)
ok() { python3 - "$1" <<'P'
import json,re,sys
i=sys.argv[1]; pl={p['id']:p for p in json.load(open('data/newtalk/l1/plan.json'))}[i]
got=''.join(m[1] for m in re.findall(r'^\s*([1-8])\s+([ABC])\s*\(',open(f'data/newtalk/l1/out/{i}.md').read(),re.M))
sys.exit(0 if got==pl['order'] else 1)
P
}
send() {
  local id=$1 f=$2 r rc
  if [[ -z $chat ]]; then r=$(python3 tools/grok_text.py $f $D/out/$id.md </dev/null 2>&1)
  else r=$(python3 tools/grok_text.py $f $D/out/$id.md --chat "$chat" </dev/null 2>&1); fi
  rc=$?; local c=$(echo $r | grep '^CHAT ' | awk '{print $2}' | sed 's/?.*//'); [[ -n $c ]] && chat=$c
  echo "$(date +%H:%M) $id rc=$rc $(echo $r | grep -E '저장|LIMIT|시간초과' | tr '\n' ' ')" | tee -a $LOG
  return $rc
}
for id in "$@"; do
  [[ -s $D/out/$id.md ]] && ok $id && { echo "skip $id"; continue; }
  if [[ -z $chat ]]; then { cat tools/prompts/write_grok_l1_mn.md; echo; echo "위가 이 방의 규칙이다. 첫 편 뼈대:"; echo; cat $D/brief/$id.txt; } > $TMP/m.txt
  else cp $D/brief/$id.txt $TMP/m.txt; fi
  send $id $TMP/m.txt; rc=$?
  [[ $rc -eq 3 ]] && { echo "LIMIT — 멈춤" | tee -a $LOG; exit 3; }
  if [[ $rc -ne 0 ]] || ! ok $id; then
    sleep 15; { echo "방금 답은 형식이 맞지 않는다. 정확히 8줄, 화자 순서를 뼈대대로 다시 써 줘."; cat $D/brief/$id.txt; } > $TMP/m.txt
    send $id $TMP/m.txt; rc=$?; [[ $rc -eq 3 ]] && { echo "LIMIT — 멈춤" | tee -a $LOG; exit 3; }
    ok $id || { echo "$(date +%H:%M) $id 형식 안 맞음 — 남김" | tee -a $LOG; mv $D/out/$id.md $D/out/$id.bad 2>/dev/null; }
  fi
  sleep 20
done
echo "끝 $(ls $D/out/*.md | wc -l)편" | tee -a $LOG
