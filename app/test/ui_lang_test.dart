import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/l10n.dart';

void main() {
  test('화면 언어 29개 — 한국어 + 번역 28개, 12-13 추가 8개는 끝에, 아랍어·페르시아어만 RTL', () {
    final codes = [for (final l in UiLang.langs) l.$1];
    expect(codes.length, 29);
    expect(codes.first, 'ko');
    expect(codes, isNot(contains('mn'))); // 가르치는 몽골어는 화면 언어가 아니다
    expect(codes, containsAll(['en', 'ja', 'zh-Hant', 'kk', 'uz', 'nl']));
    expect(codes.skip(21).toList(), ['zh-Hans', 'ru', 'tr', 'pl', 'hu', 'el', 'ar', 'fa']);
    expect(codes.where(UiLang.isRtl).toList(), ['ar', 'fa']);
    expect(codes.toSet().length, codes.length);
    expect(arrowFwd, '→'); // 기본 한국어 화면
  });
}
