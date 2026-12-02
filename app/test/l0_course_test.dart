import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/screens/l0_course_screen.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// L0 「자주 쓰는 문장」 — 원고 꼴, 하루 20문장·누적 복습, 칭찬만, 좁은 칸 넘침.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUp(() => SharedPreferences.setMockInitialValues({}));

  test('원고: 200문장 = 20 × 10일, id 겹침 없음, 칸이 다 있다', () {
    final j = json.decode(File('assets/data/sentences/mn_l0.json').readAsStringSync()) as Map<String, dynamic>;
    final ss = (j['sentences'] as List).cast<Map<String, dynamic>>();
    expect(ss.length, 200);
    expect((j['days'] as List).length, 10);
    expect({for (final s in ss) s['id']}.length, 200);
    for (var d = 1; d <= 10; d++) {
      expect(ss.where((s) => s['day'] == d).length, 20);
    }
    for (final s in ss) {
      expect(RegExp(r'[А-Яа-яӨөҮүЁё]').hasMatch(s['tl'] as String), isTrue);
      expect((s['rd'] as String).isNotEmpty && (s['ko'] as String).isNotEmpty, isTrue, reason: '${s['id']}');
    }
  });

  test('누적 복습 범위와 칭찬 — 꾸짖는 말 없음', () async {
    final (_, all) = await L0Data.load();
    expect(L0Data.dayCount(all), 10);
    expect(L0Data.reviewOf(all, 1), isEmpty);
    expect(L0Data.reviewOf(all, 3).length, 40);
    expect(L0Data.newOf(all, 3).first.n, 1);
    expect(L0Cheer.rate(0, 9), isNull);
    expect(L0Cheer.rate(0, 12), contains('10%'));
    expect(L0Cheer.rate(10, 15), isNull);
    final first = await L0Cheer.record(30, now: DateTime(2026, 12, 2));
    expect(first.length, 2);
    final next = await L0Cheer.record(30, now: DateTime(2026, 12, 3));
    expect(next.single, contains('2일째'));
  });

  for (final w in const [300.0, 390.0]) {
    testWidgets('목록 → 2일차 → 누적 복습 한 문장, 폭 $w', (t) async {
      t.view.physicalSize = Size(w, 2400);
      t.view.devicePixelRatio = 1;
      addTearDown(t.view.reset);
      await t.pumpWidget(const MaterialApp(home: L0CourseScreen()));
      for (var i = 0; i < 60 && find.byKey(const ValueKey('l0-day2')).evaluate().isEmpty; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
        await t.pump();
      }
      expect(t.takeException(), isNull);
      await t.tap(find.byKey(const ValueKey('l0-day2')));
      for (var i = 0; i < 60 && find.byKey(const ValueKey('l0-review')).evaluate().isEmpty; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
        await t.pump();
      }
      expect(find.text('먼저 누적 복습 · 20문장'), findsOneWidget);
      expect(t.takeException(), isNull);
    });
  }
}
