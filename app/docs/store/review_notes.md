# 심사 메모(App Review Notes) — 몽골어유니버스 (2026-12-13 새로 씀)

> 2026-12-13 외부 리뷰 지적으로 한자앱에서 옮겨 온 옛 문안(4급 잠금·어린이 모드·옛 평생 상품 하나)을 지우고 지금 앱 기준으로 새로 썼다.
> **몽골어앱은 아직 제출하지 않는다**(첫 출시 = 한국, 언어앱은 완성된 것부터). 제출 직전에 [N]·빌드 번호를 채우고 다시 확인한다.
> 데모 계정 주소·비밀번호는 이 저장소(공개)에 적지 않는다 — Doppler `keys/prd` `TALKVERSE_REVIEW_ACCOUNT` 에서 복사해 App Store Connect 에만 넣는다.

## 필수 문단(STORE_DIFFERENTIATION.md, 애플 지침 4.3 대비)
```
This app is one of a family of language-specific apps by Universal Talking Lab (Talkverse). Each app is built from scratch for one target language for Korean speakers and is NOT a re-skin: the Mongolian app has its own script & pronunciation module (35 Cyrillic letters grouped by vowel harmony, with Ө/Ү and the lateral fricative л compared to Korean sounds), its own grammar tools (case-suffix dictionary mapped to Korean particles, vowel-harmony coloring, a verb form map, word-order alignment, keyboard practice for the Mongolian layout), [N] original conversation episodes written for this language, and a vocabulary list measured from a Mongolian conversation corpus (49 words = 55%, 522 words = 80% of dialogue). Content, curriculum and UI flows differ between apps; we keep them separate because learners search for and buy one language at a time.
```

## App Store Connect "심사 정보 → 메모"
```
[Sign-in] Optional. Learning works without an account; sign-in only shares purchases across devices.
- Where: Profile tab → Account → Sign in (Apple / Google / Naver / Kakao, or "demo account sign-in" for review).
- Demo account: <paste from Doppler> — it owns a pass, so every locked item opens.
- Account deletion: Profile tab → Account → Delete account (confirmation) → personal data is deleted on the server and all sessions are revoked. Store subscriptions must be cancelled separately in the store.
[In-app purchases] Auto-renewing subscriptions in one group: lang_mn_1m, lang_mn_3m, lang_mn_1y, all_1y (all Talkverse language apps). Non-consumables: lang_mn_life, all_life ("for as long as the service runs").
- Free: frequent sentences (L0), letters & pronunciation, words, Curriculum stage 1, some conversation episodes, the first grammar steps and language-sense levels.
- Locked items show a lock; tapping one opens the purchase sheet (no plan pre-selected; price, period, auto-renewal and how to cancel are shown above the Buy button; Restore purchases; Terms and Privacy links; close button at the top right).
- Sign-in is not required to buy or restore.
[Network] Scene pictures are downloaded once (the user can choose "Later"); offline the app keeps working.
[Microphone] "Speak the sentence" uses the system speech recognizer; audio is not stored or sent by the app.
```

## 이용 기록(심사·개인정보 답과 맞출 것)
- 로그인한 경우에만 「어느 화면을 열었는지」(화면 ID·날짜)를 auth.talkverse.uk 로 보낸다(talkverse.uk 환불 규정의 열람률). 로그인 전 열람은 쌓지 않고, 로그아웃·탈퇴 때 대기열을 지운다(`lib/usage_log.dart`).
