import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/screens/l0_course_screen.dart';
import 'package:mn_app/widgets/l0_map.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// L0 「자주 쓰는 문장」 — 원고 꼴, 하루 20문장·누적 복습, 칭찬만, 좁은 칸 넘침.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  setUp(() => SharedPreferences.setMockInitialValues({}));
  // 원고 읽기는 정적 Future 로 남는다 — 위젯 테스트(가짜 시계) 안에서 처음 만들면 다음 테스트에서 끝나지 않으니 먼저 읽어 둔다
  setUpAll(() async {
    await L0Data.load();
    await L0Place.load();
    await L0Bundle.load();
  });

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

  test('지도 묶음: 200문장이 한 번씩, 장소 id 는 map_places 에 있고 핀 자리는 0~1', () {
    final b = (json.decode(File('assets/data/sentences/mn_l0_bundles.json').readAsStringSync())['sets'] as List).cast<Map<String, dynamic>>();
    final places = {for (final p in (json.decode(File('assets/data/map_places.json').readAsStringSync())['places'] as List)) p['id']: p};
    final ids = [for (final x in b) ...(x['ids'] as List)];
    expect(ids.length, 200);
    expect(ids.toSet().length, 200);
    for (final x in b) {
      expect(places.containsKey(x['place']), isTrue, reason: '${x['id']}');
    }
    for (final p in places.values) {
      expect((p['ix'] as num) > 0 && (p['ix'] as num) < 1 && (p['iy'] as num) > 0 && (p['iy'] as num) < 1, isTrue);
    }
  });

  for (final w in const [300.0, 390.0, 540.0]) {
    testWidgets('지도 핀 → 장소 묶음 → 묶음 문장, 폭 $w', (t) async {
      t.view.physicalSize = Size(w, 2400);
      t.view.devicePixelRatio = 1;
      addTearDown(t.view.reset);
      await t.pumpWidget(const MaterialApp(home: L0CourseScreen()));
      for (var i = 0; i < 200 && find.byKey(const ValueKey('l0-pin-store')).evaluate().isEmpty; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
        await t.pump();
      }
      expect(t.takeException(), isNull);
      // 핀은 44 이상(외부 리뷰)
      final size = t.getSize(find.byKey(const ValueKey('l0-pin-store')));
      expect(size.width >= 44 && size.height >= 44, isTrue, reason: '$size');
      await t.tap(find.byKey(const ValueKey('l0-pin-store')));
      await t.pumpAndSettle();
      await t.tap(find.byKey(const ValueKey('l0-set-shop')));
      for (var i = 0; i < 100 && find.text('Энэ хэд вэ?').evaluate().isEmpty; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
        await t.pump();
      }
      expect(find.text('Энэ хэд вэ?'), findsOneWidget);
      expect(t.takeException(), isNull);
    });
  }

  for (final w in const [300.0, 390.0]) {
    testWidgets('목록 → 2일차 → 누적 복습 한 문장, 폭 $w', (t) async {
      t.view.physicalSize = Size(w, 2400);
      t.view.devicePixelRatio = 1;
      addTearDown(t.view.reset);
      await t.pumpWidget(const MaterialApp(home: L0CourseScreen()));
      for (var i = 0; i < 200 && find.byKey(const ValueKey('l0-day2')).evaluate().isEmpty; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
        await t.pump();
      }
      expect(t.takeException(), isNull);
      await t.ensureVisible(find.byKey(const ValueKey('l0-day2')));
      await t.pump();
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
