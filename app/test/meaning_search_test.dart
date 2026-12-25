import 'dart:convert';
import 'dart:io';

import 'package:drift/native.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/theme.dart';
import 'package:mn_app/core/ui_lang.dart';
import 'package:mn_app/data/db/app_database.dart';
import 'package:mn_app/data/db/seed_loader.dart';
import 'package:mn_app/embed.dart';
import 'package:mn_app/screens/word_freq_screen.dart';
import 'package:mn_app/services/chunk_index_service.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 뜻으로 찾기는 고른 화면 언어의 뜻에서도 된다(uk 12-26 WORDCHECK2 자).
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final base = Directory.systemTemp.createTempSync('meaning_search');
  final dir = Directory('${base.path}/mn')..createSync();
  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => base.path);
    final tr = <String, dynamic>{};
    final files = Directory('../data/i18n/content_tr/en').listSync().whereType<File>().where((f) => f.path.endsWith('.json')).toList()
      ..sort((a, b) => a.path.compareTo(b.path));
    for (final f in files) {
      tr.addAll(json.decode(f.readAsStringSync()) as Map<String, dynamic>);
    }
    File('${dir.path}/i18n_content_en.json').writeAsStringSync(json.encode({'s': tr, 't': []}));
    appDb = AppDatabase.forTesting(NativeDatabase.memory());
    await SeedLoader(appDb).seedWordsOnly();
    await UiLang.set('en');
  });
  tearDownAll(() async {
    await UiLang.set('ko');
    base.deleteSync(recursive: true);
  });

  testWidgets('단어장: 영어 화면에서 water 로 ус 를 찾는다', (t) async {
    t.view.devicePixelRatio = 1;
    t.view.physicalSize = const Size(390, 900);
    addTearDown(t.view.reset);
    await t.pumpWidget(MaterialApp(theme: AppTheme.light(), home: const WordFreqScreen()));
    Future<void> settle() async {
      for (var i = 0; i < 8; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 250)));
        await t.pump();
      }
    }

    await settle();
    await t.enterText(find.byType(TextField), 'Water');
    await settle();
    final unit = find.byType(ExpansionTile);
    if (find.text('ус').evaluate().isEmpty && unit.evaluate().isNotEmpty) {
      await t.tap(unit.first);
      await settle();
    }
    expect(find.text('ус'), findsWidgets);
    t.takeException();
  });

  test('청크 검색: 영어 뜻으로 문장을 찾는다', () async {
    final svc = ChunkIndexService.instance;
    await svc.ensureLoaded();
    expect(svc.all, isNotEmpty);
    final hits = svc.search('Friend');
    expect(hits, isNotEmpty);
    expect(hits.last.sentences.every((s) => UiLang.tr(s.ko).toLowerCase().contains('friend')), isTrue);
  });
}
