// 토크버스 필수 회화 확인 컷(12-14) — 회화 첫 화면 맨 위 줄에 필수 5편과 「★ 필수」 뱃지.
// 실행: SHOT_OUT=<출력폴더> flutter drive --driver=test_driver/shots_driver.dart --target=integration_test/essential_shot_test.dart -d <아이폰 UDID>
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:mn_app/core/ui_lang.dart';
import 'package:mn_app/embed.dart';
import 'package:mn_app/screens/dialogue_screen.dart';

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
    await wait(t, 1800);
    await binding.takeScreenshot(name);
    await wait(t, 2500);
  }

  testWidgets('essential row', timeout: const Timeout(Duration(minutes: 10)), (t) async {
    await embedInit(standalone: true);
    await t.pumpWidget(embedApp());
    await wait(t, 3000);
    for (var i = 0; i < 20 && find.byType(NavigationBar).evaluate().isEmpty && find.byType(NavigationRail).evaluate().isEmpty; i++) {
      final later = find.textContaining('나중에');
      if (later.evaluate().isNotEmpty) await t.tap(later.first, warnIfMissed: false);
      await wait(t, 1500);
    }
    for (final lang in const ['ko', 'en']) {
      await UiLang.set(lang);
      await wait(t, 1500);
      t.state<NavigatorState>(find.byType(Navigator).first).push(MaterialPageRoute<void>(builder: (_) => const DialogueHomeScreen()));
      await wait(t, 4000);
      await t.ensureVisible(find.byKey(const ValueKey('essential-row')));
      await wait(t, 800);
      await shot(t, '01_essential_row_$lang');
      t.state<NavigatorState>(find.byType(Navigator).first).pop();
      await wait(t, 1000);
    }
  });
}
