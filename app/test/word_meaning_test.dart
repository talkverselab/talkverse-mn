import 'dart:convert';
import 'dart:io';

import 'package:csv/csv.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/ui_lang.dart';
import 'package:mn_app/data/mn_letters.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 화면에 나올 낱말 뜻 = 낱말 뜻 번역(uk 12-26 WORDCHECK2 가·나) — 모든 화면 언어, 모든 낱말.
/// 화면 문구 번역(회사 → Office)이 끼어들거나, 옮긴 글자를 다시 찾거나, 한국어가 남으면 걸린다.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final base = Directory.systemTemp.createTempSync('word_meaning');
  final dir = Directory('${base.path}/mn')..createSync();
  setUpAll(() {
    SharedPreferences.setMockInitialValues({});
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => base.path);
  });
  tearDownAll(() => base.deleteSync(recursive: true));

  final han = RegExp('[가-힣]');

  test('짧은 뜻은 먼저 옮긴 뒤 자른다', () async {
    await UiLang.set('ko');
    expect(UiLang.trWordShort('있다/이다'), '있다');
    expect(UiLang.trWordShort('눈(신체/감각)/시력'), '눈(신체/감각)');
    expect(UiLang.trWordShort('(그)것은·주제 첨사'), '(그)것은');
  });

  test('모든 화면 언어에서 낱말 뜻이 낱말 번역 그대로 나온다', () async {
    final kos = <String>{
      for (final r in const CsvToListConverter(eol: '\n', shouldParseNumbers: false).convert(File('assets/data/freq/mn_words.csv').readAsStringSync()).skip(1)) '${r[3]}',
      for (final t in json.decode(File('assets/data/vocab/travel_words.json').readAsStringSync())['themes'])
        for (final s in t['sections'])
          for (final w in s['words']) '${w['ko']}',
      for (final l in kMnLetters) if (l.exampleKo.isNotEmpty) l.exampleKo,
    };
    expect(kos.length, greaterThan(1300));
    final ui = (json.decode(File('../data/i18n/ui_src.json').readAsStringSync())['s'] as List).toSet();
    final bad = <String>[];
    for (final code in [for (final l in UiLang.langs) l.$1]) {
      if (code == 'ko') continue;
      // 서버 묶음과 같은 차례로 합친다: 이름순, 뒤가 이김. 화면 문구와 같은 열쇠는 words.json 것만 실린다.
      final tr = <String, String>{};
      final files = Directory('../data/i18n/content_tr/$code').listSync().whereType<File>().where((f) => f.path.endsWith('.json')).toList()
        ..sort((a, b) => a.path.compareTo(b.path));
      for (final f in files) {
        (json.decode(f.readAsStringSync()) as Map<String, dynamic>).forEach((k, v) {
          if ('$v'.isNotEmpty && (!ui.contains(k) || f.path.endsWith('words.json'))) tr[k] = '$v';
        });
      }
      File('${dir.path}/i18n_content_$code.json').writeAsStringSync(json.encode({'s': tr, 't': []}));
      await UiLang.set(code);
      for (final ko in kos) {
        final want = tr[ko], got = UiLang.trWord(ko);
        if (want == null) {
          bad.add('$code 「$ko」 낱말 번역 없음 → $got');
        } else if (got != want || UiLang.tr(got) != got || han.hasMatch(got) || !want.startsWith(UiLang.trWordShort(ko))) {
          bad.add('$code 「$ko」 $want ≠ $got / ${UiLang.tr(got)} / ${UiLang.trWordShort(ko)}');
        }
      }
    }
    expect(bad, isEmpty, reason: bad.take(20).join('\n'));
  });
}
