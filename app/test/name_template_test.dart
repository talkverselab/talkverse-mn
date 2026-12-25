import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/ui_lang.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 이름이 든 문장(「{0}의 방」)이 고른 화면 언어로 나온다 — 영어 뜻풀이가 먼저 읽혀도(uk 12-26).
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final base = Directory.systemTemp.createTempSync('name_tpl');
  final dir = Directory('${base.path}/mn')..createSync(); // dataDir() 자리
  setUpAll(() {
    SharedPreferences.setMockInitialValues({});
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => base.path);
  });
  tearDownAll(() => base.deleteSync(recursive: true));

  void content(String c, List<List<String>> t) =>
      File('${dir.path}/i18n_content_$c.json').writeAsStringSync(json.encode({'s': <String, String>{}, 't': t}));

  /// 번역 원고의 이름 틀 {한국어: 번역}
  Map<String, String> names(String c) => {
        for (final f in Directory('../data/i18n/content_tr/$c').listSync().whereType<File>().where((f) => f.path.endsWith('.json')))
          for (final e in (json.decode(f.readAsStringSync()) as Map<String, dynamic>).entries)
            if (e.key.contains('{name}') && '${e.value}'.isNotEmpty) e.key: '${e.value}',
      };

  final codes = [for (final l in UiLang.langs) if (l.$1 != 'ko') l.$1];

  test('뜻풀이 묶음의 틀은 고른 언어가 영어보다 먼저다', () async {
    content('en', [['{0}의 시험 방', "{0}'s test room"], ['{0}의 영어만 있는 방', "{0}'s English room"]]);
    content('de', [['{0}의 시험 방', 'Testzimmer von {0}']]);
    await UiLang.set('de');
    expect(UiLang.tr('Mina의 시험 방'), 'Testzimmer von Mina');
    expect(UiLang.tr('Mina의 영어만 있는 방'), "Mina's English room"); // 없으면 영어
    expect(UiLang.tr('3단계'), isNot(contains('단계')));
  });

  test('모든 화면 언어에서 이름이 든 회화 문장이 그 언어로 나온다', () async {
    expect(codes.length, 20);
    final en = names('en');
    expect(en, isNotEmpty);
    for (final c in codes) {
      // 뜻풀이는 영어만 받아진 상태 — 깔린 앱처럼 화면 문구 묶음의 틀만으로도 나와야 한다
      for (final f in dir.listSync().whereType<File>()) {
        if (f.path.contains('i18n_content_')) f.deleteSync();
      }
      content('en', [for (final e in en.entries) [e.key.replaceAll('{name}', '{0}'), e.value.replaceAll('{name}', '{0}')]]);
      await UiLang.set(c);
      final own = names(c);
      expect(own.keys.toSet(), en.keys.toSet(), reason: c);
      own.forEach((ko, tr) => expect(UiLang.tr(ko.replaceAll('{name}', 'Mina')), tr.replaceAll('{name}', 'Mina'), reason: '$c $ko'));
    }
  });
}
