import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/services/dialogue_service.dart';

/// 토크버스 필수 회화(uk 12-14) — 편 파일의 `series` 만 보고 맨 위 줄로 올린다. 서버 원고에서 `series` 를 빼면 주제 줄로 내려간다.
void main() {
  final files = Directory('assets/data/dialogues/R1').listSync(recursive: true).whereType<File>().where((f) => RegExp(r'tv_\d\d\.json$').hasMatch(f.path)).toList()
    ..sort((a, b) => a.path.split('/').last.compareTo(b.path.split('/').last));

  test('필수 10편: 태그·무료·14줄 안팎·몽골어 줄', () {
    expect(files.length, 10);
    for (final f in files) {
      final j = json.decode(f.readAsStringSync()) as Map<String, dynamic>;
      expect(j['series'], '토크버스 필수 회화', reason: f.path);
      expect(j['free'], isTrue);
      final turns = (j['turns'] as List).cast<Map<String, dynamic>>();
      expect(turns.length, inInclusiveRange(12, 16));
      for (final t in turns) {
        expect(RegExp(r'[А-Яа-яӨөҮүЁё]').hasMatch(t['tl'] as String), isTrue);
        expect((t['rd'] as String).isNotEmpty && (t['ko'] as String).isNotEmpty, isTrue, reason: '${j['id']} ${t['num']}');
      }
    }
  });

  test('series 가 있으면 맨 위 줄, 빼면 주제 줄로', () {
    final svc = DialogueService.instance;
    Map<String, dynamic> raw(File f) => json.decode(f.readAsStringSync()) as Map<String, dynamic>;
    svc.debugSetAll([for (final f in files) Dialogue.fromJson(raw(f))]);
    expect(svc.essentials.map((d) => d.id), [for (var i = 1; i <= 10; i++) 'tv_${i.toString().padLeft(2, '0')}']);
    expect(svc.list(region: 'R1', island: 'friends'), isEmpty);
    // 서버 원고에서 tv_02 의 series 를 뺀 판
    svc.debugSetAll([for (final f in files) Dialogue.fromJson(raw(f)..update('series', (v) => raw(f)['id'] == 'tv_02' ? '' : v))]);
    expect(svc.essentials.map((d) => d.id), isNot(contains('tv_02')));
    expect(svc.list(region: 'R1', island: 'friends').map((d) => d.id), contains('tv_02'));
  });
}
