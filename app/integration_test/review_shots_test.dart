// 심사 준비용 화면 찍기(uk 공지 12-08) — 화면마다 'SHOT:<이름>' 을 찍고 호스트(tools/pane_shots.py)가 시뮬레이터 화면을 저장한다.
// 실행: python3 tools/pane_shots.py <아이폰 UDID> <출력폴더> integration_test/review_shots_test.dart
// 한 화면이 실패해도 다음 화면으로 넘어간다(실패는 'SHOTFAIL:<이름>' 줄).
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:mn_app/core/ui_lang.dart';
import 'package:mn_app/embed.dart';
import 'package:mn_app/screens/login_screen.dart';
import 'package:mn_app/screens/paywall_screen.dart';
import 'package:mn_app/screens/ui_lang_select_screen.dart';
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
    await wait(t, 2500);
    // ignore: avoid_print
    print('SHOT:$name');
    await wait(t, 2500);
  }

  String L(String ko) => UiLang.tr(ko);

  Future<bool> tapText(WidgetTester t, String text, {bool scroll = true, bool last = false}) async {
    var f = find.text(text);
    if (f.evaluate().isEmpty && scroll) {
      final s = find.byType(Scrollable);
      for (var i = 0; i < 12 && f.evaluate().isEmpty && s.evaluate().isNotEmpty; i++) {
        try {
          await t.drag(s.first, const Offset(0, -300));
        } catch (_) {}
        await wait(t, 400);
      }
    }
    if (f.evaluate().isEmpty && scroll) {
      final s = find.byType(Scrollable);
      for (var i = 0; i < 24 && f.evaluate().isEmpty && s.evaluate().isNotEmpty; i++) {
        try {
          await t.drag(s.first, const Offset(0, 300));
        } catch (_) {}
        await wait(t, 300);
      }
    }
    if (f.evaluate().isEmpty) throw StateError('화면에 「$text」 없음');
    final one = last ? f.last : f.first; // 홈에는 묶음 제목 「회화」와 메뉴 「회화」가 함께 있다 — 메뉴는 뒤쪽
    await t.ensureVisible(one);
    await wait(t, 300);
    await t.tap(one, warnIfMissed: false);
    await wait(t, 1800);
    return true;
  }

  Future<void> back(WidgetTester t) async {
    final nav = t.state<NavigatorState>(find.byType(Navigator).last);
    if (nav.canPop()) nav.pop();
    await wait(t, 1200);
  }

  Future<void> tab(WidgetTester t, String ko) async {
    final f = find.descendant(of: find.byType(NavigationBar), matching: find.text(L(ko)));
    final r = find.descendant(of: find.byType(NavigationRail), matching: find.text(L(ko)));
    final x = f.evaluate().isNotEmpty ? f : r;
    if (x.evaluate().isNotEmpty) await t.tap(x.first, warnIfMissed: false);
    await wait(t, 1500);
  }

  Future<void> step(WidgetTester t, String name, Future<void> Function() body) async {
    try {
      await body();
      await shot(t, name);
    } catch (e) {
      // ignore: avoid_print
      print('SHOTFAIL:$name $e');
    }
  }

  BuildContext ctx(WidgetTester t) => t.element(find.byType(Scaffold).first);

  Future<void> openEpisode(WidgetTester t, String island, String title) async {
    await tab(t, '홈');
    await tapText(t, L('회화'), last: true);
    await tapText(t, L(island));
    await tapText(t, L(title));
  }

  Future<void> run(WidgetTester t, String sfx, {bool full = true}) async {
    await tab(t, '홈');
    await step(t, '01_home_$sfx', () async {});
    if (full) {
      await step(t, '02_tab_learn_$sfx', () => tab(t, '학습'));
      await step(t, '03_tab_progress_$sfx', () => tab(t, '진행'));
      await step(t, '02c_topic_card_$sfx', () async { await tab(t, '학습'); await tapText(t, L('주제별 회화')); });
      await back(t);
      await step(t, '02b_curriculum_$sfx', () async { await tab(t, '홈'); await tapText(t, L('토크버스 커리큘럼')); });
      await back(t);
      await step(t, '04_tab_profile_$sfx', () => tab(t, '프로필'));
      await step(t, '04b_profile_bottom_$sfx', () async {
        final s = find.byType(Scrollable);
        for (var i = 0; i < 4; i++) { await t.drag(s.last, const Offset(0, -500)); await wait(t, 300); }
      });
      await step(t, '18b_paywall_from_profile_$sfx', () async {
        final s = find.byType(Scrollable);
        for (var i = 0; i < 6; i++) { await t.drag(s.last, const Offset(0, 500)); await wait(t, 200); }
        await tapText(t, L('이용권'), scroll: false);
      });
      await back(t);
      await step(t, '05_l0_sentences_$sfx', () async { await tab(t, '홈'); await tapText(t, L('자주 쓰는 문장')); });
      await back(t);
    }
    await step(t, '06_dialogue_list_$sfx', () async { await tab(t, '홈'); await tapText(t, L('회화'), last: true); });
    await step(t, '06b_dialogue_topic_$sfx', () => tapText(t, L('문화')));
    await back(t); await back(t);
    await step(t, '07_old_episode_art_$sfx', () => openEpisode(t, '문화', '스무 명에게 새해 인사'));
    await step(t, '07b_episode_lines_$sfx', () async {
      final s = find.byType(Scrollable);
      for (var i = 0; i < 2; i++) { await t.drag(s.last, const Offset(0, -500)); await wait(t, 300); }
    });
    await back(t); await back(t); await back(t);
    if (full) {
      await step(t, '08_new_episode_$sfx', () => openEpisode(t, '채팅', '오늘 왔다고?'));
      await back(t); await back(t); await back(t);
    }
    await step(t, '09_word_list_$sfx', () async { await tab(t, '홈'); await tapText(t, L('절벽 단어')); });
    await back(t);
    await step(t, '09b_word_weekday_$sfx', () async {
      await tab(t, '홈'); await tapText(t, L('절벽 단어'));
      await t.enterText(find.byType(TextField).first, 'даваа'); // 월요일
      await wait(t, 800);
      FocusManager.instance.primaryFocus?.unfocus(); // 자판이 낱말을 가리지 않게
      await wait(t, 1500);
    });
    await back(t);
    await step(t, '10_word_card_$sfx', () async { await tab(t, '홈'); await tapText(t, L('단어 카드')); });
    await back(t);
    if (full) {
      await step(t, '11_letters_$sfx', () async { await tab(t, '홈'); await tapText(t, L('키릴 문자')); });
      await back(t);
      await step(t, '12_language_sense_$sfx', () async { await tab(t, '홈'); await tapText(t, L('언어감각 익히기')); });
      await back(t);
      await step(t, '13_grammar_$sfx', () async { await tab(t, '홈'); await tapText(t, L('문법 레슨')); });
      await back(t);
      await step(t, '14_affix_$sfx', () async { await tab(t, '홈'); await tapText(t, L('접사')); });
      await back(t);
      await step(t, '15_verbs_$sfx', () async { await tab(t, '홈'); await tapText(t, L('동사')); });
      await back(t);
      await step(t, '16_keyboard_$sfx', () async { await tab(t, '홈'); await tapText(t, L('키보드 연습')); });
      await back(t);
      await step(t, '16b_keyboard_guide_$sfx', () async {
        await tab(t, '홈'); await tapText(t, L('키보드 연습'));
        await t.tap(find.byTooltip(L('키보드 설정법')).first, warnIfMissed: false);
        await wait(t, 1500);
      });
      await back(t); await back(t);
      await step(t, '17_ui_language_$sfx', () async {
        Navigator.of(ctx(t)).push(MaterialPageRoute<void>(builder: (_) => const UiLangSelectScreen()));
        await wait(t, 1500);
      });
      await back(t);
    }
    await step(t, '18_paywall_$sfx', () async { PaywallScreen.show(ctx(t)); await wait(t, 2000); });
    await step(t, '18c_paywall_bottom_$sfx', () async {
      final s = find.byType(Scrollable);
      for (var i = 0; i < 4; i++) { await t.drag(s.last, const Offset(0, -500)); await wait(t, 300); }
    });
    await back(t);
    if (full) {
      await step(t, '19_locked_episode_$sfx', () => openEpisode(t, '문화', '씨름 선수가 됐다'));
      await back(t); await back(t); await back(t); await back(t);
      await step(t, '20_login_$sfx', () async { LoginScreen.open(ctx(t)); await wait(t, 1500); });
      await back(t);
    }
  }

  testWidgets('review shots', timeout: const Timeout(Duration(minutes: 25)), (t) async {
    await embedInit(standalone: true);
    await LearnerPrefs.setName('Alex');
    await LearnerPrefs.setGender('m');
    await t.pumpWidget(embedApp()); // 새 설치(찍기 전에 앱을 지움) — 화면 언어를 미리 고르지 않는다
    await wait(t, 3000);
    if (find.textContaining('나중에').evaluate().isNotEmpty) await shot(t, '00_first_run_download_ko');
    // 그림 내려받기 화면(「나중에 — 앱 먼저 열기」)이 뜨면 넘긴다
    for (var i = 0; i < 20 && find.byType(NavigationBar).evaluate().isEmpty && find.byType(NavigationRail).evaluate().isEmpty; i++) {
      final later = find.textContaining('나중에');
      if (later.evaluate().isNotEmpty) await t.tap(later.first, warnIfMissed: false);
      await wait(t, 1500);
    }
    await wait(t, 2000);
    // 첫 실행: 내려받기 → 화면 언어 → 홈 (공통 수정 7번 — 기기 언어와 같은 말을 골라도 넘어가는지)
    if (find.byType(UiLangSelectScreen).evaluate().isNotEmpty) {
      await shot(t, '00b_first_run_language_ko');
      final ko = find.text('한국어');
      if (ko.evaluate().isNotEmpty) await t.tap(ko.first, warnIfMissed: false);
      await wait(t, 800);
      final ok = find.textContaining('OK');
      if (ok.evaluate().isNotEmpty) await t.tap(ok.first, warnIfMissed: false);
      await wait(t, 3000);
      // ignore: avoid_print
      print(find.byType(NavigationBar).evaluate().isNotEmpty || find.byType(NavigationRail).evaluate().isNotEmpty ? 'FIRSTRUN:home' : 'SHOTFAIL:first_run 화면 언어에서 홈으로 넘어가지 않음');
    } else {
      // ignore: avoid_print
      print('SHOTFAIL:first_run 화면 언어 고르기가 뜨지 않음');
      await UiLang.set('ko');
    }
    await run(t, 'ko');
    await UiLang.set('en');
    await wait(t, 20000); // 영어 뜻풀이 묶음을 받을 시간
    await UiLang.set('en'); // 받은 묶음은 다음에 읽을 때부터 쓰인다
    await wait(t, 2000);
    await run(t, 'en', full: false);
    await step(t, '18b_paywall_from_profile_en', () async { await tab(t, '프로필'); await tapText(t, L('이용권'), scroll: false); });
    await step(t, '18d_paywall_from_profile_bottom_en', () async {
      final s = find.byType(Scrollable);
      for (var i = 0; i < 4; i++) { await t.drag(s.last, const Offset(0, -500)); await wait(t, 300); }
    });
    await back(t);
    await step(t, '02_tab_learn_en', () => tab(t, '학습'));
    await step(t, '03_tab_progress_en', () => tab(t, '진행'));
    await step(t, '02c_topic_card_en', () async { await tab(t, '학습'); await tapText(t, L('주제별 회화')); });
    await back(t);
    await step(t, '08_new_episode_en', () => openEpisode(t, '채팅', '오늘 왔다고?'));
    await back(t); await back(t); await back(t);
    await UiLang.set('ko');
  });
}
