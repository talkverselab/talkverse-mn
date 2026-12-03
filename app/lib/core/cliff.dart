/// 몽골어 절벽 값 — 코드 한 곳(단어 화면·앱 소개가 함께 쓴다).
/// 2026-11-03 재산출: 누적 55/60/70/80%에 처음 닿는 순위. 격접사·어미는 각각 한 토큰, 용언은 기본형.
/// 단어 목록이 1,500개라 R5 는 1,500위에서 끊는다(일본어앱 2,000 대신 — 1,500개 누적 89.2%).
const List<int> kCliffs = [49, 71, 185, 522];
const int kWordCap = 1500;
const double kWordCapPct = 89.2;
const int kUnit = 20;

/// 화면 이름: 절벽 구간 R1~R5 → L0·L0·L1·L2·L3 — 앞 두 구간을 L0 하나로 보여 준다(사용자 12-03, uk 공지).
/// 내부 키(R1~R5·편 id·경로·열람 기록 page id·학습 기록)는 그대로, 글자와 묶음만. 화면에서 구간을 고를 때는 [cliffGroup] 으로 R2 를 R1 에 묶는다.
const List<String> kCliffNames = ['L0', 'L0', 'L1', 'L2', 'L3'];
const List<String> kCliffGroups = ['R1', 'R3', 'R4', 'R5'];
String cliffGroup(String region) => region == 'R2' ? 'R1' : region;
String cliffLabel(String region) {
  final n = region.startsWith('R') ? int.tryParse(region.substring(1)) : null;
  return n != null && n >= 1 && n <= kCliffNames.length ? kCliffNames[n - 1] : region;
}

/// 화면 이름: 회화 단계 내부 키 R1~R4 → L1~L4(번호 그대로, 절벽 구간과 다른 대응). 옛 이야기(내부 키 `L1`)는 이름만 보이게 빈 글자.
String talkLabel(String region) => region.startsWith('R') ? 'L${region.substring(1)}' : '';

/// 화면 이름: 언어감각 급 id L1~L10 → S1~S10(S = 세션). 내부 id 는 그대로.
String senseLabel(String id) => id.startsWith('L') ? 'S${id.substring(1)}' : id;

String regionOf(int rank) {
  for (var i = 0; i < kCliffs.length; i++) {
    if (rank <= kCliffs[i]) return 'R${i + 1}';
  }
  return 'R5';
}
