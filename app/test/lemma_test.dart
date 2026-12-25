import 'dart:convert';
import 'dart:io';

import 'package:csv/csv.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/cliff.dart';
import 'package:mn_app/data/mn_affixes.dart';
import 'package:mn_app/services/dialogue_service.dart';
import 'package:mn_app/services/word_lookup.dart';

void main() {
  test('cliff regions follow the official boundaries', () {
    expect([1, 49, 50, 71, 72, 185, 186, 522, 523, 1500].map(regionOf).toList(),
        ['R1', 'R1', 'R2', 'R2', 'R3', 'R3', 'R4', 'R4', 'R5', 'R5']);
  });

  test('lemma candidates reach dictionary forms', () {
    expect(lemmaCandidates('ирсэн'), contains('ирэх'));
    expect(lemmaCandidates('Солонгосоос'), contains('солонгос'));
    expect(lemmaCandidates('явна'), contains('явах'));
  });

  test('동사 어미를 뗀 어간은 같은 글자의 명사로 읽지 않는다(uk 12-26 WORDCHECK2 다)', () {
    for (final (w, base, wrong) in [
      ('гарсан', 'гарах', 'гар'), // 나가다 / 손
      ('хараад', 'харах', 'хар'), // 보다 / 검은
      ('хэлсэн', 'хэлэх', 'хэл'), // 말하다 / 혀
      ('ороорой', 'орох', 'ор'), // 들어가다 / 침대
      ('төрсөн', 'төрөх', 'төр'), // 태어나다 / 국가
      ('тавьсан', 'тавих', 'тавь'), // 놓다 / 쉰
      ('гомдоно', 'гомдох', 'гомдоох'),
    ]) {
      final c = lemmaCandidates(w);
      expect(c, contains(base), reason: w);
      if (c.contains(wrong)) expect(c.indexOf(base), lessThan(c.indexOf(wrong)), reason: w);
    }
    expect(lemmaCandidates('хөөх'), isNot(contains('хөх')));
    expect(lemmaCandidates('Сараа'), isNot(contains('сар')));
    expect(lemmaCandidates('гараас'), contains('гар')); // 격어미는 명사 어간 그대로
  });

  test('회화 칩 자료 — 표면형이 문장에 있고, 문장의 낱말이 빠지지 않았고, 기본형이 단어장에 있다', () {
    final words = {
      for (final r in const CsvToListConverter(eol: '\n', shouldParseNumbers: false).convert(File('assets/data/freq/mn_words.csv').readAsStringSync()).skip(1))
        '${r[1]}'.toLowerCase(),
    };
    var n = 0;
    final bad = <String>[];
    for (final f in Directory('assets/data/dialogues').listSync(recursive: true).whereType<File>().where((f) => f.path.endsWith('.json') && !f.path.endsWith('_meta.json'))) {
      final j = json.decode(f.readAsStringSync()) as Map<String, dynamic>;
      for (final d in (j['episodes'] ?? [j]) as List) {
        for (final m in d['turns'] as List) {
          final t = DialogueTurn.fromL1(m as Map<String, dynamic>);
          if (t.lemmas.isEmpty) continue; // 자료가 없는 줄은 앱이 접사 분석으로 만든다
          n++;
          final ws = splitWords(t.tl.replaceAll(RegExp(r'\{[a-z_]+\}'), '')).where((w) => w.length >= 2).toSet();
          final given = {for (final l in t.lemmas) l.$1};
          final missing = ws.difference(given).where((w) => w.length > 2 || !words.contains(w.toLowerCase()));
          final base = t.lemmas.where((l) => l.$2 != '-' && !words.contains(l.$2.toLowerCase()) && l.$2 != l.$1.toLowerCase());
          if (given.difference(ws).isNotEmpty || missing.isNotEmpty || base.isNotEmpty) bad.add('${d['id']}#${t.num} ${t.tl}');
        }
      }
    }
    expect(n, greaterThan(2000));
    expect(bad, isEmpty, reason: '${bad.take(10).join('\n')}\n→ python3 tools/lemma_data.py');
  });
}
