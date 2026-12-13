import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/data/entitlement.dart';
import 'package:mn_app/data/purchase.dart';
import 'package:mn_app/services/curriculum_service.dart';
import 'package:mn_app/services/dialogue_service.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 이용권 잠금 경계(PAYWALL_SPEC §2·§5): 1단계 열림 · 2단계 잠김 · 이용권 있으면 열림.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  SharedPreferences.setMockInitialValues({});
  tearDown(() => Purchase.owned.value = const {});

  test('묶음 커리큘럼 rev 2: 1단계만 무료, 문법 2스텝·언어감각 S5 까지 무료', () async {
    await DialogueService.instance.ensureLoaded();
    final raw = json.decode(File('assets/data/curriculum_mn.json').readAsStringSync()) as Map<String, dynamic>;
    expect(raw['rev'], greaterThanOrEqualTo(2));
    CurriculumStages.instance.setForTest(raw);
    final svc = CurriculumService.instance;
    expect(svc.levelFree('1'), isTrue);
    expect(svc.levelFree('2'), isFalse);
    expect(svc.levelFree('3'), isFalse);
    expect(Entitlement.grammarStepFree(1), isTrue);
    expect(Entitlement.grammarStepFree(2), isFalse);
    expect(Entitlement.senseLevelFree(4), isTrue);
    expect(Entitlement.senseLevelFree(5), isFalse);
    // 무료 회화 = 편 파일의 free: L1 절반 · L2·L3 다섯 편씩(2026-12-03)
    // 토크버스 필수 회화(series, 12-14)는 이 규칙 밖 — 모두 무료
    List<Dialogue> regular(String r) => DialogueService.instance.list(region: r).where((d) => !d.essential).toList();
    int free(String r) => regular(r).where(Entitlement.dialogueFree).length;
    expect(free('R1'), regular('R1').length ~/ 2);
    expect(DialogueService.instance.essentials.every(Entitlement.dialogueFree), isTrue);
    expect(free('R2'), 5);
    expect(free('R3'), 5);
    // 잠금은 편을 여는 화면에서: 무료 표시가 없는 편은 1단계에 들어 있어도 잠긴다. 이용권이 있으면 열린다.
    final paid = DialogueService.instance.list(region: 'R1').firstWhere((d) => !d.free);
    // 정규과정은 열 수 있는 편만 센다 — 이용권이 없으면 잠긴 편이 단계 목록에서 빠지고, 사면 전편이 들어온다
    final open1 = svc.levelList('1').length;
    expect(svc.levelList('1').every((d) => d.free), isTrue);
    final c = Course('t', [paid.id, svc.levelList('1').first.id], practiced: [svc.levelList('1').first.id]);
    expect(svc.courseOpen(c).length, 1);
    expect(svc.examReady(c), isTrue);
    expect(Entitlement.dialogueLocked(paid), isTrue);
    expect(Entitlement.dialogueLocked(DialogueService.instance.list(region: 'R1').firstWhere((d) => d.free)), isFalse);
    Purchase.owned.value = {'lang_mn_life': 0};
    expect(Entitlement.dialogueLocked(paid), isFalse);
    expect(svc.levelList('1').length, greaterThan(open1));
    expect(svc.examReady(c), isFalse);
    Purchase.owned.value = const {};
  });

  test('이용권: 몽골어·종합은 열림, 다른 언어·기한 지난 구독은 안 열림', () {
    expect(Entitlement.premium, isFalse);
    Purchase.owned.value = {'lang_kk_life': 0};
    expect(Entitlement.premium, isFalse);
    Purchase.owned.value = {'lang_mn_1m': DateTime.now().subtract(const Duration(days: 1)).millisecondsSinceEpoch};
    expect(Entitlement.premium, isFalse);
    Purchase.owned.value = {'lang_mn_life': 0};
    expect(Entitlement.premium, isTrue);
    Purchase.owned.value = {'all_1y': DateTime.now().add(const Duration(days: 30)).millisecondsSinceEpoch};
    expect(Entitlement.premium, isTrue);
  });

  test('서버 free 값을 따른다(없으면 1단계만)', () {
    CurriculumStages.instance.setForTest({
      'rev': 3,
      'freeSteps': 3,
      'freeSenseLevels': 2,
      'stages': [
        {'n': 1, 'dialogueIds': <String>[]},
        {'n': 2, 'free': true, 'dialogueIds': <String>[]},
        {'n': 3, 'dialogueIds': <String>[]},
      ],
    });
    final svc = CurriculumService.instance;
    expect([svc.levelFree('1'), svc.levelFree('2'), svc.levelFree('3')], [true, true, false]);
    expect(Entitlement.grammarStepFree(2), isTrue);
    expect(Entitlement.senseLevelFree(1), isTrue);
    CurriculumStages.instance.setForTest(json.decode(File('assets/data/curriculum_mn.json').readAsStringSync()) as Map<String, dynamic>);
  });
}
