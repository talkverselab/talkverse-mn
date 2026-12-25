// 아이패드 두 화면 + 만화책 읽기형 회화 확인용 스크린샷 흐름 — 2026-11-03(일본어앱·인도네시아어앱 dialogue_pane_test 를 옮김).
// 실행: python3 tools/pane_shots.py <아이패드 UDID> <출력폴더> integration_test/dialogue_pane_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:mn_app/core/l10n.dart';
import 'package:mn_app/data/purchase.dart';
import 'package:mn_app/data/db/app_database.dart';
import 'package:mn_app/data/db/seed_loader.dart';
import 'package:mn_app/embed.dart';
import 'package:mn_app/services/achievement_service.dart';
import 'package:mn_app/services/ko_reading.dart';
import 'package:mn_app/services/learner_prefs.dart';

void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  binding.framePolicy = LiveTestWidgetsFlutterBindingFramePolicy.fullyLive;

  Future<void> wait(WidgetTester t, int ms) async {
    final end = DateTime.now().add(Duration(milliseconds: ms));
    while (DateTime.now().isBefore(end)) {
      await t.pump(const Duration(milliseconds: 100));
      await Future<void>.delayed(const Duration(milliseconds: 100));
    }
  }

  Future<void> shot(WidgetTester t, String name) async {
    await wait(t, 2000);
    // ignore: avoid_print
    print('SHOT:$name');
    await wait(t, 3000);
  }

  Finder rail(String label) => find.descendant(of: find.byType(NavigationRail), matching: find.text(label));

  testWidgets('dialogue pane', timeout: const Timeout(Duration(minutes: 10)), (t) async {
    // main() 과 같은 시작 순서
    appDb = AppDatabase();
    await SeedLoader(appDb).seedIfNeeded();
    await KoReadingPrefs.load();
    await UiLang.init();
    await LearnerPrefs.load();
    await AchievementService.instance.load();
    Purchase.plans = kMnPlans;
    await t.pumpWidget(GermanUniverseApp(startup: ValueNotifier(false)));
    await wait(t, 1500);
    await shot(t, '01_home_wide');

    await t.tap(find.text('회화').at(1));
    await wait(t, 2500);
    await shot(t, '02_dialogue_home_right');

    await t.tap(find.text('사랑').first);
    await wait(t, 1200);
    await shot(t, '03_topic_list');

    await t.tap(find.text('게스트하우스 첫 만남').first);
    await wait(t, 1500);
    await shot(t, '04_reader');

    await t.tap(find.text('재생').first);
    await wait(t, 6000);
    await shot(t, '05_reader_playing');

    await t.tap(find.byTooltip('그림 카드(글자 없이)'));
    await wait(t, 1500);
    await shot(t, '06_card_front');
    await t.tap(find.text('탭해서 확인'));
    await wait(t, 800);
    await shot(t, '07_card_back');
    await t.pageBack();
    await wait(t, 1200);

    // 접사(2026-11-03): 리더의 접사 블록 → 설명 시트, 홈 접사 사전 → 카드
    await t.tap(rail('홈'));
    await wait(t, 1000);
    await t.tap(find.text('접사').first);
    await wait(t, 2000);
    await shot(t, '10_affix_dictionary');
    await t.tap(find.text('탈격').first);
    await wait(t, 2500);
    await shot(t, '11_affix_sheet');
    await t.tapAt(const Offset(500, 100)); // 시트 바깥(어두운 막)을 눌러 닫기
    await wait(t, 1000);
    await t.tap(find.byTooltip('접사 카드로 연습'));
    await wait(t, 2000);
    await shot(t, '12_affix_quiz');
    await t.pageBack();
    await wait(t, 1200);

    // 동사 형태 맵(2026-11-03)
    await t.tap(find.text('동사').first);
    await wait(t, 2000);
    await shot(t, '13_verb_list');
    await t.tap(find.byType(ListTile).at(1));
    await wait(t, 2000);
    await shot(t, '14_verb_map');

    await t.tap(rail('홈'));
    await wait(t, 800);
    await t.ensureVisible(find.text('절벽 단어').first);
    await wait(t, 500);
    await shot(t, '15_home_sections');
    await t.tap(find.text('절벽 단어').first);
    await wait(t, 2500);
    await shot(t, '16_cliff_words');

    await t.tap(rail('홈'));
    await wait(t, 800);
    await t.ensureVisible(find.text('키릴 문자').first);
    await wait(t, 500);
    await t.tap(find.text('키릴 문자').first);
    await wait(t, 1500);
    await shot(t, '18_alphabet');
    await t.tap(find.text('Өө').first);
    await wait(t, 2500);
    await shot(t, '19_letter_sheet');
    await t.tapAt(const Offset(20, 20));
    await wait(t, 800);
    await t.ensureVisible(find.text('키보드 연습').first);
    await wait(t, 500);
    await t.tap(find.text('키보드 연습').first);
    await wait(t, 2000);
    await shot(t, '20_keyboard');
    await t.tap(find.byTooltip('키보드 설정법'));
    await wait(t, 1500);
    await shot(t, '21_keyboard_guide');
    await t.tap(find.byIcon(Icons.close));
    await wait(t, 800);

    await t.tap(find.text('앱 소개').first);
    await wait(t, 1500);
    await shot(t, '17_about');

    await t.tap(rail('진행'));
    await wait(t, 1500);
    await shot(t, '08_progress_achievements');

    await t.tap(rail('프로필'));
    await wait(t, 1500);
    await shot(t, '09_profile');
    await t.ensureVisible(find.text('이용권').first);
    await wait(t, 500);
    await t.tap(find.text('이용권').first);
    await wait(t, 1500);
    await t.tap(find.text('1개월').first);
    await wait(t, 800);
    await shot(t, '22_paywall');
    await t.tapAt(const Offset(20, 20));
    await wait(t, 800);
  });
}
