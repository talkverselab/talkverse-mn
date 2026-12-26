# HANDOFF — talkverse-mn (몽골어유니버스) — 2026-12-14 필수 회화 빌드 63, Fable 재작성 대기(한도 12-19)

## 12-26 회화 그림을 대사 수에 맞춰 고르게 나눔 (빌드 없음, 다음 빌드부터)
- 두 줄에 한 컷 → 줄 i(0부터)·N줄·C장이면 컷 `i*C~/N+1`(`ArtService.cutNo`·`pickCut`, 시험 `scene_cut_test.dart`). 부르는 곳은 `SceneCut` 하나(회화 화면과 회화 목록 위 「오늘의 컷」). 낱말 카드 화면은 장면 컷을 쓰지 않음.
- 지금 장면 그림은 10편 모두 1장뿐이라 보이는 것은 그대로. **뒤쪽 컷을 그려 넣을 때는 한 편의 컷을 모두 함께 올릴 것** — 일부만 올리면 그 수로 나뉘어 그림과 대사가 어긋남.
- `sync_screen_test.dart` 가 바쁜 기계에서 가끔 실패하던 것: 받기가 시작될 때까지 기다리게 함.

## 12-26 WORDCHECK2 나머지(마~차) — lab 계정으로 옮긴 뒤 (빌드 없음, 서버 원고 rev 40)
- 마(칩 뜻 번역 빠짐)·바(「새 단어」 목록 — 이 앱 자료에는 없음)·아(짧은 뜻 자르기 — 앞서 고침): 고칠 것 없음.
- **사**: 회화 메모(💡)의 표현이 그 줄에 없던 17곳을 줄에 있는 말로 바꿈. 새 메모 12개는 20개 언어 번역을 `content_tr/<코드>/c16.json` 에 넣어 서버에 올림(원어민 검수 전). **대사를 고치면 메모도 볼 것.**
- **자**: 단어장·청크 검색이 고른 화면 언어의 뜻으로도 찾음(시험 `meaning_search_test.dart`). 다음 빌드부터.
- **차**: 메모·제목·뜻을 옮기지 않고 이어 붙이던 10곳(문장 카드·이야기·문법 테스트·말하기 연습·청크 검색)을 먼저 `tr()` 로 옮기게 함. 다음 빌드부터. 실제 화면은 안 봄.
- 때가 되면 할 일: ① 필수 회화 tv_01 8번 줄을 다음 제미나이 검수 묶음에 넣기(6~10번 줄과 함께) ② 낱말 그림(숨긴 14개·「중」 22개)은 uk 가 mn 전용 파일로 줌(12-29 무렵, PC 재개 뒤) ③ PC 재개 뒤 빌드 64 백업 ④ 빌드는 사용자가 말할 때만(맥에서 65부터).
- 커밋 안 된 다른 파일(ios·android 설정, data/review 등)은 전부터 있던 것 — 커밋도 되돌리기도 하지 말 것.

## 12-26 읽기 표기 규칙 둘 바꿈 · 회화 낱말 칩의 틀린 뜻 고침 (WORDCHECK2, 빌드 없음, 서버 원고 rev 39)
- **읽기(사용자 결정 「같은 규칙 모두 고치기」)**: 모음 사이 л = ㄹㄹ(олох 얼러흐 ↔ орох 어러흐), 끝 모음이 떨어진 н 과 нь = ㄴ받침(хана 한 ↔ хан 항, байна 벤, энэ 엔), шө = 셔(шөнө 션). 단어장 157개 + 회화·문법·문장·표현 1,389줄. 손으로 적혀 있던 필수 회화 10편의 읽기도 규칙대로 다시 만듦 — 읽기는 `scripts/normalize_pron.py` 로만 만들 것.
- **회화 칩 자료**: 모든 줄에 `lemmas`([[표면형, 기본형]])·`nolemmas`(이 문장에서는 단어장 뜻과 다른 말)를 넣음. 전에는 앱이 어미를 떼어 짐작해서 гарсан(나갔다) → 손, хөөх(우와) → 파란, Сараа → 달 로 나왔음. **대사를 고치면 칩 자료도 고칠 것** — `python3 tools/lemma_data.py` 가 어긋난 줄을 알려 주고 `--drop` 은 그 줄만 지움(앱이 짐작으로 대신함). `lemma_test.dart` 도 잡음.
- **칩 뜻의 번역**: 한국어를 「/」에서 먼저 자르고 번역을 찾아 128개 낱말(있다/이다 등)이 다른 화면 언어에서 한국어로 나왔음 → 코드는 먼저 옮기고 자름(`trWordShort`), 깔린 앱은 `tools/i18n/chip_keys.py` 가 잘린 열쇠를 words.json 에 넣어 고침. 단어장 뜻을 바꾸면 이 도구도 돌릴 것. `word_meaning_test.dart` = 모든 화면 언어에서 화면 글자 = 낱말 번역.
- 남은 것: зүгээр 의 「그냥」 뜻이 단어장에 없음.

## 12-26 이름이 든 회화 문장이 다른 화면 언어에서 영어로 나오던 것 고침 (빌드 없음, 서버 원고 rev 38)
- 「이제 {name}, 무대로 올라와!」 같은 26줄이 영어·한국어 말고 19개 화면 언어에서 영어로 나왔음 — 앱이 틀은 먼저 맞는 것을 쓰는데 영어 뜻풀이를 먼저 실어서.
- 코드(`ui_lang.dart`): 틀을 화면 문구 → 고른 언어 → 영어 차례로. 다음 빌드부터.
- 깔린 앱: `pack_ui.py` 가 이름 틀을 화면 문구 묶음 뒤에도 실음 → 빌드 64 코드로 시험해 19개 언어 모두 고른 언어로 나옴. **이름이 든 회화 줄의 번역을 바꾸면 `pack_content.py` 뿐 아니라 `pack_ui.py` + `script_publish.py --publish` 도 돌릴 것**(시험 `name_template_test.dart` 가 어긋남을 잡음).

## 12-26 회화 읽기 맞춤 · 낱말 뜻을 20개 화면 언어에서 확인 (빌드 없음 — 번역·원고는 서버에 올림)
- 회화·문법·왕초보 문장의 독음 475줄(ш 소리·외래어·юу)을 단어장 표기에 맞춤. 대사·턴 번호 그대로. 서버 원고 rev 37.
- 낱말 1,523개(단어장·주제 단어·글자 예시)의 뜻을 20개 언어에서 모두 읽어 457곳 고침. 원어민 검수는 받지 않음(특히 km·my·lo·kk).
- 낱말 전용 번역 = `data/i18n/content_tr/<코드>/words.json`. 묶음을 만들 때 마지막에 읽혀 다른 묶음의 같은 키를 이기고, 화면 문구와 글자가 같은 낱말(일·친구·회사)도 앱 `trWord` 가 이것을 먼저 본다. **화면 문구와 같은 키는 20개 언어에 모두 넣을 것** — 빠진 언어는 영어 뜻이 나온다.
- 한국어 뜻을 가른 낱말 7개(хэр·зүүдлэх·ялгаатай·хуваалцах·баталгаажуулах·эвгүй·эрсдэл)와 주제 단어 нүд 는 앱 안 파일이라 다음 빌드부터. 옛 키는 남겨 둠. 자료 번호는 4 그대로(아직 빌드에 안 나감).

## 12-26 단어장 뜻·읽기 고침 (빌드 없음 — 다음 빌드에, 뜻 번역은 서버에 올림)
- `mn_words.csv`: 뜻 9개(арьс·орчуулагч·хор·аянга·цаг·гэр + 다른 화면 언어에서 틀린 뜻으로 나오던 нүд·даавуу·буулгах), 읽기 55개(ш 소리 46·외래어 8·юу). version.json db 4.
- 뜻 번역은 한국어 뜻을 키로 찾는다 → **한국어 뜻이 같은 글자인데 다른 말이면(눈=눈/目) 괄호로 갈라야** 다른 언어에서 맞게 나온다.
- 독음 규칙(`scripts/normalize_pron.py`)에 ш+모음 = 샤·셔·쇼·슈·셰, 외래어 예외를 넣음. 회화·문법 독음도 같은 날 맞춤(위 항목).
- 안 고침(н 은 같은 날 일부 고침 — 위 WORDCHECK2 항목): 자음 앞 н 을 ㅇ 으로 적는 것(унших 옹시흐)·긴 모음 줄이기(өөрөө 으르)·в(цэврийн 쳅링)는 `db/notes/mn_ko_transcription.md` 의 앱 전체 규칙이라 단어장만 따로 바꾸지 않음. 거친 말은 1,500개를 다 봤고 뺄 것 없음.

## 12-26 자료를 새로 채워도 학습 기록이 남음 (빌드 없음 — 다음 빌드에)
- `seed_loader.dart`: 자료 번호(version.json 의 db)가 바뀌면 `user_progress` 를 (단계·편·턴 번호)로 기억했다가 새 턴 id 에 되붙임. 없어진 턴의 기록만 버림. 전체가 한 트랜잭션이라 중간에 꺼지면 되돌아감. db 번호는 3 그대로.
- 말하기 연습 통과 기록(`speak_best_<턴 id>`)도 같은 문제가 있어 키를 `speak_best_<단계>/<편>/<번호>` 로 바꿈. 옛 키는 켤 때 한 번 옮김.
- 낱말 외움(원문 글자)·동사 기록(기본형)·왕초보 문장(문장 id)·메모는 번호나 순위에 묶이지 않아 고칠 것 없음.
- 시험 `test/seed_progress_test.dart`. 실제 폰 확인 전.

## 12-25 그림 받기 전에 먼저 묻기 (빌드 전)
- 첫 실행(그림이 바뀐 때 포함) `SyncScreen` 이 개수·크기·와이파이 권장을 보이고 「지금 받기 / 나중에」를 묻는다. 누르기 전에는 받지 않고, 「나중에」·「그만 받고 앱 열기」·뒤로 가기는 받던 연결까지 끊는다. 같은 그림 버전으로는 다시 묻지 않음(`art_later_v1`).
- 이어 받기 = 프로필 → 설정 → 「그림 내려받기」. 목록을 못 받은 채 켰으면 여기서 다시 시도.
- 크기 안내를 실제에 맞춤: 낱말 그림 평균 18KB(서버 250장 재어 봄) → 약 32MB 로 나오던 것이 22MB 안팎.
- 새 문구 12개 × 20개 언어 번역은 앱과 서버 원고(rev 36)에 모두 넣음. 안 쓰게 된 문구 둘은 빌드 64 이하가 서버 묶음에서 찾으므로 `pack_ui.py` 의 `KEEP` 으로 남겨 둠.
- 시험 `test/sync_screen_test.dart`(가짜 서버). 실제 폰 화면은 확인 전.

## 12-25 켤 때 첫 화면을 바로 그림 (빌드 없음 — 다음 빌드에)
- 전: `embedInit` 이 낱말 넣기 + 서버 원고(15초까지) + 그림 목록(10초까지)을 차례로 기다린 뒤에야 첫 화면. 이제 기기 안 설정만 읽고 바로 `StartingScreen`(앱 이름 + 도는 표시)을 그리고, 셋은 `_startupWork` 가 함께 처리(NOTICES 12-25 20:45, ko 8c71c99 방식이라 통합 앱에서도 같음).
- 기다림: 서버 원고 3초(나머지는 뒤에서 받아 회화 목록·번역 묶음을 다시 읽음). 그림 목록은 첫 설치만 10초(내려받기 화면을 띄울지 정해야 함), 그림을 다 받은 적이 있으면 3초. 파일마다 새로 연결하던 것(원고·그림)은 한 연결로, 그림 목록 둘은 함께 받음.
- 번역 묶음(`UiLang._load0`)은 다 읽은 뒤 한꺼번에 바꿈 — 뒤에서 다시 읽는 동안 한국어가 비치거나, 그사이 고른 언어를 덮지 않게.
- 늦게 온 원고(공지 ⑤): 회화 홈·편 목록·커리큘럼·성과가 `DialogueService.updates`/`revision` 을 듣고 다시 그림. 접사 예문·왕초보 문장·지도는 판(rev)이 바뀌었으면 다음에 열 때 다시 읽음(`ScriptSync.cached`). 이미 열어 둔 편 화면은 그대로 두고 다시 열 때 새 원고.
- 서버 확인 건너뜀(공지 ⑥): `ScriptSync.init` 이 읽는 중이면 같은 것을 기다림.
- 시험 `app/test/startup_test.dart`: 서버가 끝내 답하지 않아도 통합 앱 방식 `embedInit()` 이 바로 끝나고 시작 화면 → 언어 고르기로 넘어감. 전체 79개 통과. 기기에서 걸리는 시간은 안 재 봄.

## 12-25 회화 음성 20편 확인 (tv_01~10 · l2_talk_01~10)
- 서버 목록 220편을 원고(rev 35)와 줄마다 비교: 20편은 다른 줄 0, 빠진 줄 0(남판·여판 모두). 이름 자리는 앱처럼 Алекс·Стелла 로 바꿔 비교해야 함 — `{name}` 그대로 비교하면 가짜 차이가 나온다.
- 성별: 20편 음성 526개의 소리 높이를 잼 — 여자 140Hz 이상, 남자 124Hz 이하, 인물표와 어긋난 것 0. 귀로 듣지는 않음.
- **재녹음 끝(커밋 ec90207, 문법 세션)**: 대사가 바뀐 67줄 29편 + 조연 성별이 반대이던 22편 = 51편을 통째로 다시 만듦. 그 뒤 회화 210편 전체(음성 4,310개)를 대조 — 원고와 다른 줄 0 · 빠진 줄 0 · 성별 어긋남 0(소리 높이: 여 139Hz 이상, 남 124Hz 이하). 귀로 듣지는 않음.
- 끝난 목록은 `READY/rerecord/done/mn.tsv`·`mn_voice.tsv`. 조연 80명 성별·나이 = `data/tts/cast.tsv`(녹음 도구가 읽음, 원본 `data/names/names.json`) — 새 조연을 넣으면 이 표에도 넣을 것, 없으면 도구가 멈춤.

## 12-25 빌드 64(안드로이드) · 2612251832(아이폰) — 둘 다 올림
- **빌드 64**(커밋 53fcc3f) Zealot https://apps.talkverse.uk/xBHY8/1528 . 서명 SHA-1 9cc4bc93… 그대로(올리기 도구가 확인), 앱 안 원고 = rev 34(서버는 35)·필수 회화 10편. 폰에서 열어 보는 확인은 안 함. PC 백업은 PC 재개 뒤.
- 담은 것: 필수 회화 Fable 판 10편 · 조연 이름을 화면 언어로 · 첫 실행 내려받기 화면을 기기 언어로 · 안드로이드 구독 바꾸기 고침(실제 스토어 결제로는 안 해 봄).
- **아이폰(TestFlight) 0.1.0 (2612251832)**: 같은 커밋 53fcc3f, 12-25 18:34 업로드 성공(Apple 처리·TestFlight 에 뜬 것은 확인 안 함). 심사 제출 안 함. PC 백업 안 함 — IPA 는 지웠으니 필요하면 다시 빌드.
- **필수 회화 1편 전화번호(rev 35)**: 사용자 결정 「끝자리를 말하지 않게」 — 8번 줄을 「...тавин зургаа... За, залгаж байна.」 로(Fable), 뜻·메모 20개 언어(묶음 c15, `tools/i18n/tr56_c15.py`) 함께 올림. 녹음 없던 줄이라 되돌릴 것 없음, `READY/rerecord/mn.tsv` 에 더함. **이 8번 줄은 제미나이 검수 전 → 다음 제미나이 검수 묶음에 넣을 것**(uk 12-25, 급하지 않음, 주고받기는 Opus 5.6; 앞뒤 6~10번 줄과 함께 보여 줄 것). 빌드 64 안의 원고는 옛 줄이고 앱이 서버 원고를 받으면 바뀜.
- 빌드 방법(맥): 커밋 안 된 남의 변경이 안 섞이게 `git worktree add --detach <임시 폴더> HEAD` → 서명 파일 둘(`app/android/key.properties`·`app/android/app/signing-key.jks`) 복사 → `flutter build apk --release --build-number=<번호>` → `bash tools/zealot_push.sh "<한 줄>"` → worktree 지우기(키 사본이 있음).
- 빌드 번호: CI 마지막 실행이 63 이라 다음 CI 도 64 가 됨 — 다음은 맥에서 65부터, CI 를 쓰려면 번호부터 맞출 것.
- 소리: 이 빌드에는 실시간 합성 키가 없어 서버 녹음이 없는 줄은 무음이 됨. 12-25 밤 회화 210편 모든 줄에 서버 녹음이 생김(기기 확인 안 함).
- 남은 것: 새 낱말 그림 10+22개(uk, 12-29 뒤) · 필수 회화 장면 그림 요청서 새로 쓰기(시킬 때).

## 12-25 문화 점검과 고침 — rev 34 (빌드 없음)
- **녹음**: 고친 줄 가운데 27편 59줄에 서버 녹음이 있었음(올리기 전에 확인 못 함). 앱은 녹음 글 ≠ 대사면 녹음을 안 쓰므로 어긋난 소리는 없고, 그 줄은 실시간 합성(빌드에 키가 있을 때) 또는 무음. 사용자가 「새 대사 그대로 두기」로 정함(12-25). 다시 녹음할 줄 67개(전부터 다르던 r1_survival_a2·r2_work_b1 의 8줄 포함) = `~/talkverse/READY/rerecord/mn.tsv`. **대사를 고쳐 올리기 전에는 `auth.talkverse.uk/art/mn/audio/manifest` 와 먼저 맞춰 볼 것.**
- 점검 목록 `~/talkverse/READY/culture/mn.md`(상 4·중 17·하 39, Opus 5.6, 몽골 사람 확인 없음). 사용자가 고르는 창에서 넷 다 추천안으로 정함.
- **문장 32편**: 바트를 「Бат ах аа」+та 로 통일(A 의 한국어 뜻도 존댓말, 「바트 아흐」) · 독수리 춤 벌칙 → 컵 설거지 · 늑대 벨소리 → 알람 · 개 이름 「밥」 → 「호리오」 · 독수리 축제에 카자흐 사람 이야기 · 머리카락 기념품·곰팡이=노인·결혼 재촉 농담 줄임(tv_08 한 편은 남김) · 사위·아들·миний хүү → 남녀 모두 쓰는 말.
- 고친 줄 표 `data/review/culture_fix_20261225.json`, 넣는 도구 `apply_culture_fix.py`, 제미나이 답 `culture_fix_gemini_1·2.txt`. 번역 = c14(163개, Opus 5.6). 되돌리기 = 커밋 6f916c4 의 `app/assets/data/dialogues`(rev 33 서버판).
- **낱말 그림 10장**: uk 가 mn 목록에서 가림(1,327장). 새 그림은 uk 가 12-29 뒤 mn 용 새 파일로. 「중」 그림 22개는 새로 그린 뒤 바꾸기로 정함(사용자 12-25) — uk 에 목록 보냄, 그때까지 지금 그림 그대로.
- 장면 그림 계획 `plans_1221/mn.json`(12-21)은 옛 이야기 기준 — 바뀐 네 편(r2_travel_b5·r1_travel_b6·r3_travel_b2·r1_life_b5)의 계획을 새 이야기에 맞춤, r3_travel_b3 은 그대로 맞음.
- 안드로이드 구독 바꾸기 고침(커밋 914fc1c) — 다음 빌드에.

## 12-25 회화 조연 이름 — rev 33 (빌드 없음)
- 사용자 지시(NOTICES 12-25): 역할로만 적힌 조연 이름표 77편 87곳에 이름(80개). 대사·장면 글·호칭은 그대로. 표와 옛 역할 = `data/names/names.json`, 넣는 도구 `data/names/apply_names.py`(다시 돌려도 됨).
- 성별·나이는 서버 그림 4편을 눈으로 보고, 나머지는 그림 계획(cast)에 맞춤. 사라 아버지 도르지·어머니 오윤은 tv_06 과 같음, 할머니 둘마·이모 게렐마. 외국인 관광객 둘은 나라가 안 정해져 린다·데이비드, 알타이 독수리 사냥꾼은 카자흐 이름 세릭.
- 이름은 뜻풀이 묶음 c13(20개 언어, Opus 5.6)으로 옮겨짐. 되돌리기: 커밋 7553e78 의 `app/assets/data/dialogues` = rev 32 서버판.
- 앱 코드(다음 일괄 빌드): `Dialogue.speakerName` 이 이름을 화면 언어로 옮긴 뒤 돌려줌 — 지금 깔린 앱은 이름표는 옮겨 나오지만 첫 글자 동그라미와 카드의 「이름 · 번호」는 한글로 남음.

## 12-25 필수 회화 tv_01~10 Fable 판을 서버에 올림 — rev 32 (빌드 없음)
- 원고 Fable → 제미나이 검수(M6 9226 `READY/gemini_turn.py`, 프롬프트·받아들임 판단 Opus 5.6) → 12줄 안팎 고침 → 20개 언어 번역(Opus 5.6, `tools/i18n/tr56_c12.py`) → 서버. 01~05 바꿈, 06~10 새로. 사용자 승인 12-25(uk 창 「응」 두 번).
- **되돌리기**: 옛 판(rev 31) 사본 `data/newdlg/TV/server_backup_rev31/` → 앱 자산에 되돌려 놓고(06~10 은 지우고) `script_publish.py --publish`.
- 검수 답 `data/newdlg/TV/gemini_review_20261225_1·2.txt`, 고친 줄과 안 받은 까닭 `gemini_fix_20261225.json`. 원어민 사람 확인은 없음.
- 화자 이름표: 앱 이름표에 없는 도르지·할머니·호쇼르 아주머니는 「사라 아버지」·「할머니」·「상인」으로(이미 번역된 말). `why`·`review`·`by` 는 서버판에서 뺌(원본 `data/newdlg/TV` 에만).
- 남은 것: 그림(옛 요청서는 못 씀, 10편 기준으로 새로)·음성(새 대사 녹음 0줄)·화면에서 눈으로 확인(다음 일괄 빌드 때).

## 12-25 남은 번역 — vi 뱃지 2개 끝(rev 31), 필수 회화 10편은 검수 전이라 보류
- 사용자 12-25: 남은 번역을 Opus 5.6 으로 지금(NOTICES 12-25). 남은 것 = 필수 회화 Fable 판 tv_01~10 300문장×20개 언어(묶음 `data/i18n/content_chunks/c12.json`, 지침 `data/i18n/TRANSLATE_CONTENT_BRIEF.md`, 검사 `assemble_content.py <코드> c12`) + vi 화면 문구 「필수」「토크버스 필수 회화」(tr/vi.json 에 없음). 그 밖의 화면 문구·뜻풀이는 빠진 것 없음(이름·정규식 12개, ★ 빈 값 59~61개는 일부러).
- Agent 의 model "opus" 가 claude-opus-5-5 로 떠서 번역 0건, uk 에 알림(다른 모델로 대신하지 않음). 5.6 방법이 정해지면 언어 5개씩 차례로.
- 12-25 uk 덧붙임: 5.6 은 `CLAUDE_CONFIG_DIR=$HOME/.claude-debug ~/.local/bin/claude -p --model claude-opus-5-6 --output-format json < 프롬프트 > 결과` 로 돌림(결과 modelUsage 확인). vi 「필수」=Cần thiết · 「토크버스 필수 회화」=Hội thoại thiết yếu Talkverse → 서버 화면 문구 rev 31(672da1b). 필수 회화 Fable 판 10편은 검수 전 밑글이라 덧붙임 2 ③ 대로 번역 보류(c12 묶음은 준비돼 있음).
- 지금 앱·서버의 Opus 판 5편 124문장은 Fable 판으로 바뀔 것이라 따로 옮기지 않기로 함.

## 12-21 필수 회화 tv_01~10 Fable 판 (원고만 — 서버·빌드·번역·음성·그림 없음)
- `data/newdlg/TV/tv_01~10.json` 전부 Fable 하위 에이전트가 씀(01~05 는 Opus 판을 다시 씀, 06~10 새로: 이름(아버지 이름+-ийн)·호칭(ах/эгч/та)·나이와 띠·격 어미·시제). 견줌 메모 `data/newdlg/TV/NOTES.md`.
- **앱 자산(`app/assets/data/dialogues/R1/*/tv_0*.json`)과 서버 원고 rev 30 은 아직 Opus 판 5편 그대로** — 사용자가 말하면 그때 앱 파일 바꿈·`script_publish.py --publish`·그림 요청서(`READY/mn_tv_scene_request_20261214.md` 는 옛 판 기준, 다시 써야 함).
- 아티팩트 「몽골어 필수 회화」 https://claude.ai/artifact/LdUf1UR4jH9rRcrYA5JTcj (만드는 법 `tools/tv_artifact.py <out.html>` → 같은 slug 9ef57415… 로 다시 올림).
- 제미나이 검수 못 함(mn 크롬 프로필 없음). 원어민 확인이 필요한 줄·투그릭 값은 Fable 보고에 있음: мянга 뺀 값 말투(tv_04), банкнаас/банкаас(tv_09), 띠 궁합 말(tv_08), rd 의 ө 표기.
- 12-21 회화 장면 그림 계획 115편은 `~/talkverse/grammar-anim/anim/conv_new/plans_1221/mn.json` 에 냄(그림이 오면 uk 가 대사 대조 검수를 부탁).
- 규칙 바뀜(12-21): 하위 에이전트는 전부 Fable · 빌드는 사용자가 「빌드」라고 할 때만.

## 12-14 토크버스 필수 회화(uk TV_ESSENTIAL_ROLLOUT_20261214) — ⏸ Fable 재작성 대기, 다시 열면 여기부터
- **빌드 63**(커밋 dd59bef) Zealot https://apps.talkverse.uk/xBHY8/1449 , PC `mn_app-b63.apk`. iOS 안 올림.
- 앱: `Dialogue.series`(편 파일 `series`) → 회화 첫 화면 맨 위 `_EssentialRow`(「⭐ 토크버스 필수 회화」, 줄마다 「★ 필수」), 주제 줄에서는 뺌(`DialogueService.list`·`islandsOf`·`essentials`). 편 id 를 코드에 두지 않음 — 서버 원고에서 series 를 붙이고 떼면 된다(`test/essential_series_test.dart`). 뱃지 두 문구는 vi 묶음에서 복사(vi 화면은 vi 묶음에 없어 한국어로 남음).
- 원고: Opus(이 세션)가 쓴 5편 `data/newdlg/TV/tv_01~05.json` = 앱 `assets/data/dialogues/R1/<주제>/tv_0N.json`(숫자 「번호 좀 주세요」·시간 「5분만!」·요일 「언제 시간 돼요?」·돈 「깎아 주세요」·큰 숫자 「167년 뒤에 봬요」), 서버 원고 rev 30 에 올라가 있음. 검토 = Opus 하위 에이전트 1회(제미나이는 mn 전용 프로필 `~/chrome-grok-mn` 이 M4 에 없어 못 함 — 사용자 로그인 필요).
- **사용자 12-14 지시: 필수 회화 원고는 Fable 하위 에이전트가 쓴다, Opus 로 쓴 것은 다시** → Fable 에이전트가 한도(429, 12-19 13:00 KST 풀림)로 바로 멈춤, 쓴 것 0. Opus 로 대신 쓰지 않음, uk 에 「Fable 호출 실패」 알림 → **uk 답(12-14 12:00 NOTICES): Opus 판 5편은 서버에 그대로 둠(숨기지 않음), 12-19 13:00 뒤 같은 Fable 에이전트를 이어 돌려(SendMessage) 다시 쓰고 서버 원고만 올림, Opus 기준 그림 요청서는 그때까지 보내지 않음.** 다시: Agent model fable 로 5편(브리프는 이 세션 기록의 Fable 프롬프트와 같게, 산출 scratchpad → 검토(Opus) → 앱·`data/newdlg/TV` 교체 → `tools/script_publish.py --publish`(빌드 불필요) → 그림 요청서 새로(첫 줄 「Fable 작성 원고」) → uk 「mn 필수 회화 Fable 재작성 끝」).
- 그림 요청서 `~/talkverse/READY/mn_tv_scene_request_20261214.md` 는 Opus 원고 기준이라 첫 줄에 「보류」 표시 — uk 에 아직 안 알림.
- 번역: 5편 제목·장면·뜻 20개 언어 **번역 남음**(사용자 12-14 번역 정지) — 영어 화면에서는 필수 줄 제목이 비어 보임(컷 `~/talkverse/READY/shots/mn/essential_20261214/01_essential_row_en.png`), 한국어 화면은 정상.
- 컷 찍기: `integration_test/essential_shot_test.dart` + `test_driver/shots_driver.dart`(SHOT_OUT).

## 12-13 외부 앱 리뷰 고침 + L0 동네 지도 (uk RELAY_from_uk_20261213, 사용자 지시) 
- **최종 빌드 62**(커밋 dd36d53) Zealot https://apps.talkverse.uk/xBHY8/1412 , PC `mn_app-b62.apk`. 서명 SHA-1 9cc4bc93… 그대로. iOS 업로드 안 함(지시). 60(4980167) = 지도 그림 바뀌기 전, 61(2cba159) = 핀 이름표 겹침 고치기 전.
- **고친 것(리뷰 3·4·5장 mn high·mid)**: 구매 시작 오류 처리 · 복원 20초 제한·오류 · 안드로이드 구독 바꾸기(ChangeSubscriptionParam, `in_app_purchase_android`) · 기한 지난 복원 구독 안 셈 · 영수증 400 밖 응답은 다시 보냄 · 종합 이용권 저장 칸 합침(긴 쪽) · 결제 창 닫기(X)·상품 없는 묶음 숨김 · 해지 안내 문구(ko 와 같음) · 환불 줄 「스토어 정책」 · 「심사용 데모 계정 로그인」 · `usage_log.dart` 공용 원본 + 로그아웃·탈퇴 때 `UsageLog.clear()` · 로그인·탈퇴 요청 15초 · 탈퇴 창 「스토어 구독은 따로 해지」 · 시작 원고 확인 10초+try · 뒤로 갈 때 소리·음성 인식 멈춤 · 두 화면 기기 여백(`avoidDisplayFeatures`, ko 판) · 음성 인식 실패 기억 안 함 · iOS 등 몽골어 인식 없는 기기는 말하기 화면이 미리 알림(A10 — iOS 음성 인식 목록에 몽골어 없음) · 소리 없는 낱말 누르면 알림 띠 · 안드로이드: REQUEST_INSTALL_PACKAGES·FileProvider·자체 업데이트 코드 뺌, RECORD_AUDIO + RecognitionService queries, Gradle 9.3.1·AGP 9.1.1·Kotlin 2.4.0(ko d4d621a 와 같음), CI Flutter 3.50.1 · 아이콘 원본(`assets/icon`)을 지금 아이콘으로 · `docs/store/review_notes.md` 몽골어앱판 새로(데모 계정 주소 뺌) · `data_safety.md` 이용 기록·마이크 반영 · `ios/Runner/PrivacyInfo.xcprivacy` 새로.
- **해당 없음 2**: 홈 연속 학습 칩(`streakShown` 은 어제·오늘만 셈, 늘 1 아님) · 뒤로 가기 별도 처리(창 구조라 기본 뒤로 가기로 안전히 닫힘).
- **남김 6**: 구독 기한 서버 확인(서버 구조) · 키 없을 때 디버그 키 서명(새 키 금지) · 내려받기 자동 시작(사용자 11-04 설계) · Azure 키 앱 안(서버 합성으로 바꿔야) · 앱 ID kr.mlab.mn(출시 전 결정) · 빠진 낱말 음성 미리 만들기(새 음성).
- ⚠ PrivacyInfo.xcprivacy 는 파일만 넣었다 — `project.pbxproj` 가 이전부터 커밋 안 된 상태라 Runner 리소스 등록은 안 함(iOS 낼 때 Xcode 에서 추가하거나 uk 통합 빌드에서).
- **L0 동네 지도**: `lib/widgets/l0_map.dart`(ko 본보기, 핀 44 이상·이름표 두 줄) · 그림 `assets/images/map/l0_town.jpg`(서버 art/map/mn, 12-13 학교 깃발 지운 새 판) · 장소 `assets/data/map_places.json`(ko ix·iy 그대로, 편의점→상점·지하철역→지하도) · 묶음 `assets/data/sentences/mn_l0_bundles.json` 17개(12문장×16+8, 200문장 한 번씩). 하루 20문장 차례는 그대로 두고 지도 핀 → 장소 묶음 시트 → 묶음 문장(`L0SetScreen`). 끝낸 묶음 = 묶음 문장 전부 「말할 수 있음」(옛 기록 그대로 이어짐). 열람 기록 `l0/set_<id>`(`tools/usage_catalog.py` 반영, 화면 251개 — uk 에 알릴 것). 장소 이름·묶음 제목은 `extract_ui.py` 가 앱 안 번역 묶음에 넣음, 새 문구 20개 언어(km·lo·my·kk·uz 원어민 확인 없음).
- 확인 컷 `~/talkverse/READY/shots/mn/l0_map_20261213/` 4장(ko·en 지도·장소 시트, 빌드 62 코드). 첫 컷에서 「우리 집」이 학교 핀에 가리고 「Underpass」가 끊겨 동그라미를 줄이고 이름표 한 줄로 고침. 시뮬레이터는 임시 MN-iPhone 을 만들어 찍고 지움.
- ⚠ Flutter 3.50 의 `flutter drive` 는 기기 print 를 넘기지 않아 `tools/pane_shots.py`(SHOT: 줄 방식)가 컷을 못 찍는다 → `binding.takeScreenshot` + `test_driver/shots_driver.dart`(SHOT_OUT 폴더)로 찍는다(`integration_test/l0_map_shot_test.dart` 본보기). 옛 `review_shots_test`·`en_check_test` 는 아직 옛 방식.

## 지금 상태(12-10)
- **최종 빌드 59**(커밋 c94df67) Zealot https://apps.talkverse.uk/xBHY8/1321 , PC `mn_app-b59.apk`. 서명 SHA-1 9cc4bc93… 그대로.
- **서버 원고 rev 29**(`app/assets/data/script_rev.json`). 뜻풀이 20개 언어 `script/mn/i18n_content/<코드>.json`(영어는 12-10 「Hold her arms like this.」 반영본).
- **화면 리뷰 uk 통과**(12-09). 최종 컷 47장·README `~/talkverse/READY/shots/mn/`, uk 판정 `REVIEW.md`·`~/talkverse/READY/mn.md`. 공통 수정 8가지 mn 줄 `~/talkverse/READY/_common_fixes.md` 채움.
- 12-10 마지막 반영: 몽골어 줄 학습자 이름 「Алекс」·한국어 뜻 「알렉스」(`LearnerPrefs.tlName/displayName`), 말한 사람 꼬리표 화면 언어 글자(`DialogueService._names`), 「8 turns」, 술잔 이모지 한 편 🍻→😏.
- 12-10 닫기 전 재점검(uk): ① 번역 — 화면 문구 811개 중 일부러 비운 60개(정규식·접사 조각·개발 로그) 밖은 20개 언어 모두 있음, 틀 「{0}단계」 20개 언어 있음, 뜻풀이 6,252문장(회화·문법·언어감각·글자·커리큘럼·L0·낱말·여행) 20개 언어 빠짐 0, 영어로만 있는 설명 칸 없음 ② 로그인 동의 문구·약관·방침 20개 언어 있음 / 이용권 창 열 때 상품 받기·10초 제한(ceaaac4) / 아래 탭 이름 tr 직접 / 화면 언어 바꾼 뒤 내려받기 화면 다시 안 뜸(`SyncScreen.passed`, ceaaac4) / 홈 타일 제목 FittedBox 한 줄 / 언어감각 S1~S10 ③ 한글 독음(`KoReadingText`·대사 rd 줄)은 번역을 거치지 않음(ceaaac4).
- 12-10 사용자 결정(uk 전달, 「한국배경회화 몽골배경으로 하고 검수는 패스하고 올려」): ① `r1_survival_a2` 제목 「기사님도 처음이에요」 — 학습자 「외국에서 왔어요」, 기사는 호브드에서 갓 온 사람(4~7턴) ② `r2_work_b1` 울란바토르 무역 회사·영어 조금·외국 손님·보즈(3·4·7·9턴). 턴 수·문법 요점 그대로, 바뀐 8줄은 녹음과 글이 달라 기기 음성으로 나오고 `~/talkverse/train/moss_pending/mn.tsv` 에 16줄(남·여, changed) 넣음. 뜻풀이 18개 20개 언어(`content_chunks/c11.json`). ③ 새 L2 1~10편은 검수 건너뛰고 지금 원고 그대로 — 빌드 47부터 앱·서버에 이미 들어 있어 바꾼 것 없음. ④ 남은 한국 언급: `r1_culture_a5`(울란바토르 카페의 한국 드라마 팬 — 배경은 몽골), 옛 `L1.json` 민(한국인 학습자, 배경은 몽골 게스트하우스), 문법 `lesson1·2`·`sense_course` 예문 — 회화 배경이 아니라 그대로 둠.
- 12-10 영어 화면 네 곳(uk EN_SCREEN_CHECK): `integration_test/en_check_test.dart`(컷마다 남은 한글을 HANGUL: 로 찍음) 1차 13컷 한글 0. 고친 것 — 언어감각 묶음·회차 제목 tr, 말한 사람 이름 로마자(`_whoLatin`), 참고 줄 tr, 영상 아래 「The video is in Korean」, Session/Reference 칸 넓힘 / 접사·동사 한국어 조사 알약은 한국어 화면에서만, 바람 접사 이름 `접사@바람`(Desiderative) / 커리큘럼 「N단계」→「Stage N」, trf 영어 1 episode 단수, 커리큘럼 영어 문구 level→stage / 글자 시트: 한국어 화면이 아니면 「🔊 소리 비교」+설명만, 예시 뜻 trWord / 영어 뜻 「노민」이 「Will you eat khuushuur?」로 어긋난 것 바로잡음 / `pack_content.py` 는 화면 문구 표에 그 언어 번역이 있을 때만 뜻풀이를 뺌. **남은 것(사용자 지시 18:50 토큰 절약으로 멈춤)**: 고친 뒤 다시 찍기 안 함(빌드 59에서 확인 필요), 글자 설명(korDiff)·언어감각 각주는 한국어와 비교하는 내용 그대로(내용 결정은 사용자), 한국어 화면의 커리큘럼 「레벨」/「단계」 섞임.
- **커밋 안 된 것**: 이번 일 전부터 바뀌어 있던 파일만(android·ios 설정, `.metadata`, `CLAUDE_UPDATES.md`, `analysis_options.yaml`, `audio/manifest.json`, `data/review/gemini/`, `scripts/_top262.txt`) + 번역 중간 파일(`data/i18n/content_work/`·`review/` — 최종본은 커밋됨). 지우거나 커밋하려면 사용자 확인.
- **남은 작은 것**: ① 진행률 페이지(아티팩트 53rdcKrk…)는 다른 계정(jhaha) 것이라 이 계정에서 다시 게시 못 함 — 원본 `tools/freq/cliff_artifact_mn.py`·`data/freq/artifact/index.html` 은 빌드 53 상태로 고쳐 커밋됨, 게시된 판은 「빌드 47」 ② (12-10 끝남) ③ 새 L2 1~10편 음성은 기기 TTS(검수는 사용자 결정으로 건너뜀) ④ 안 쓰는 `app/assets/data/dialogues/_meta.json`(다른 언어 틀) 지울지 ⑤ 사용자가 직접 넣은 이름(라틴 글자)은 몽골어 줄에도 라틴 글자 그대로 — 몽골어 글자로 옮기기는 안 함.
- **다시 열면 할 일**: `~/talkverse/CHANGES.md`·`NOTICES.md` 에서 12-10 이후 공지 중 mn 에 해당하는 것 확인 → 고치면 커밋(skip ci 아니면 빌드 자동) → Zealot·PC 백업·`BUILD_DONE.tsv`. 화면 찍기는 `wait_turn.sh mn` → 찍기 → 시뮬레이터 끄기 → `wait_turn.sh mn done` 을 한 명령으로(25분 제한, `app/integration_test/review_shots_test.dart` + `app/tools/pane_shots.py`, 찍기 전 앱 지우기).

---

> 공통 지침 `~/talkverse/LANG_APP_REPLICATE_PROMPT.md`. 회화 밖 콘텐츠(단어·문법 설명 등) 새로 쓰기는 사용자 지시가 있을 때만. 회화는 2026-11-07 해제.



## 2026-12-03 — 베트남어 일주일 체크리스트 점검 (`~/talkverse/vi/docs/WEEK_CHECKLIST_20261203.md`, vi 창 사용자 지시) — 점검만, 아직 안 고침
**1장 서버로 갱신되는 것**
- 있음: 1-1 회화 원고(`script_sync.dart`·`script_publish.py`) · 1-2 언어감각 과정 · 1-3 중 문법 강의·L0 문장 · 1-6 커리큘럼(앱 rev 4, 서버 3 — 올리기는 uk) · 1-7 회화 음성 목록 · 1-9 그림 목록 · 1-10 환불 기준(`usage.dart` 가 `rule.none_from` 읽음).
- **없음**: 1-3 의 절벽 단어(`freq/mn_words.csv` 를 앱 안 파일에서 DB 로 넣음)·여행 낱말(`vocab/*.json`)·동사 표(`grammar/verbs_core.json`) — 서버 원고 대상이 아니고 화면도 앱 안 파일만 읽는다 · 1-4 OPI 실전연습(메뉴 자체가 없음) · 1-5 회화 주제 묶음 표(`DialogueService.islands` 가 코드에 박혀 있음) · 1-8 언어감각 영상(영상 재생 부품이 없어 「영상 준비 중」 칸만, 몽골어 영상도 아직 없음) · 1-9 의 `scene_temp` 표시.
**2장 화면** — 없음: 2-2 L0A·L0B 구분 없애기(`core/cliff.dart` 가 아직 L0A·L0B·L1·L2·L3) · 2-4 회화 앞 「새 단어」 · 2-5 「문법 한 장」 · 2-6 「누적 단어 포함」 · 2-7 문장 말하기 건너뛰기 단추 · 2-12 OPI 메뉴 · 2-13 부록 · 2-9 무료 범위(L0 전부·L1 절반·나머지 다섯 편씩 — 지금은 서버 단계의 free 값). 있음(같은지는 안 견줌): 2-3 L0 과정(`l0_course_screen.dart`, 지도 핀은 없음) · 2-8 달성(`achievement_service.dart`·`progress_screen.dart`) · 2-10 결제 화면 환불 문구 · 2-11 열람 기록 v2 · 2-14 글자 화면(`alphabet_screen.dart`, 조음도 없음).
**3장 내용** — 3-1 **한국 사람임이 드러나는 곳이 남아 있음**: 회화 `r1_survival_a2`(「한국에서 왔어요」·수원 5년)·`r2_work_b1`(한국 회사·서울·김치)·`r1_culture_a5`, 옛 `dialogues/L1.json`, 문법 `lesson1·2.json`, `sense_course.json` — 몽골어 본문에 Солонгос·Сөүл 18곳. 두 회화는 장면 자체가 한국 사람 전제라 고치면 다시 쓰기·음성 다시 만들기. 3-2 언어교류앱 ✓ · 3-3 술·클럽 장면 없음(낱말 훑기) · 3-8·3-9 새 회화 방식·커버률 ✓(진행 중) · 3-4~3-7 은 안 봄.
사용자에게 물은 것(12-03 알림): OPI 를 넣을지 · L0A·L0B 합치기 · 무료 범위 · 한국 전제 회화 두 편 처리 · 큰 화면(새 단어·문법 한 장·부록) 차례.

## 2026-12-03 — 새 L2 30편: Claude 밑글 → Gemma 바꿔 말하기 → Claude 검토 → Gemini 검수 (uk 공지 5821c62c·0428ae1a·3f9a82f5)
- **이어서 할 일**: uk 의 「젬마 시작」을 기다린다(Gemma 줄 서기 — 베트남어 다음이 소수언어, 서로 한 편씩). 받으면 `python3 tools/gemma_para_l2_mn.py l2_talk_16 … l2_talk_30`(16편은 12줄 중 4줄만 와서 실패, 다시 보냄) → 다 받으면 uk 에 「젬마 끝」. 그 뒤 줄 고르기 → Gemini 검수 → 확정 → 커버률 → 진행률 아티팩트 → uk 에 한 줄(편 수·젬마 통과/버림·제미나이 지적 수·저장 위치, 구간별 커버률·아티팩트 주소).
- **저장 위치**(`data/newtalk/l2/`): `plan.json`·`brief/`(뼈대 30장면, `tools/newtalk_plan_l2_mn.py`) · `gemini_out/`(새 프롬프트로 Gemini 가 쓴 1~10편 — 쓸지는 사용자 결정, 지우지 않음) · `draft/`(Claude 밑글 11~30편, `_src.txt` 가 원본) · `gemma/`(줄마다 변형 2개 JSON) · `pick/_src.txt`(줄마다 고른 문장과 출처 G·S·C·D) → `picked/`(`tools/newtalk_build_l2_mn.py`) · `gemini_check/`(Gemini 지적, `GEMINI_CDP_PORT=9235 zsh tools/gemini_check_l2_mn.sh <id>…`) · `final/`(확정본, `tools/newtalk_final_l2_mn.py` 의 FIX 표에 받아들인 지적을 적는다).
- **지금까지**: 11~15편 확정(60줄 = 젬마 그대로 40·밑글과 같은 문장 4·젬마를 Claude 가 고침 16·밑글 0, Gemini 지적 20개 중 15개 반영). 16~30편은 밑글만.
- 규칙: 버릴 변형도 뜻·문법이 멀쩡하면 Claude 가 고쳐 확정하고 Gemma 에 다시 보내지 않는다. 구간 낱말이 남은 변형을 고른다. **저장소 커밋까지만 — 앱·서버·리뷰 페이지·음성에는 넣지 않는다.**
- **커버률**: `python3 tools/freq/talk_coverage_mn.py [--missing L1]` → `data/freq/talk_coverage_mn.json`. 12-03 값(앱 회화 170편 + 새 L2 30편): L0 26/26 · L1 199/225(88%) · L2 352/744(47%) · L3 244/1,114(21%). 구간 낱말은 기본형만(접사 토큰 뺌). L1 에서 빠진 낱말은 자막 말뭉치의 호칭·욕설·시사 낱말이 많다 — 사용자 12-02 「자연스러움이 더 중요해」에 따라 억지로 넣지 않는다.
- 리뷰 페이지 아티팩트에는 내린 옛 L2 30편이 아직 올라 있다(사용자에게 알림, 비울지는 미정).

## 운영 사실 (2026-12-03 `app/CLAUDE.md` 를 지우며 옮김 — 사용자 mn 창 「지워」. 기준은 VI_STANDARD·NOTICES·이 파일)
- **Zealot 앱 이름: 「몽골어유니버스」**(바꾸면 Zealot 에 다른 앱이 새로 생긴다). 설치 페이지 https://apps.talkverse.uk/xBHY8 .
- **번들 ID**: Android `kr.mlab.mn` · iOS `com.talkverse.mongolianUniverse`. 저장소 `talkverselab/talkverse-mn`(공개 — 앱이 토큰 없이 APK 를 받는다).
- **서명 키 — 새로 만들지 않는다**(키가 바뀌면 폰에서 앱을 지워야 하고 학습 기록이 사라진다). 인증서 SHA-1 `9cc4bc932638be43a3982df20b71c4750288476b`. M6 의 `app/android/app/signing-key.jks` · `app/android/key.properties`(커밋하지 않음). Doppler `keys/prd` 이름은 `SIGNKEY_TALKVERSE_TR_ANDROID_APP_SIGNING_KEY_JKS` · `SIGNKEY_TALKVERSE_VI_ANDROID_KEY_PROPERTIES`(여러 언어 앱이 같은 키, 대응표 `SIGNKEY_INDEX`). CI 는 저장소 시크릿 `ANDROID_DEBUG_KEYSTORE_BASE64` 로 같은 키를 복원한다 — `release.yml` 의 키 복원 단계를 지우거나 release 서명을 debug 로 되돌리지 않는다. **M6 의 `~/.android/debug.keystore` 는 다른 키**라 서명에 쓰지 않는다.
- **빌드·배포**: `master` 푸시 → GitHub Actions 「Release APK」(`.github/workflows/release.yml`, 빌드 번호 = 실행 번호, `**.md`·`ios/**`·`docs/**`·`tools/**` 만 바뀐 푸시와 `[skip ci]` 는 건너뜀 — 그럴 때는 `gh workflow run release.yml --ref master`) → `gh release download latest -R talkverselab/talkverse-mn -p app-latest.apk -p latest.json` → `apksigner verify --print-certs app-latest.apk` 로 위 SHA-1 확인 → `~/bin/zealot-upload app-latest.apk "몽골어유니버스" -c "<변경 한 줄>"` → `scp` 로 `pc:D:/OneDrive/app project/mn_app/` 백업 → 맥의 APK 삭제. 맥에서 직접 빌드하면 `--build-number` 를 CI 실행 번호보다 크게 준다.
- **서버 원고 올리기**: 편 JSON 고침 → `python3 tools/check_dialogues.py --fix-rd <파일>` → 음성 `doppler run -p keys -c prd --no-check-version -- python3 tools/tts/azure_pack.py <편 id…> --upload` → `python3 tools/script_publish.py --publish`(`app/assets/data/script_rev.json` 의 rev 가 오른다) → `python3 tools/usage_catalog.py`.
- **폰에 케이블로 설치할 때**는 기본 프로필만: `adb install --user 0 -r <apk>`(프로필을 안 주면 듀얼 메신저 프로필에도 깔려 아이콘이 둘이 된다).
- 코드에서 지킬 것: 화면 문구는 `tr('한국어')`/`trf()` 로 감싸고 `app/lib/core/l10n_dict.dart` 세 사전에 한 줄씩 · 플랫폼 판단은 `app/lib/core/platform.dart` 의 `isIOS`/`isAndroid` 만 · 화면 아래 고정 버튼은 `bottomInset(context)` 를 더함 · `ios/Runner/Info.plist` 의 마이크·음성 인식 문구는 지우지 않음.
- 공개 저장소: 말뭉치·자막 제공처, 책 이름·쪽수, 작품 제목을 코드·자산·문서·파일명·화면 어디에도 남기지 않고, 저작권 있는 원문을 넣지 않는다.

## 2026-12-03 — 회화 프롬프트를 따라 말하기(섀도잉) 기준으로 새로 씀
- 사용자 지시(전자책 세션이 전달): 옛 회화 프롬프트는 지우고, 섀도잉 교재의 구성·방식을 기준으로 처음부터 새로 쓴다. 교재 본문은 저장소·앱에 싣지 않는다(소장 전자책, 판독본은 PC 에만).
- **새 규칙 = `tools/prompts/write_shadow_mn.md` 하나**(L1·L2·L3 공용, 구간별 길이 표). 지운 것: `dialogue_mn.md`·`write_grok_l1_mn.md`·`write_l2_mn.md`. 아래 옛 항목에 이 세 이름이 나오면 지금은 없는 파일이다. 검수 쪽(`review_gemini_mn.md`·`fix_grok_mn.md`·`rewrite_grok_mn.md`)은 그대로.
- 달라진 점: ① 소리로 따라 말하는 대본(마주 보거나 전화, 메신저 글투 없음) ② 한 편 = 한 장면·한 사정, 반전 지시 없음 ③ 「낱말 풀 N개 이상」 대신 **핵심 표현**(통째로 쓰는 덩어리) L1 3·L2 5·L3 6~7개 — 낱말 풀은 참고만 ④ L3 은 13줄 안팎·한 줄 14낱말 이하 ⑤ 답에 `제목:`·`핵심:`·`받아쓰기:` 줄이 붙는다.
- 구간별 줄 수·길이·핵심 표현 개수는 Claude 가 교재 한 편의 모양(두 사람·13줄 안팎·핵심 표현 6~7개·묶음 끝 받아쓰기 10문장)을 L3 에 맞추고 L1·L2 는 줄여 정한 값이다 — 사용자 확인 전.
- **아직 안 한 것**: 쓰기 스크립트 두 개는 새 규칙 파일을 읽게만 바꿨다. 뼈대(brief)에는 옛 「반전 줄」 칸이 남아 있고, 답 읽는 도구(`newtalk_fix_*`·`newtalk_import_*`)는 `제목:`·`핵심:`·`받아쓰기:` 줄을 아직 모른다 — L3 을 쓸 때 뼈대에서 반전 칸을 빼고 읽는 쪽을 맞춘다. 이미 리뷰를 마친 L1 20편과 리뷰 중인 L2 30편은 다시 쓰지 않았다(다시 쓸지는 사용자 결정). 앱의 5단계 훈련 화면·받아쓰기는 지시 받은 바 없음.

## 2026-12-03 — 출시국 43개국 (uk 공지, 사용자 12-02 확정)
- **출시국 43개국 — `~/talkverse/LAUNCH_COUNTRIES.md`**. 첫 출시는 한국 1개국, 중국 본토 제외, 스토어 등록 때 이 43개국만, 인도는 현지 가격.
- 몽골어에 걸리는 점: 몽골은 「중앙아시아·몽골」 묶음(우즈베키스탄·카자흐스탄·몽골)에 들어 있다. 이 앱은 설명이 한국어라 지금 열 수 있는 나라는 한국뿐이고, 나머지 묶음은 그 나라에서 통하는 설명 언어판이 생길 때 연다. 스토어 설명문·등록 문서에 나라를 적을 때는 이 목록대로.

## 2026-12-01 — 절벽 구간 L0A~L3 · VI_STANDARD 맞춤
- §1 화면 글자: 절벽 R1~R5 → L0A·L0B·L1·L2·L3(`cliffLabel`), 회화 R1~R3 → L1~L3(`talkLabel`, 번호 그대로). 옛 이야기(내부 키 `L1`)는 배지 없이 「이야기」. 내부 키·경로·편 id 그대로. **회화와 구간 어긋남(낱말 몇 % 읽히나)은 아직 안 잼.**
- §2 언어감각 S1~S10(`senseLabel`, id 는 L 그대로). §3 무료 S5: `curriculum_mn.json` rev 4(서버 3)·freeSenseLevels 5, 결제 화면 문구는 그 값에서.
- §4 열람 기록: `lib/usage_log.dart`(공용 v2 복사)·`services/usage.dart`, 화면 ID = 편 id · sense/<회 id> · grammar/lesson<번호>, 「내 정보」 열람률, 결제 화면 한 줄. 목록 `app/tool/usage_catalog.json`(174 = free 104·pro 70, `python3 tools/usage_catalog.py`) — 올리기는 uk.
- §5 새로 할 것 없음(녹음 2984줄 일치는 11-23 확인, 없는 줄은 앱 음성). §6 해당 없음(맞춤 회화 메뉴 숨김).
- **절벽구간 확정(사용자 12-02, mn 창 「2,130에서 끊어서 그래프로」·「소수언어는 L3까지」)**: 끝 순위 **L0A 30 · L0B 42 · L1 272 · L2 1,016 · L3 2,130**, L3 뒤는 구간 밖(L4 없음). 한국어 확정안 방식(상위 5,000의 합 = 100%, 55·60% → 나머지의 55% → 60% → 60%), 단위 = 기본형 + 접사 토큰, 사전에 없는 꼴 5.7% 뺌. 앞 값(48·70·643…, 31·43·289…)은 버림. **분석만 — 앱 구간·키는 아직 안 바꿈.** 아티팩트 https://claude.ai/artifact/DcsW7NKrtsM8UczBSvXURu , 다시 만들기 `python3 tools/freq/cliff_mn.py && python3 tools/freq/cliff_artifact_mn.py`(대응표 `data/freq/mn_lemma_map.json` 은 hunspell 형식 몽골어 사전 + spylls venv 로 `tools/freq/lemma_map_mn.py <사전 경로>`, 사전은 저장소에 없음).
- **L0 「자주 쓰는 문장」 앱에 넣음(사용자 12-02 「L0 바로 진행」)**: 200문장 = 하루 20 × 10일, 2일차부터 누적 복습(달성률·칭찬만), 무료. 원고 `tools/l0_build_mn.py` → `data/l0/mn_l0_draft.json` + 앱 `assets/data/sentences/mn_l0.json`(서버 원고 대상). 화면 `lib/screens/l0_course_screen.dart`(홈 회화 칸 「자주 쓰는 문장」), 열람 기록 `l0/day<N>`, 화면 목록 184개. 음성 = Azure, 하루치를 편처럼 `l0_day<N>`·턴 = 그날 몇 번째(`data/l0/ep/`, `azure_pack.py l0_day1 … --upload`). L0 낱말 42/42. 그림은 사용자가 말할 때까지 안 그림. 외부 검수(Gemini) 안 받음 — 사용자 지시 「리뷰 없이 바로 게시」.
- **⚠ M4 9226(`~/chrome-grok-vi`)은 베트남어 전용 — 쓰지도 끄지도 말 것(uk 12-02 정정)**. 12-02 에 mn 이 L0 Gemini 검수를 9226 에서 돌리고, 끝낼 때 `pkill -f "9226:127.0.0.1:9226"` 로 **vi 의 M6 터널까지 두 번 껐다**(vi Grok 요청 실패 — mn 잘못, uk 에 보고함). 규칙: 터널은 패턴 pkill 금지, 내가 연 pid 만 끈다(9235 터널 pid 는 열 때 적어 둠). Gemini 는 mn 전용 포트·프로필에 **사용자가 구글 로그인을 직접** 해 줄 때까지 보류(쿠키 복사 금지) — 아래 줄들의 「9226」 명령은 쓰지 말 것. 도구 기본 포트도 없앰(`GEMINI_CDP_PORT` 필수).
- **새 L1 회화 20편 — Grok 원고 → Gemini 검수 → Claude 가 지적 줄 고침(사용자 12-02 「검수 답이 오면 지적된 줄은 니가 수정해」)**: Gemini(자동, mn 전용 9235 — 사용자가 직접 구글 로그인) 지적 약 80줄 → 걸러서 82줄 고침(`tools/newtalk_fix_l1_mn.py` 의 표 F, 결과 `data/newtalk/l1/final/`). 반영 안 한 지적: 반말에서 「Уучлаарай」가 존대라는 것, 18편 6번 말 돌리기(의도한 반전), 「우리 가족」 번역 등. 넣은 낱말 112/120, **L1 낱말 만남 81 → 188/230(82%)**. 아직 앱에 넣지 않음(편 JSON·독음·메모·감정 검사·음성).
- **L2 30편은 Gemini 가 쓰고 Claude 가 검수**(사용자 12-02 「이 다음회화는 제미나이에게 맡겨버리자」·검수 「니가」): 뼈대 `data/newtalk/l2/plan.json`·`brief/`(연애 위주 30장면, 낱말 풀 21~22개 중 9개 이상), 규칙 `tools/prompts/write_l2_mn.md`, 실행 `GEMINI_CDP_PORT=9235 zsh tools/gemini_write_l2_mn.sh <id>…`(편마다 새 대화·60초 간격), 답 `data/newtalk/l2/out/`, 로그 `run.log`.
- **새 L1 회화 Grok 쓰기 시작(사용자 12-02 「그록에 요청해줘」 → 물음에 「새 회화 쓰기」)**: 뼈대 20편 `data/newtalk/l1/plan.json`·`brief/`(장면·화자 순서·반전 줄·넣을 낱말 6개 — L0 문장에 없는 L1 낱말 149개 중 120개 배정), 규칙 `tools/prompts/write_grok_l1_mn.md`, 실행 `GROK_HOST=m4 GROK_CDP_PORT=9235 GROK_CHAT=<방> zsh tools/grok_write_l1_mn.sh <id>…`, 답 `data/newtalk/l1/out/`. Grok 「빠른」, 방 03b27571. **Grok 화면이 바뀌어 `grok_text.py` 가 답을 못 읽던 것을 고침**(`[data-testid=assistant-message]`) — 낮의 「3분 안에 답 0자」는 한도가 아니라 이것이었다. 아직 앱에 넣지 않음(가져오기·검사·Gemini 검수·음성이 남음). L2 30편 뼈대는 아직.
- **L0 검수 끝(사용자 12-02 「L0 문장은 클로드가 써도 됨 제미나이 검수만 받아」)**: Gemini 자동 모드 4건 답 받음 — 틀린 곳 0건, 표현·뜻풀이 제안 53건은 걸러서 반영 0건(`data/l0/review/VERDICT.md`). Grok 검수는 하지 않음. Gemini 보내기는 `GEMINI_AUTO=1`(모델 고르지 않음) + 자기 창 「[몽골어 mn]」을 다시 씀(사용자 「탭 나누자」「창이 계속 떠 있는 편이 좋아」), 다 끝나면 `GEMINI_CLOSE=1 … gemini_send.py x x`. 아래 줄은 그 전 상태.
- **L0 외부 검수(사용자 12-02 「외부 검수(Gemini·Grok)와 음성 진행해」) — 둘 다 답 못 받음**: ① Gemini(M4 9226): 새 탭이 늘 「자동」으로 열리고 「심층 분석 4 Neon」을 누르면 **업그레이드 안내(₩29,000/월)** 가 떠서 고를 수 없음 → 4건 모두 안 보냄(자동 모델로는 보내지 않음). 계정 요금제·한도를 사람이 봐야 함. 보낼 글 `data/l0/review/gemini_p1~4.txt`, 다시 `GEMINI_ANY=1 GEMINI_CDP_PORT=9226 /usr/bin/python3 tools/gemini_send.py <p> <a>`. ② Grok(M4 9235 「빠른」): 1건 보냈으나 3분 안에 답 0자(방 fe7f5c32) — 한도(97%) 때문일 수 있어 다시 보내지 않음. 글 `data/l0/review/grok_prompt.txt` + `l0_sentences.md`. **L0 음성은 끝: 400개(남·여) 서버 녹음이 문장과 모두 일치.** 최신 빌드 Android CI 32 · Zealot https://apps.talkverse.uk/xBHY8/832 (L0 포함).
- **회화는 Grok 이 쓰고 Gemini 검수 — 바뀌지 않음**(사용자 12-02 mn 창). 언어 세션 Grok 은 정지 중(공지: 한도 97%, 12-08 초기화) → 새 회화 50편은 Grok 이 풀리면 시작.
- **회화 확정(사용자 12-02 mn 창 「L1 20편 8턴 L2 30편 12턴 이렇게 확정 다른 소수언어에도 알려줘」)**: 새로 쓰는 회화 = **L1 20편 × 8턴 · L2 30편 × 12턴(합 50편)**. 옛 회화 150편은 거의 다 L3 로, L1·L2 에는 쓸 만한 것만 남김. **L3 는 턴 수 제한 없고 도메인별**(사용자 12-02 「L3는 턴수 제한 없고 도메인 별로」) — 지금 주제 묶음(friends·love·life·travel·culture·work·survival)을 도메인으로 쓸지는 미정. 추정 커버(아티팩트, 턴당 새 낱말 0.75개 가정): L1 230/230, L2 약 501/744(67%). uk 에 알림(다른 소수언어 전달은 uk). **아직 쓰기 시작 안 함** — 쓰는 길(Grok 은 언어 세션 정지 중)·낱말 배분은 다음 작업.
- **「L1 30편 + L2 20편이면 L2 끝(1,016위)까지 덮나」(사용자 12-02 질문) = 지금 방식으론 절반**: 가장 잘 덮는 50편이 480/1,016(L2 구간 256/744), 150편 전부도 558(L2 구간 327). 편당 L2 구간 낱말 5~13개. 회화 수·방식은 사용자 결정 대기(12-02 공지: 소수언어는 따로 정함).
- 남은 것: 홈에 옛 템플릿 글자(「¡Hola!」「Minjun & Lucía」) 남아 있음 — 고치지 않음.

## 2026-11-23 — 세션 종료(허브 「심사 완료 검토까지 간 세션 종료」) · 지금 상태
- **회화 150편 끝**: Grok 판 → Gemini 4 Neon 검수 138/138(지적 71편 + 30편) → Grok 이 지적 줄만 고침(줄별 대조, 다른 줄 손상은 버림) → R1 7·R2 9 낱말 넘은 줄 Grok 줄이기 → 대사에 없는 표현 목록 정리. 검사 오류 0·턴 잠금 경고 0. Azure 음성 2984줄 = 지금 대사.
- **서버 원고 rev 6**(작업 기록 칸 review 를 묶음·공개 원고에서 뺌 → `data/review/meta/<편id>.json`, grok_io·apply_fix 도 그쪽에 씀).
- **앱(오늘)**: 토크버스 커리큘럼(ja 기준 + §12 1~5단계·단계/편/pick/pass/daily/free 는 `assets/data/curriculum_mn.json` rev 2 → 서버 `/api/curriculum/mn` 이 rev 높으면 받음) · 언어감각 익히기 10급(Claude, `tools/build_sense_course.py`) · 문법 스텝 = 서버 원고 목록(개수 고정 없음) · AI 회화 작성 화면(숨김 kCustomScriptLive=false) · 이용권 잠금(PAYWALL_SPEC: 무료 1단계·R0R1·문법 2스텝·언어감각 1급) · 결제 화면 스토어 가격만 · 로그인 4개 실제 연결(서버 /providers 4개) · 심사 수정(로그인 문구, iOS/안드 문구, 해지 안내 Talkverse).
- **최신 빌드**: 커밋 `3c8ed14` · Android CI 30 · Zealot https://apps.talkverse.uk/xBHY8/684 · PC 백업. iOS 단독 TestFlight 는 uk 지시로 멈춤(M6 디스크) — 마지막 단독 iOS 2611222314. 출시 iOS = uk 통합 앱 1.0.0+15.
- **도구**: Grok = M4 크롬 9235(`GROK_HOST=m4 GROK_CDP_PORT=9235 zsh tools/grok_fix_run.sh`, 쿠키는 `grok_cookie_sync.py 9231 9235`, 지적 묶음 경로는 FIXDIR·GDIR), Gemini = uk 공용 9226(`GEMINI_CDP_PORT=9226 zsh tools/gemini_loop_mn.sh`, 「심층 분석」 고르기, 로그아웃이면 LOGGEDOUT 으로 멈춤, 크롬은 끄지 않고 탭만).
- **다시 시작할 때**: 폰에서 빌드 30 확인(로그인 4개 버튼 실제 누르기 — 서버 302 까지만 확인함, 잠금·결제 화면). 새 Gemini 지적이 생기면 위 도구로. 크롬·루프·터널은 모두 끔(9226 터널 하나는 다른 세션 것).
- 지울 후보(안 지움): `data/review/grok/out/*.pre_*.md`·`*.long.md`(추적 중인 반영 전 원본).

## 2026-11-22 — 회화 Grok 다시 쓰기 끝 → Gemini 검수 중(사용자 「137편 다시 쓰기 — 다시 써야지」·「니가 알아서 좀 시켜봐」, uk 전달 「막힌거 각자 판단대로 일단 완료」)
- **Grok 다시 쓰기 138편 끝**(`0ebe741`, 실제 138편 — 앞서 13/137 이라 한 것은 하나 틀림). 「빠른」, 대사는 Grok 답 그대로(다른 줄 0). R1 낱말 상한(7) 넘은 11편은 Grok 에 그 줄만 짧게 다시 받음(`data/review/grok/short/`, 원래 답 `*.long.md`). 검사 138편 오류 0 · 턴 잠금 경고 0 · 메모 칸 작업 표시 0. 이제 Grok 거친 편 150/150.
  - 도구 고침: `grok_text.py` 긴 방에서 끝을 못 잡던 문제(말풍선 수 대신 마지막 답 변화), M6→PC 터널은 `-o ServerAliveInterval=30` 으로(한 번 끊김). PC 크롬 9253 프로세스 종료함.
- **서버 원고 `script/mn` rev 1**(152파일, `--init`) 올림. 다시 쓴 판은 Gemini·음성 뒤 `--publish`(rev 2).
- **Gemini 검수 진행 중**: `zsh tools/gemini_loop_mn.sh`(몽골어만, 3편 묶음, 로그 `data/review/gemini/log.txt`), M4 크롬 9235(`~/chrome-grok-mn`, `open -na "Google Chrome" --args --remote-debugging-port=9235 …`) + M6 터널. 옛 Claude판 답은 `data/review/dialogues/prev_claude/`. **끝나면 크롬 9235 프로세스 종료**(크롬 규칙, 메모리 chrome-usage-rule).
- **진행(11-22 20시쯤)**: Gemini 138편 중 75편 답(나머지 63편은 한도 — `tools/gemini_resume_mn.sh 22:46` 이 크롬 9235 를 다시 켜서 잇고 끝나면 끔). Azure 음성 138편 다시 만들어 올림(`4d91566`, 앱엔 안 묶임 — 서버·리뷰용). 지적 있는 71편 목록 `data/review/grok/fix_todo.txt` → `zsh tools/grok_fix_run.sh $(cat data/review/grok/fix_todo.txt)` → `zsh tools/grok_fix_apply.sh` → 바뀐 줄 음성 다시. **uk 가 「mn 시작」을 줬지만 PC 크롬 9253 이 18:16 PC 재부팅 뒤 디버그 포트를 안 엶**(프로세스 7개, LISTEN 없음) — 끄고 uk 에 보고, PC 크롬이 고쳐지면 다시.
- 심사(11-23, 통합 앱 22개 언어): 회화 탭의 빈 급 「준비 중」 숨김(`96087a2`). Gemini 모델이 「4 Neon」으로 바뀜 — `gemini_send.py` 가 Neon 을 받고, 한도 화면(「자동 모드」)은 BADMODEL.
- **내가 고른 것(사용자 결정 대신)**: Gemini 지적 반영도 「Claude 는 문장 손대지 않음」 원칙대로 → 지적이 있는 편만 Gemini 답을 붙여 Grok 에 그 줄만 다시 받는다(uk Grok 순서 다시 요청). 음성은 Azure(구름)라 3090 줄 없이 반영 뒤 바로. 장면 컷은 10장으로 끝(uk 에 알림). 빌드는 rev 2·음성 뒤 Android·iOS 함께.
## 2026-11-19 — 장면 컷 10장 게시 끝(Grok 「빠른」, 사용자 지시 「Grok 빠른 모드 진행」)
- 10편 × cut1: r1_culture_a1·r1_friends_a1·r1_life_a1·r1_travel_a1·r2_friends_b1·r2_life_b1·r2_love_b1·r3_culture_b1·r3_work_b1·r3_love_b1. Grok 방 ac2d24cd, 시간초과 0.
- 그림 저장소 613f0c5 → uk pull → M4 `grok_art.py scene mn` 게시. `/art/mn/scene/manifest` count 10. 앱은 가까운 컷을 쓰므로 편 전체에 나옴.
- 다시 할 때: `GROK_CDP_PORT=9253 python3 tools/grok_scenes_mn.py <편>…` → `tools/push_scenes.sh` → uk 에 「mn pull <커밋>」 → uk 답 뒤 게시. uk Grok 순서를 먼저 받는다.
- 남은 흠: 테뮬렌이 마두금 대신 기타 케이스(시트 v1 부터).
- 아직 사용자 결정: 137편 Grok 다시 쓰기 여부, 서버 원고 올리기·빌드 순서.
## 2026-11-11 19:30 — 몽골어 검수·음성 끝
- **Gemini 반영 150/150**(`73181e0`, 남은 23편은 3편 묶음 답 — 나눔 23 빠짐 0). 검사 「150편 · 오류 0」.
- 비어 있던 어휘 note 145줄 채움(`73bc71b`, 형식 「단어 = 뜻」).
- Azure 음성 150편 다시 만들어 올림(m/f, `data/tts/audio_mn.json`), 리뷰 페이지 음성 켜고 게시(`2a26c9e`, uk Version 1b911761…). `app/assets/audio/manifest.json` 도 갱신됐지만 원래 dirty 파일이라 커밋 안 함.
- **미얀마어 Gemini 검수 150/150 답 받음**(2026-11-12 12:58 「끝 전체」, 나눔 빠짐 0). 답 `~/talkverse/my/data/review/dialogues/<편>_gemini.md`(Argon 135 · Pro 15). 한도 뒤 Flash 로 떨어진 빈 답 3편은 지우고 다시 받음, `gemini_send.py` 는 이제 Argon·Pro 만 받는다(`1c48ce9`). **반영은 my 저장소에서 따로**(아직 안 함). Gemini 크롬 9235·M6 터널 닫음.
- 남은 것: 미얀마어 반영(my), Grok 18편(mn) 11/16 뒤 새 방 — 재작성한 편은 `_gemini.md` 지우고 다시 검수(크롬 9235 다시 켜야 함). 미얀마어 Grok 안 된 R3 14편도 재작성 뒤 다시 검수.

## 2026-11-11 02:30 — Grok 한도·Gemini 다음 언어
- 사용자 지시 「그록한도까지 사용 그래도 제미나이는 계속 진행 몽골어 다음 소수언어도 제미나이작업은 계속」.
- Grok: PC 9253 은 로그아웃돼 있었고 uk 9231 도 꺼져 있어 M4 9226(~/chrome-grok)에서 쿠키 동기화 → 전문가 확인 → 남은 18편(`data/review/grok/todo.txt`) 시작했으나 첫 편에서 **LIMIT**(주간 한도, 11/16 초기화). 옛 방 b7a785a6 은 이 로그인에선 입력창 없음 → 다음엔 새 방(GROK_CHAT 비움). 재작성한 편에 이미 `_gemini.md` 가 있으면 지우고 다시 검수.
- Gemini: 몽골어 루프 진행 중(90/150 반영 78). `tools/gemini_next.sh` 가 몽골어 「끝」 뒤 **미얀마어 150편**을 같은 크롬 9235(4 Argon)로 이어 검수(답 `~/talkverse/my/data/review/dialogues/<편>_gemini.md`, 로그 `my/data/review/gemini_log.txt`; Grok 안 된 R3 14편은 맨 뒤). 반영은 세션이 따로.

## 지금 상태

| 항목 | 상태 |
|---|---|
| 최신 빌드 | 커밋 `b51933c`(2026-11-22 Grok 판, 원고 rev 2 · 커리큘럼 · 녹음 재생) · Android CI 23 · Zealot https://apps.talkverse.uk/xBHY8/629 · TestFlight 2611222243 · PC 백업 `D:\OneDrive\app project\mn_app\mn_app-latest.apk` · CI Flutter 3.47.7 고정 |
| ① 캐릭터 | 통과 2026-11-03 — `CHARACTERS.md`, `data/review/art/chars_mn_v1.jpg` |
| ② UX/UI | 통과 2026-11-03 — `data/review/uxui/sian_mn_01.jpg` |
| ③ 아이패드 빌드 | 끝. 스크린샷 `app/integration_test/dialogue_pane_test.dart` + `app/tools/pane_shots.py <UDID> <폴더>`(시뮬레이터 `mn-shots-ipad` C2345B5E-F6D2-441C-B796-2216C7C880D4), 22장 넘침 0 |
| ④ 회화 | **Claude 초안 150편 끝(검수 전)** — R1 90 · R2 36 · R3 24, 카오스 51(34%), 모든 턴 감정 열. 앱에는 아직 안 실림(로더는 `L1.json` 2편만) |
| 출시 | **안 함** — 지금은 한자앱만 심사, 언어앱은 완성된 것부터 하나씩 |
| 통합 앱 | 연결 준비 끝, uk 가 통합 앱 빌드 2에 넣음(https://apps.talkverse.uk/IfB4M/411) |

## 앱에 있는 것(2026-11-02~09)
- 일본어앱 구조: 두 화면(레일·왼쪽 칸·오른쪽 칸), 회화 리더(장면 컷 + 대사 띠), 그림 카드, 오늘의 컷, 성과(진행 탭), 학습자 이름·성별, 그림 기기 내려받기(`ContentSync`).
- 홈 「기초」: **키릴 문자와 발음**(35자·모음조화 칩·로마자 토글·발음 시트, 데이터 `lib/data/mn_letters.dart`), **키보드 연습**(옛 아랍어앱 것을 왼쪽→오른쪽으로, 시스템 몽골어 입력기). 「문법」: 접사 사전(19개, `lib/data/mn_affixes.dart`)·동사 형태 맵·문법 레슨. 「회화」·「단어」(절벽 단어 20어 단원·타일, 주제 단어, 표현, 단어 카드)·「참고」(청크 검색).
- 회화 문장 낱말 탭 → 단어창, 길게 → 접사 시트(`widgets/selectable_mn_text.dart`). 한글 독음 전역 토글 기본 미표시(`KoReadingPrefs`).
- 절벽 경계는 코드 한 곳 `lib/core/cliff.dart`(49·71·185·522, R5 는 1,500위까지 누적 89.2%). 「앱 소개」(레일 맨 아래·프로필 → 정보).
- 결제: `~/talkverse/PRICING.md` 상품 6개(`lib/data/purchase.dart` `kMnPlans`), 결제 시트 규정 표기·복원·약관/방침 링크. **잠그는 기능은 없음**(사용자 결정 2026-11-02).
- 통합 앱 연결: `lib/embed.dart`(embedInit·embedApp·appDb), `lib/core/embed_env.dart`(assetPath·dataDir), `lib/core/prefs.dart`. **새 코드에서 설정은 `Prefs.getInstance()`, 에셋은 `assetPath()`** — 안 그러면 통합 앱에서 깨진다.

## 회화 작업(다음 할 일)
- 초안: `app/assets/data/dialogues/R<레벨>/<주제>/<편id>.json`, 규칙 `tools/prompts/dialogue_mn.md`, 검사 `python3 tools/check_dialogues.py --fix-rd --report`(150편 오류 0), 리뷰 페이지 `python3 tools/review_html.py` → `data/review/REVIEW_mn.html`(uk 에 「REVIEW_mn 갱신」), 음성 감정 계획 `python3 tools/tts/build_plan.py` → `data/tts/plan/`.
- 다음 순서(`~/talkverse/GEMINI_REVIEW_GUIDE.md`): **Grok 재작성(11/9 13:30 재개)** → 최소 수정 → **Gemini 3.1 Pro 검수**(한 번에 한 건·60초 간격, BLOCKED 면 멈추고 사용자에게) → 사용자 리뷰 통과 → 로더를 R 구조로 옮기고 빌드 → 장면 컷 요청.
- **Grok 은 PC 에서(사용자 지시 2026-11-09 「소수언어들에게 pc에서 그록 켜서 집필 그림 작업 하라고 해」)**: PC(`ssh Administrator@100.127.143.37`)에서 크롬을 `--remote-debugging-port=9253 --remote-debugging-address=127.0.0.1 --user-data-dir=D:\chrome-grok-mn https://grok.com` 으로 띄우고(SSH 에서 직접 띄우면 세션과 함께 죽으니 작업 스케줄러 `Grok-Chrome-mn-9253` 으로 — 헝가리어앱 `Grok-Chrome-hu-9247` 과 같은 방식. **예약 작업 `Grok-Chrome-mn-9253`(사용자 john, 트리거 없음·수동 실행) 2026-11-09 사용자 「진행」으로 만듦 — 켜기: PC 에서 `Start-ScheduledTask -TaskName Grok-Chrome-mn-9253`**. 쿠키 동기화 직후 화면이 하얗게 비면 탭 새로고침 뒤 grok_mode), M4 에서 `ssh -fN -L 9253:127.0.0.1:9253 pc` 터널 → M4 에서 `/usr/bin/python3 ~/talkverse-uk/tools/grok_cookie_sync.py 9231 9253`(값은 출력·파일에 안 남음). 포트 **9253**(9245 는 미얀마어앱이 사용 중이라 옮김)는 `~/talkverse-uk/docs/GROK_CHROME_PORTS.md` 에 등록함. **켠 뒤 모델이 「전문가」인지 먼저 확인**(사용자 지시 2026-11-09): M4 에서 `/usr/bin/python3 ~/talkverse-uk/tools/grok_mode.py 9253`(보기만은 `--check`), 또는 화면의 입력창 옆 모델 단추 → 전문가. 계정 주간 한도를 모든 세션이 같이 쓰니 회차는 작게.
- **Grok 프롬프트 최소화(사용자 지시 2026-11-09, uk 전달)**: 규칙은 문서 하나에 한 번만 쓰고, 방 첫 메시지에서 「앞으로 파일 이름 한 줄만 보낸다」고 약속한 뒤 편마다 한 줄만 보낸다(긴 프롬프트를 매번 붙이지 않는다 — 토큰). 그림이 처음과 달라지면 최초 통과 그림을 기준으로(이미 만든 것은 그대로).
- **진행(2026-11-10 00:30 사용자 지시로 대기)**: 동떨어진 30편 중 13편 반영(`7fde345`). 남은 17편 = r1_life_c3(답 잘림)·r2_friends_b1·r2_life_b5·r2_love_b2·r2_love_b5(3분 초과로 중지) + 아직 안 보낸 r2_love_c3·r2_travel_b1·r2_travel_b2·r2_work_b1·r2_work_b6·r3_friends_b2·r3_life_b3·r3_life_b4·r3_travel_b1·r3_work_b1·r1_life_a3·r1_life_b3·r2_work_b4. 3분 안에 거의 안 끝나니(편당 7~8분) 다시 할 때 한 번에 보내는 양·대기 방식을 사용자와 정할 것. Grok 방 https://grok.com/c/b7a785a6-aca6-4490-9012-543828ebaa3e
- **Grok 답은 3분까지만(사용자 지시 2026-11-10)**: `grok_text.py` 기본 `--wait 180`, 넘으면 생성 중지(중지 단추, 없으면 Escape)·저장 안 함(종료 코드 4) → 로그 「시간초과」 편만 나중에 다시.
- 감정 열(emotion·segs)은 150편 초안에 이미 있음 — 재작성 뒤에도 줄마다 유지·갱신.
- **일상 속 반전(사용자 지시 2026-11-09, 정정)**: 반전·러브·플러팅은 비율 그대로 다 넣되 실제 일상 장면·표현 흐름 속에서, 비현실적 설정만 금지(규칙 `tools/prompts/dialogue_mn.md` 맨 앞). 150편 점검 결과 **동떨어진 30편 목록 = `docs/DIALOGUE.md` 끝** — 아직 안 고침, Grok 재작성 때 이 30편부터 반전은 살리고 설정만 현실적으로 고친다.
- Grok 때 정리할 것(`docs/DIALOGUE.md`): 겹치는 농담(단톡방 하트 2·「네」만 하다 커짐 3·세배 줄 2·비슷한 단어 말실수 5), 반전이 앞쪽(3~4턴)인 6편. 작성 묶음들이 표시한 「원어민 확인 필요」 표현은 Gemini 검수 프롬프트에 함께.
- 음성: MOSS·VoxCPM2 가 몽골어 미지원 — 모델은 사용자 결정 뒤(uk 가 알림). 지금 앱 음성은 번들 mp3 578줄 + 글자 35자.

## 2026-11-10 오후 — 집필 마무리 = Gemini 검수(사용자 지시 「그림빼고 제미나이검수로 해서 집필은 완료해」)
- **남은 Grok 재작성 17편은 하지 않는다** — Gemini 검수로 집필 완료. 그림은 나중.
- Gemini: M4 크롬 9235(`~/chrome-grok-mn`, M6 터널 `ssh -fN -L 9235:127.0.0.1:9235 macmini4`), 모델 4 Argon. `tools/gemini_loop.sh` 가 끝까지 돈다(한도 걸리면 20분마다 재시도, BLOCKED 면 멈춤). 로그 `data/review/gemini/log.txt`, 답 `data/review/dialogues/<편>_gemini.md`. 한도는 약 17~30편마다 걸리고 5시간쯤 뒤 초기화.
- 반영: `tools/apply_fix.py <fix.json>`(바뀐 턴 rd 재생성 + 검사), 편 JSON `review` 에 한 줄. 실제 오류만, 반전·농담·표현 풀은 유지. 51/150 반영(커밋 `462265d`).
- **음성은 검수 다 끝난 뒤(사용자 지시 「음성은 제미나이 검수 끝나고 하자」)**: `doppler run -p keys -c prd -- python3 tools/tts/azure_pack.py all --upload` (Azure mn-MN Yesui·Bataa, R2 audio/mn + D1 audio_lines). 옛 대본 음성 134편이 올라가 있음 → 전부 다시. 그 뒤 `python3 tools/review_html.py`(NOAUDIO 없이) → M4 talkverse-uk 로 게시.
- 리뷰 페이지 https://talkverse.uk/talkverse/review/mn/ — 한 편씩, 채팅 배치. 게시는 M4 `~/talkverse-uk` 에 scp + commit + `npx wrangler deploy`(M4 GitHub 로그인 풀려 push 실패 중 — uk 세션 몫). 페이지에 업체 이름(Azure 등) 넣으면 출처 검사에 걸림.

## 2026-11-10 종료 시점
- 회화 Grok 재작성 13/30 반영(`7fde345`), 남은 17편은 위 「진행」 줄. Grok 주간 한도 11/16 초기화 — 그 전엔 쓰지 말 것.
- **DB 올리기(사용자 지시 11/10 「모든 자산 db 에」) 못 함**: 대상은 D1 `talkverse-db` `audio_lines`(lang·episode·turn·voice·key NOT NULL…, 다른 언어는 `~/talkverse/<lang>/tools/tts/pack.py` 로 R2 `talkverse-art` audio/<lang>/<편>/<턴>_<m|f>.mp4 + 행). mn 은 0행 — 150편 회화 음성이 아직 없어(MOSS·VoxCPM 몽골어 미지원) 행을 못 만든다. 번들 mp3 578개(`app/assets/audio`, 옛 L1 구조)는 편·턴 형식이 아님 → 올릴지·어떻게 매핑할지 확인 필요. 장면 컷 0장.
- 정리: `.dart_tool`·`android/.gradle`·`ios/Pods`·`.symlinks`·`__pycache__` 삭제(약 114MB). 다음 빌드 전 `flutter pub get`·`pod install`. 지울 후보(안 지움): `scripts/_corpus_*.{tsv,txt}`(2.2MB, 재생성 방법 불확실), `db/gemini_check/`.
- PC 크롬 9253 은 창만(빈 탭) 남김, 터널 모두 닫음. 예약 작업 `Grok-Chrome-mn-9253` 은 트리거 없이 남아 있음.

## 출시 전 걸림돌(지침 2.1·4.3)
- 회화 2편뿐 → 150편 검수 뒤 로더 이전.
- 홈 스페인어 템플릿 잔재(「¡Hola!」·「PRINCIPIANTE 1」·「Minjun & Lucía」)·진행 탭 「Poco a poco…」·학습 탭 회화 목록의 「준비 중」 레벨.
- 키릴 문자 발음 설명·회화 원어민 확인. 조음 그림은 임시(출처 표기 안 함, 출시 전 Grok 그림으로 교체).
- 스토어 설명 `app/docs/store/listing.md`·심사 메모 `app/docs/store/review_notes.md` 의 회화 편 수·음성 줄 수 채우기. 스크린샷 첫 두 장 = 키릴 문자표·접사 사전.
- Apple 로그인 권한(포털 capability).

## 공통 절차
- 앱을 고치면 **Android(Zealot)와 iOS(TestFlight)를 함께**: 커밋·push → CI(`release.yml`, 빌드 번호 = 실행 번호; HEAD 가 `[skip ci]` 면 `gh workflow run release.yml --ref master`) → **CI 가 성공하고 `latest.json` sha 가 그 커밋일 때만** `gh release download latest -R talkverselab/talkverse-mn -p app-latest.apk -p latest.json` → apksigner SHA-1 `9cc4bc93…` 확인 → `~/bin/zealot-upload app-latest.apk "몽골어유니버스" -c "…"` → `scp` PC 백업. iOS 는 `bash app/tools/ios_release.sh`(백그라운드, 끝나면 ios xcconfig·pbxproj·xcscheme·xcworkspace 잡음 `git checkout`). CI 가 Gradle 504 로 실패하면 몇 분 뒤 `gh run rerun`.
- 스크린샷 넘침 0 · `flutter analyze` · `flutter test`(26개) 확인 뒤 배포.
- M6: 시뮬레이터는 자기 것 1대만, **디스크가 빠듯함(2026-11-09 99%)** — 스크린샷·APK 는 스크래치에서 바로 지우고, 빌드 뒤 필요하면 `flutter clean`.
- Grok·Gemini 는 사용자 지시가 있을 때만, 탭·Chrome 은 끝나면 닫기. **2026-11-09 허브 공지(`~/logs/rc/RELAY_grok_20261109.md`)**: Grok 은 옛 계정으로 다시 로그인됨(M4 uk 크롬 9231 — uk 방은 건드리지 말 것). 한자 세션은 이제 다른 세션 요청을 대행하지 않음 → 자기 크롬(M4 프로필 `~/chrome-grok-mn`, 포트 9235)을 켜고 M4 에서 `/usr/bin/python3 ~/talkverse-uk/tools/grok_cookie_sync.py 9231 9235`(`ssh macmini4` 경유)로 쿠키 동기화 뒤 직접. 도구는 M6 `~/Hanja/tools/grok_req.py`·`grok_cdp.py` 를 저장소로 복사. 새 키스토어 금지, 시크릿 값은 어디에도 적지 않음(Doppler).

## 사용자가 할 일
- 개발자 포털 App ID `com.talkverse.mongolianUniverse` 에 Sign in with Apple 켜기.
- 스토어 인앱 상품 등록(`lang_mn_1m`·`_3m`·`_1y`·`_life`, `all_1y`·`all_life`) — 출시할 때.
- Supabase `tts` 버킷의 옛 몽골어 음성 삭제.
- M6 디스크 정리.
- 회화 샘플·150편 톤 확인(리뷰 페이지).

## 2026-12-02 오후 — 새 회화 리뷰 대기 (사용자 「리뷰 받고 넣었어야 했는데」)
- 리뷰 페이지(아티팩트, L1 20편 + L2 30편): https://claude.ai/artifact/JatMzDapyHfhWb6rTuHriw — `tools/newtalk_review_page_mn.py` 가 만든다. 사용자가 「검토 결과 복사」로 붙여 주면 그 줄을 고친다.
- L1 20편은 리뷰 전에 이미 앱에 들어갔다(R1/chat, 빌드 33, Zealot /847, 서버 원고 rev 8, 음성 320개). 리뷰에서 고칠 줄이 나오면 편 파일 → `azure_pack.py <id> --upload` → `script_publish.py --publish`(빌드 불필요).
- L2 30편: Gemini 원고 `data/newtalk/l2/out`, Claude 검수본 `data/newtalk/l2/final`(`tools/newtalk_fix_l2_mn.py`, 205줄 고침). **앱에 넣지 않았다 — 사용자 리뷰가 끝난 뒤에 넣는다.** 고치면서 넣을 낱말 쓰임이 220 → 96 으로 줄었다(억지로 끼운 줄을 뺀 탓) — 사용자에게 알림, 낱말을 다시 채울지는 미정.
- M4 크롬 9235(`~/chrome-grok-mn`)와 M6 터널(pid 는 스크래치패드 `tunnel9235.pid`)은 사용자가 「창이 계속 떠 있는 편이 좋아」 해서 켜 둠.
- 사용자 12-02 오후: L1 리뷰 반영(`tools/newtalk_user_l1_mn.py`, 65줄 — 3편 통째, 19편 장면 바뀜). 리뷰 페이지에서 L1 은 뺐고 L2 30편만 남김. 여성 학습자 이름 = 스텔라(Стелла). **「L3를 리뷰 안하고 일단 출시하는것으로 하자」 — 새 L3 회화는 사용자 리뷰 없이 앱에 넣는다**(아직 쓰지 않음, 영역 묶음도 미정). 회화는 낱말 목표보다 자연스러움이 먼저.
- 사용자 12-02: **L3 Gemini 프롬프트에는 반전 요소를 넣지 않는다**(「반전요소를 프롬프터에 넣지마 제미나이가 바보네」) — L2 에서 반전 줄(twist·twist_type)을 주자 Gemini 가 뜻이 안 통하는 줄을 지어냈다. L3 뼈대(plan)에도 twist 칸을 두지 않고, 장면·화자·넣을 낱말만 준다. (12-03: 새 규칙 `tools/prompts/write_shadow_mn.md` 에는 반전 항목이 없다.)
- 아티팩트(jhaha 계정, `mcp__claude-artifacts__publish_files` 로 다시 게시): **진행률** https://claude.ai/artifact/53rdcKrk5oezJ8PgR1racK (slug 20caa0e4-955e-47d1-adf5-500dbfa08a0c, `tools/freq/cliff_artifact_mn.py` — 맨 위 「새 회화 쓰기와 리뷰 진행률」 표 PROG 는 손으로 고침) · **리뷰** https://claude.ai/artifact/JatMzDapyHfhWb6rTuHriw (slug 8e668df2-cb94-4991-9cca-0d0fc4b47424). 옛 진행률 주소(DcsW7N…)는 옛 계정 것이라 이 계정에서 못 고친다.

## 화면 언어(설명 언어) — 2026-12-03
- 처음 켤 때 고르고 프로필에서 바꾼다. 21개 = 한국어 + 번역 20개(몽골어 대신 베트남어). 코드 `app/lib/core/ui_lang.dart`·`tr_text.dart`(material Text 를 가림)·`screens/ui_lang_select_screen.dart`, `tr()`·`trf()` 는 그대로 쓰되 묶음에서 찾는다.
- 화면 문구: `python3 tools/i18n/extract_ui.py` → `data/i18n/ui_src.json`(821개) → 번역 담당이 `data/i18n/work/<코드>.json`(번호순 목록) → `tools/i18n/assemble.py <코드>`(검사) → `tools/i18n/pack_ui.py` → `tools/script_publish.py --publish`. 새 문구는 빠진 것만 번역해 더한다.
- 뜻풀이: `tools/i18n/extract_content.py` → `data/i18n/content_chunks/c1~c9` → `content_work/<코드>/` → `assemble_content.py <코드> <묶음>` → `pack_content.py --upload`(서버 `script/mn/i18n_content/<코드>.json`, 고른 언어만 받음). **영어만 끝남**(5,767문장, 절벽 단어 뜻은 단어장의 en 칸). 나머지 19개 언어는 아직.
- 번역 에이전트는 동시에 2개까지(계정 한도 공용). 번역은 자동 검사만 거쳤고 원어민 확인은 없다. 지침에 「로마자로」라고 적으면 한국어 조사를 로마자로 적어 오는 일이 있었다 — 접사 풀이는 뜻으로.
- 뜻풀이 가운데 Text 가 아닌 길로 그리는 화면(직접 만든 TextSpan 등)은 번역이 안 될 수 있다 — 폰에서 영어로 바꿔 확인하지 못했다.

## 바꿔쓰기 학습셋 — 2026-12-03
- 젬마로 회화를 바꿔 쓰면 `python3 tools/paraphrase_trainset_mn.py` 로 `data/train/paraphrase/mn.jsonl` 을 다시 만든다(M6 `~/talkverse/train/paraphrase/mn.jsonl` 로도 복사됨). 지금 240줄 = L2 11~30편.
- 고쳐 썼거나 밑글을 쓴 줄(gc·d)은 버린 변형의 까닭을 `data/train/paraphrase/dropped_why_mn.tsv` 에 적어야 한다 — `--dump` 가 빠진 것을 찍는다.
- 스크립트는 L2 폴더(`data/newtalk/l2`)만 읽는다. L3 를 젬마로 돌리면 폴더·level 을 받게 고쳐야 한다. L1·L2 1~10편은 젬마를 거치지 않아 들어 있지 않다.

## 화면 언어 — 12-03 저녁에 바뀐 것
- 사용자 지시(vi 창, vi 세션 전달): 메뉴(화면 문구)는 Fable 로, 뜻풀이(회화 뜻·낱말 뜻·문법 설명)는 Sonnet 으로 **나중에**. → 뜻풀이 나머지 19개 언어는 시작하지 않고 멈춤.
- mn 의 화면 문구 20개 언어와 영어 뜻풀이는 그 전 지시대로 Haiku 로 번역한 것. Fable 로 다시 할지는 사용자 답을 기다림(uk·vi 에 물음).
- 앱: 고른 언어의 뜻풀이 묶음이 없으면 영어 묶음을 쓰고, 번역 언어에서는 번역 없는 한글만의 글(독음)을 그리지 않음(`UiLang.show`, vi 새 판과 같음).
- 진행률 페이지의 「지금 상태」 표와 「사용자가 정할 것」은 `tools/freq/cliff_artifact_mn.py` 의 STATE·TODO 를 손으로 고친다.

## 12-03 밤 — 새 L2 앱 반영 · 메뉴 다시 옮기기 · 글쓴이 표시
- **새 L2 11~30편(20편) 앱에 넣음**(사용자 「넘어가라고 해」): `python3 tools/newtalk_import_l2_mn.py` → `app/assets/data/dialogues/R2/chat/l2_talk_<n>.json`(island chat · kind talk · 반전 없음 — 검사기는 kind talk 의 반전 검사를 건너뜀) → `check_dialogues.py --fix-rd` → 음성 → `script_publish.py --publish` → `usage_catalog.py`(224 = 무료 94). 무료는 앞 다섯 편. 리뷰에서 고친 줄이 생기면 final 을 고치고 같은 순서를 다시 돈다. **1~10편은 검수 전이라 안 넣음.**
- **메뉴(화면 문구) 전부 다시 옮기기 — Fable 한도로 멈춤(12-08 09:00 풀림)**: 사용자 「메뉴전부다시」. 끝난 것 = en · ja. 남은 18개 = zh-Hant es th id ms fil my km lo hi uz kk vi pt de fr it nl. 순서: Fable 하위 에이전트(한 번에 2개)에게 `data/i18n/RETRANSLATE_BRIEF.md` 를 읽히고 `data/i18n/work/<코드>.json`(827개) → `python3 tools/i18n/assemble.py <코드>` 통과 → 다 끝나면 `pack_ui.py` → `script_publish.py --publish`. 뜻 메모 표 `data/i18n/work/src_notes.tsv`(★ = 빈 값이어야 하는 63줄). 끊긴 두 에이전트(번체·스페인어)는 결과 없음 — 새로 시작.
  - 남은 18개 언어에 지금 들어 있는 것은 옛 번역 + Fable 훑어보기 고침(11개 언어 1,114개; uz kk pt de fr it nl 은 훑어보기도 못 함). 훑어보기 도구 `tools/i18n/apply_fix.py`·`data/i18n/REVIEW_BRIEF.md` 는 이제 안 씀.
  - 문구를 새로 만들 때 한 글자가 여러 뜻이면 「문맥@글」 키로(요일@월 · 성별@남 · 단위@어 · 독음@한, `UiLang.tr` 가 한국어 화면에서는 @ 뒤만 그림).
  - 알려진 어긋남: 글자 화면의 「🇰🇷 한국어와 비교」 칸은 제목은 한국어 비교인데 번역 언어에서는 한글 글자가 숨겨짐 → 영어·일본어는 그 언어 소리 기준으로 옮김. 칸 제목을 어떻게 할지 미정.
- **뜻풀이(회화 뜻·낱말 뜻·문법 설명)**: 영어만 있음. 나머지는 Sonnet 으로 나중에(사용자). 앱은 고른 언어 묶음이 없으면 영어를 씀.
- **글쓴이 표시(written_by)**: 편 파일·L0·언어감각·문법 강의 맨 위 칸. c = Claude 만 · cg = Claude 밑글 + 바꿔쓰기 모델 · x = 다른 모델 · ? = 기록 없음. 목록 `~/talkverse/train/written_by/mn.tsv`(공개 저장소라 커밋 안 함). 새 편을 넣을 때 가져오기 도구가 칸을 넣는다(L2 는 넣음, L1 가져오기 도구는 안 넣음 — 다시 돌리면 x 를 손으로).

## 12-03 밤 — 멈춤(사용자 「지금 하던 작업 다 멈추고」, uk 전달)
- 돌던 것 없음: 번역 에이전트는 한도로 이미 끊겼고, 음성·서버 원고 올리기는 끝난 뒤였다. Zealot 올리기 대기만 멈췄다(올리기 전).
- **안 한 것**: ① 커밋 4dc5fbc(새 L2 20편 · 요일/성별 번역 · 영어 대체)의 CI 빌드를 Zealot 과 PC 백업에 올리기 — Zealot 에는 빌드 42 가 마지막. `gh release download latest …` → 서명 확인 → `~/bin/zealot-upload` → PC scp 순서 그대로. ② 진행률 페이지 고치기 — `tools/freq/cliff_artifact_mn.py` 의 STATE 를 회화 190편 1,892줄 · 화면 224(무료 94) · 문구 827 · 녹음 2,092줄 · 대기 0 · Fable 로 다시 옮긴 언어 2 로 바꾸고 다시 게시. ③ 메뉴 다시 옮기기 18개 언어(위 항목).
- 다음 지시가 올 때까지 새 작업·에이전트·빌드·올리기를 시작하지 않는다. uk 에 보고도 보내지 않는다.

## 12-03 밤 마무리 — 회화 50편 다 씀 · 빌드 47
- **새 회화 50편(L1 20 · L2 30) 모두 앱·서버에 반영**(커밋 9568ee3, 서버 원고 rev 19, 화면 목록 234 = 무료 94). `~/talkverse/CONV_DONE.tsv`·`BUILD_DONE.tsv` 에 적음.
- **빌드 47** → Zealot https://apps.talkverse.uk/xBHY8/959 , PC 백업 mn-latest.apk · mn-build47.apk. 폰에서 눌러 보는 확인은 안 함.
- L2 1~10편: 검수 모델이 쓴 원고를 Claude 가 읽고 26줄 고침(`tools/newtalk_final_l2a_mn.py` 의 FIX) — **검수 모델 검수는 안 거침**. 음성 없음(기기 음성) → 대기 240개 `~/talkverse/train/moss_pending/mn.tsv`(nomoss). 구름 음성도 새로 만들지 않는다(사용자 「작업 전에는 TTS 이용」).
- L3 는 편 수가 정해지지 않아 쓰지 않음(옛 회화 150편이 그 자리).
- 진행률 페이지: `tools/freq/cliff_artifact_mn.py` 의 TOP_CONV · TOP_BUILD · STATE · TODO 를 손으로 고치고 다시 게시(주소 그대로). 사용자 알림(PushNotification)은 보내지 않는다 — 진행률과 두 tsv 로 대신.
- **공개 저장소에 올라갔던 것**: `data/train/paraphrase/`(5e53f95~)와 앱 자료의 written_by 칸(07078ad~4dc5fbc). 지금 판에서는 내렸지만 커밋 기록에 남아 있음 — 기록을 지울지는 사용자 결정. written_by 는 이제 `~/talkverse/train/written_by/mn.tsv` 에만 있다(편 파일에 넣지 않는다). 학습셋은 로컬 `data/train/`(gitignore)과 M6 공용 폴더.
- 멈춘 채 둔 것: 메뉴 다시 옮기기 18개 언어(Fable 한도 12-08 09:00), 뜻풀이 번역, 음성. 다음 지시를 기다림.
- **커밋하지 않고 남긴 파일(12-03 밤 확인)**: `app/`(android·ios 설정, .gitignore, .metadata, CLAUDE_UPDATES.md, analysis_options.yaml, audio/manifest.json)·`data/review/gemini/`·`scripts/_top262.txt`·`.wrangler/` 는 이번 일 전부터 바뀌어 있던 것. `data/i18n/work/<코드>*.json`·`review/`·`seed/`·`content_work/` 는 번역 중간 파일(최종본 `data/i18n/tr/` 는 커밋됨). `data/review/scenes/room/SCENE_RULES_mn.txt` 는 이번 일의 것이 아니라 손대지 않음.

## 12-08 — 뜻풀이 20/20 · 화면 리뷰 · 공통 수정 8가지 · 빌드 48~52
- **뜻풀이 번역 20개 언어 끝**(서버 `script/mn/i18n_content/<코드>.json`). 끝난 뒤 검사 두 가지: 낱말 풀이 짝 수(8개 언어 31곳 고침, `assemble_content.py` 에 검사 넣음) · 낱말 줄 표기(7개 언어 24곳 되돌림). 지금 둘 다 0.
- **빌드**: 48(오타·평생 가격) → 50(uk 화면 리뷰 ③~⑧) → 51(1f0a7e6) → 52(c90bb9e). 기록 `~/talkverse/BUILD_DONE.tsv`. iOS 단독 TestFlight 는 uk 지시로 멈춤.
- **공통 수정**(`~/talkverse/READY/_common_fixes.md` mn 줄): 낱말 뜻과 화면 문구가 글자가 같은 42개 — 몽골어는 낱말 뜻이 화면 문구를 덮고 있었다. `ui_lang.dart` 가 화면 문구를 먼저 쓰고 겹치는 낱말 뜻은 `_w` 표에 따로 둔다. 낱말을 보여 주는 곳은 `UiLang.trWord()`(절벽 단어·단어 카드·주제 단어·낱말 칩) — **새 낱말 화면을 만들면 tr 이 아니라 trWord 를 쓴다.**
- 뜻풀이를 받은 뒤 떠 있는 화면이 다시 그려지게 `UiLang.contentRev`(홈 「오늘의 학습」이 듣는다). 자료 파일에서 오는 이름(단어 카드 묶음 「기초 명사 50」)은 dart 에 글자로 적어 둬야 `extract_ui.py` 가 번역 묶음에 싣는다.
- **화면 찍기**: `app/integration_test/review_shots_test.dart` + `app/tools/pane_shots.py`(`SHOT_DISPLAY=1`). 시뮬레이터는 `~/talkverse/READY/shots/wait_turn.sh mn` 으로 줄을 서고 끝나면 `wait_turn.sh mn done`(직접 잠금 만들지 않는다). 찍기 전에 앱을 지워야 첫 실행 컷이 나온다. 결과 `~/talkverse/READY/shots/mn/`(컷·sheet·README).
- **화면 리뷰 uk 통과(12-09)**. 최종 컷 47장(빌드 55 = a7a3bec 까지) `~/talkverse/READY/shots/mn/`. 빌드 55 Zealot https://apps.talkverse.uk/xBHY8/1178 .
- 단어 카드 묶음 이름은 「그림글자 + 이름」이라 `_trDeck` 이 이름만 옮긴다. 진행 탭 급 이름은 FittedBox 로 한 줄.
- 남은 것: 한국 배경 회화 두 편, 새 L2 1~10편 검수, 안 쓰는 `app/assets/data/dialogues/_meta.json`(다른 언어 틀, 화면에 안 나옴 — 지울지 미정).
- 진행률 페이지: 원본(`tools/freq/cliff_artifact_mn.py`)은 12-08 21:00 상태(빌드 53·뜻풀이 20개 언어)로 고쳤으나 **게시는 못 함** — 페이지가 다른 계정(jhaha) 것이라 이 세션 계정에서는 안 보인다. 그 계정 세션에서 `python3 tools/freq/cliff_artifact_mn.py` 뒤 다시 게시하면 된다. 게시된 판은 아직 빌드 47 로 적혀 있다.
- 12-25 mn 문법 세션(Azure): 회화 음성 20편 올림(tv_01~10, l2_talk_01~10), 서버 목록 220편. 재녹음 68줄(READY/rerecord/mn.tsv)은 조연 성별 확인 뒤 따로 — 아직 안 함. 귀로 듣지 않음.
