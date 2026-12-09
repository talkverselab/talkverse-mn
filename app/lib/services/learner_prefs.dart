import 'package:flutter/foundation.dart';
import '../core/prefs.dart';
import '../core/ui_lang.dart';

/// 학습자 프로필(「나」) — 2026-11-02 사용자 지시 "성별이 정해지면 나가 나오는 거니까".
/// 회화의 화자 A = 학습자. 성별 → A 의 목소리(나중엔 장면 그림의 A 도), 이름 → `{name}` 자리.
class LearnerPrefs {
  LearnerPrefs._();
  static const _kName = 'learner_name';
  static const _kGender = 'learner_gender'; // male | female

  static final ValueNotifier<String> name = ValueNotifier('');
  static final ValueNotifier<String> gender = ValueNotifier('male');

  static Future<void> load() async {
    final p = await Prefs.getInstance();
    name.value = p.getString(_kName) ?? '';
    gender.value = p.getString(_kGender) ?? 'male';
  }

  static Future<void> setName(String v) async {
    name.value = v.trim();
    (await Prefs.getInstance()).setString(_kName, name.value);
  }

  static Future<void> setGender(String v) async {
    gender.value = v == 'female' ? 'female' : 'male';
    (await Prefs.getInstance()).setString(_kGender, gender.value);
  }

  static bool get isFemale => gender.value == 'female';

  /// 화자 코드 → 목소리 성별. A = 학습자(프로필), C = 남성 조연, 그 밖(B·D) = 여성.
  static String voiceGender(String speaker) => speaker == 'A' ? gender.value : (speaker == 'C' ? 'male' : 'female');

  /// 본문의 `{name}` 치환. 이름이 없으면 자리표시 「○○」.
  static String fill(String text, {bool ko = false}) {
    if (!text.contains('{')) return text;
    final n = ko ? displayName() : tlName();
    return text
        .replaceAll('{name}', n)
        .replaceAll('{country}', ko ? '한국' : 'Солонгос')
        .replaceAll('{city}', ko ? '서울' : 'Сөүл')
        .replaceAll('{lang}', ko ? '한국어' : 'солонгос хэл');
  }

  /// 기본 이름(이름을 안 넣었거나 「Alex」) — uk 12-09 05:50: 빈칸 기호를 남기지 않는다.
  static bool get _isDefault => name.value.isEmpty || name.value.toLowerCase() == 'alex' || name.value == '알렉스';

  /// 몽골어 줄 안의 이름 — 몽골어 글자로(「Би Алекс.」).
  static String tlName() => _isDefault ? 'Алекс' : name.value;

  /// 화면 언어 쪽 이름(한국어 뜻 줄·말한 사람 꼬리표) — 한국어 화면이면 「알렉스」, 그 밖은 「Alex」.
  /// 한국어 뜻 줄은 다른 화면 언어에서 번역 틀에 걸리므로 그때는 라틴 글자로 둔다.
  static String displayName() => _isDefault ? (UiLang.code == 'ko' ? '알렉스' : 'Alex') : name.value;
}
