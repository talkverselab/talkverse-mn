import 'package:flutter/material.dart' hide Text;

import '../core/tr_text.dart';

import '../core/l10n.dart';
import 'account.dart';
import 'purchase.dart';
import '../screens/paywall_screen.dart';
import '../services/curriculum_service.dart';
import '../services/dialogue_service.dart';

/// 이용권 — Talkverse 계정 이용권(lang 'mn', auth.talkverse.uk) 또는 이 기기에서 산·복원한 스토어 구매(lang_mn_* · all_*).
/// 무료·유료 범위 = `~/talkverse/PAYWALL_SPEC.md` §2(2026-11-23 사용자 「1 2 모두 진행」, 범위는 uk 의 정함):
/// 무료 = L0 자주 쓰는 문장 전부 · 회화 편 파일에 `free` 가 붙은 편(L1 절반 · L2·L3 다섯 편씩, §2 개정 2026-12-03) · 글자/발음/단어 기본·문법 앞 2스텝·언어감각 S1~S5(사용자 11-29). 유료 = 그 밖. 잠긴 곳은 숨기지 않고 자물쇠 → 결제 화면.
class Entitlement {
  Entitlement._();
  static const lang = 'mn';
  static bool get premium => Account.has(lang) || Purchase.owns(lang);

  /// 이용권이 바뀌면(구매·복원·로그인) 화면을 다시 그리게.
  static Listenable get changes => Listenable.merge([Purchase.owned, Account.user]);

  static Future<void> showPaywall(BuildContext context) => PaywallScreen.show(context);

  /// 회화 편이 무료인가 — 편 파일에 `free` 가 붙은 편과 옛 이야기(L1 두 편).
  static bool dialogueFree(Dialogue d) => d.free || d.region == 'L1';

  /// 이 편이 잠겼는가 — 편을 여는 화면이 본문 대신 [LockedEpisode] 를 보여 준다(목록에서만 막으면 정규과정으로 들어가 열린다, uk 12-03).
  static bool dialogueLocked(Dialogue d) => !premium && !dialogueFree(d);

  /// 문법 스텝·언어감각 급의 무료 한도(서버 커리큘럼 JSON freeSteps·freeSenseLevels, 없으면 2·5). [index] 는 0부터.
  static bool grammarStepFree(int index) => index < CurriculumStages.instance.freeSteps;
  static bool senseLevelFree(int index) => index < CurriculumStages.instance.freeSenseLevels;

  /// 열려 있으면 [go], 잠겼으면 결제 화면 → 산 뒤 열리면 [go].
  static Future<void> guard(BuildContext context, bool free, VoidCallback go) async {
    if (free || premium) return go();
    await showPaywall(context);
    if (premium && context.mounted) go();
  }
}

/// 잠긴 편을 열었을 때 본문 대신 — 자물쇠 안내와 「이용권 보기」. 사고 나면 [onUnlocked].
class LockedEpisode extends StatelessWidget {
  final String title;
  final VoidCallback onUnlocked;
  const LockedEpisode({super.key, required this.title, required this.onUnlocked});
  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: Text(title, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800))),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(28),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              const LockBadge(size: 44),
              const SizedBox(height: 14),
              Text(tr('이 편은 이용권으로 열립니다.'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
              const SizedBox(height: 16),
              FilledButton(
                onPressed: () async {
                  await Entitlement.showPaywall(context);
                  if (Entitlement.premium) onUnlocked();
                },
                child: Text(tr('이용권 보기')),
              ),
            ]),
          ),
        ),
      );
}

/// 잠긴 칸 표시(자물쇠).
class LockBadge extends StatelessWidget {
  final double size;
  const LockBadge({super.key, this.size = 18});
  @override
  Widget build(BuildContext context) => Icon(Icons.lock_outline, size: size, color: const Color(0xFF8A94A6));
}
