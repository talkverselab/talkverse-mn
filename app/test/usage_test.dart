import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/cliff.dart';
import 'package:mn_app/data/entitlement.dart';
import 'package:mn_app/screens/sense_course_screen.dart';
import 'package:mn_app/services/curriculum_service.dart';
import 'package:mn_app/services/dialogue_service.dart';
import 'package:mn_app/services/usage.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  SharedPreferences.setMockInitialValues({});

  test('화면 이름: 절벽 L0A~L3 · 회화 L1~L4 · 언어감각 S', () {
    expect(['R1', 'R2', 'R3', 'R4', 'R5', 'C'].map(cliffLabel), ['L0A', 'L0B', 'L1', 'L2', 'L3', 'C']);
    expect(['R1', 'R3', 'L1'].map(talkLabel), ['L1', 'L3', '']);
    expect(senseLabel('L10'), 'S10');
  });

  test('화면 목록 = 앱의 ID·잠금과 같다', () async {
    final j = json.decode(File('tool/usage_catalog.json').readAsStringSync()) as Map<String, dynamic>;
    final tier = {for (final p in (j['pages'] as List).cast<Map<String, dynamic>>()) p['page'] as String: p['tier'] as String};
    await DialogueService.instance.ensureLoaded();
    CurriculumStages.instance.setForTest(json.decode(File('assets/data/curriculum_mn.json').readAsStringSync()) as Map<String, dynamic>);
    for (final d in DialogueService.instance.all) {
      expect(tier[d.id], Entitlement.dialogueFree(d) ? 'free' : 'pro', reason: d.id);
    }
    final levels = (await SenseCourse.load())['levels'] as List;
    for (var i = 0; i < levels.length; i++) {
      for (final ls in (levels[i] as Map)['lessons'] as List) {
        expect(tier['sense/${(ls as Map)['id']}'], Entitlement.senseLevelFree(i) ? 'free' : 'pro');
      }
    }
    expect(tier['grammar/lesson1'], 'free');
  });

  test('환불 기준 문구 — 숫자는 한 곳', () {
    expect(Usage.refundLine(), contains('${Usage.refundCutPct}%'));
    expect(Usage.refundLine(40), contains('40%'));
  });
}
