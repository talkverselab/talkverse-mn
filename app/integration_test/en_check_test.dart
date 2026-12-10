// 영어 화면 네 곳 확인(uk 12-10 EN_SCREEN_CHECK) — 화면 언어 영어로 언어감각·접사/동사·커리큘럼·키릴 문자를 찍는다.
// 실행: SHOT_DISPLAY=1 python3 tools/pane_shots.py <아이폰 UDID> <출력폴더> integration_test/en_check_test.dart
// 컷마다 화면에 남은 한글을 `HANGUL:<컷>:<글>` 로 찍는다(로그에서 grep).
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:mn_app/core/ui_lang.dart';
import 'package:mn_app/embed.dart';
import 'package:mn_app/screens/affix_screens.dart';
import 'package:mn_app/screens/alphabet_screen.dart';
import 'package:mn_app/screens/curriculum_screen.dart';
import 'package:mn_app/screens/grammar_lesson_screen.dart';
import 'package:mn_app/screens/sense_course_screen.dart';
import 'package:mn_app/screens/verb_map_screen.dart';
import 'package:mn_app/services/learner_prefs.dart';

void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  binding.framePolicy = LiveTestWidgetsFlutterBindingFramePolicy.fullyLive;
  final hangul = RegExp(r'[가-힣]');

  Future<void> wait(WidgetTester t, int ms) async {
    final end = DateTime.now().add(Duration(milliseconds: ms));
    while (DateTime.now().isBefore(end)) {
      await t.pump(const Duration(milliseconds: 100));
      await Future<void>.delayed(const Duration(milliseconds: 100));
    }
  }

  void scan(String name) {
    final seen = <String>{};
    for (final e in find.byType(RichText).evaluate()) {
      final s = (e.widget as RichText).text.toPlainText();
      if (hangul.hasMatch(s) && seen.add(s)) {
        // ignore: avoid_print
        print('HANGUL:$name:${s.replaceAll('\n', ' ')}');
      }
    }
  }

  Future<void> shot(WidgetTester t, String name) async {
    await wait(t, 1800);
    scan(name);
    // ignore: avoid_print
    print('SHOT:$name');
    await wait(t, 2500);
  }

  Future<void> step(String name, Future<void> Function() f) async {
    try {
      await f();
    } catch (e) {
      // ignore: avoid_print
      print('SKIP:$name $e');
    }
  }

  NavigatorState nav(WidgetTester t) => t.state<NavigatorState>(find.byType(Navigator).first);

  Future<void> back(WidgetTester t) async {
    for (final n in find.byType(Navigator).evaluate().toList().reversed) {
      final s = (n as StatefulElement).state as NavigatorState;
      while (s.canPop()) {
        s.pop();
        await wait(t, 400);
      }
    }
    await wait(t, 600);
  }

  Future<void> push(WidgetTester t, Widget w, {int ms = 3000}) async {
    nav(t).push(MaterialPageRoute<void>(builder: (_) => w));
    await wait(t, ms);
  }

  Future<void> down(WidgetTester t, double dy) async {
    await t.drag(find.byType(Scrollable).last, Offset(0, -dy));
    await wait(t, 800);
  }

  testWidgets('en check', timeout: const Timeout(Duration(minutes: 15)), (t) async {
    await embedInit(standalone: true);
    await LearnerPrefs.setName('Alex');
    await LearnerPrefs.setGender('m');
    await UiLang.set('en');
    await t.pumpWidget(embedApp());
    await wait(t, 3000);
    for (var i = 0; i < 20 && find.byType(NavigationBar).evaluate().isEmpty && find.byType(NavigationRail).evaluate().isEmpty; i++) {
      final later = find.textContaining(UiLang.tr('나중에'));
      final later2 = find.textContaining('나중에');
      if (later.evaluate().isNotEmpty) await t.tap(later.first, warnIfMissed: false);
      if (later2.evaluate().isNotEmpty) await t.tap(later2.first, warnIfMissed: false);
      final ok = find.textContaining('OK');
      if (ok.evaluate().isNotEmpty) await t.tap(ok.first, warnIfMissed: false);
      await wait(t, 1500);
    }
    await UiLang.set('en');
    await wait(t, 20000); // 영어 뜻풀이 묶음 받기
    await UiLang.set('en');
    await wait(t, 2000);

    // 1) 언어감각: 목록 + 회차 본문(위 · 아래)
    await step('sense', () async {
      await push(t, const SenseCourseScreen(), ms: 4000);
      await shot(t, '01_sense_list_en');
      await back(t);
      await push(t, const SenseLessonScreen(index: 0), ms: 5000);
      await shot(t, '02_sense_lesson_en');
      await down(t, 700);
      await shot(t, '03_sense_lesson_mid_en');
      await down(t, 900);
      await shot(t, '03b_sense_lesson_lower_en');
      await back(t);
    });
    // 2) 접사·동사 활용: 목록 + 항목 하나
    await step('affix', () async {
      await push(t, const AffixDictionaryScreen(), ms: 4000);
      await shot(t, '04_affix_list_en');
      await t.tap(find.byWidgetPredicate((w) => w.runtimeType.toString() == '_AffixRow').first);
      await wait(t, 2500);
      await shot(t, '05_affix_item_en');
      await back(t);
    });
    await step('verb', () async {
      await push(t, const VerbListScreen(), ms: 4000);
      await shot(t, '05b_verb_list_en');
      await t.tap(find.byType(ListTile).first);
      await wait(t, 2500);
      await shot(t, '05c_verb_map_en');
      await back(t);
    });
    await step('grammar', () async {
      await push(t, const GrammarHubScreen(), ms: 4000);
      await shot(t, '05d_grammar_hub_en');
      await back(t);
    });
    // 3) 커리큘럼
    await step('curriculum', () async {
      await push(t, const CurriculumScreen(), ms: 4000);
      await shot(t, '06_curriculum_en');
      await down(t, 800);
      await shot(t, '06b_curriculum_lower_en');
      await back(t);
    });
    // 4) 키릴 문자: 표 + 한 장
    await step('letters', () async {
      await push(t, const AlphabetScreen(), ms: 3000);
      await shot(t, '07_alphabet_en');
      await t.tap(find.byWidgetPredicate((w) => w.runtimeType.toString() == '_Cell').first);
      await wait(t, 2500);
      await shot(t, '08_letter_sheet_en');
      await back(t);
    });
    await UiLang.set('ko');
  });
}
