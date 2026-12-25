import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/services/art_service.dart';

void main() {
  test('낱말 그림 — 낱말이 같을 때만, 순위가 같은 다른 낱말의 그림은 붙이지 않는다', () async {
    final art = ArtService.instance
      ..setForTest(json.encode({
        'base': 'https://x/art/',
        'items': [
          {'word': 'сүүтэй цай', 'rank': 30, 'key_512': 'tea.webp'}, // 낱말표 30위는 яах
        ],
      }));
    expect(await art.urlFor('сүүтэй цай'), 'https://x/art/tea.webp');
    expect(await art.urlFor('яах'), isNull);
    expect(art.urlForSync('яах'), isNull);
  });
}
