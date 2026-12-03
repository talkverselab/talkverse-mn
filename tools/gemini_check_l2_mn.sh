#!/bin/zsh
# 새 L2 검토본(data/newtalk/l2/picked)을 Gemini 에 한 편씩 보내 지적만 받는다 → data/newtalk/l2/gemini_check/<id>.md
#   GEMINI_CDP_PORT=9235 zsh tools/gemini_check_l2_mn.sh <id>...    60초 간격, BLOCKED·LOGGEDOUT 이면 멈춤. 자동 모드 그대로.
cd "$(dirname "$0")/.."
D=data/newtalk/l2; LOG=$D/check.log; TMP=$(mktemp -d); mkdir -p $D/gemini_check
for id in "$@"; do
  [[ -s $D/gemini_check/$id.md ]] && { echo "skip $id"; continue; }
  python3 - $id > $TMP/m.txt <<'P'
import json,re,sys
i=sys.argv[1]; p={x['id']:x for x in json.load(open('data/newtalk/l2/plan.json'))}[i]
body='\n'.join(re.sub(r'\s*\[[^\]]+\]$','',l) for l in open(f'data/newtalk/l2/picked/{i}.md',encoding='utf-8').read().splitlines() if re.match(r'\d',l))
print(f'''[{i}] 아래는 한국인 학습자용 몽골어 회화 1편입니다(성우가 읽고 학습자가 소리 내어 따라 말합니다). 기준 말투는 **울란바토르 할하 구어(일상 회화)**입니다.
인물: A = 학습자 · B = {p['who']}. 말투: {p['register']}. 장면: {p['scene']}.
{{name}} 은 학습자 이름 자리입니다(그대로 두세요). 당신은 몽골어 원어민 검수자입니다. **줄 번호를 붙여 지적하고, 고친 문장을 한 줄씩 제안**해 주세요. 항목마다 개수를 먼저 씁니다:
① 문법·철자 오류(격어미, 모음조화, 동사 어미, 키릴 철자, 다른 글자가 섞인 곳) — 개수·줄·이유·고친 문장.
② 몽골 사람이 실제로 이렇게 말하지 않는 줄(교과서체·번역투·어색한 어순·없는 낱말) — 개수·줄·이유·고친 문장.
③ 존대(та/чи)·호칭이 인물 관계에 맞지 않는 줄 — 개수·줄·이유.
④ 한국어 번역이 뜻·어감과 어긋나는 줄 — 개수·줄·이유.
⑤ 앞뒤 줄과 이어지지 않는 줄 — 개수·줄·이유.
없으면 "0개". 문제없는 줄은 언급하지 마세요. 답은 한국어로, 간결하게.

{body}''')
P
  r=$(GEMINI_AUTO=1 GEMINI_ANY=1 /usr/bin/python3 tools/gemini_send.py $TMP/m.txt $D/gemini_check/$id.md 2>&1 | tail -1)
  echo "$(date +%H:%M) $id $r" | tee -a $LOG
  case "$r" in BLOCKED*|LOGGEDOUT*) echo "멈춤" | tee -a $LOG; exit 3;; esac
  /bin/sleep 60
done
echo "끝 $(ls $D/gemini_check/*.md 2>/dev/null | wc -l)편" | tee -a $LOG
