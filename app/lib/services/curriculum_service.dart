import '../data/entitlement.dart';
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart' show rootBundle;

import '../core/embed_env.dart';

import '../core/prefs.dart';
import 'dialogue_service.dart';

/// 토크버스 커리큘럼 — 일본어앱 기준 구현(ja ceb91c3)을 옮김. 전 언어 공통 기준(`~/talkverse/CURRICULUM_SPEC.md`, 2026-11-22).
///
/// 회화 레벨(R0~R4, 몽골어앱은 편이 있는 R1~R3 — 옛 이야기 L1 은 넣지 않음)에서 학습자가 다이얼로그 3·5·10편을 골라 코스로 묶고 → 편마다 듣기·확인 문제 → 코스 시험 80% 이상이면 통과.
/// 틀린 문제·연습한 줄은 간격 반복(1일 → 3일 → 7일) 복습 대기열에. 하루 목표(새 편 1·2·3 + 복습)와 연속 일수.
/// 저장 = 기기(`curriculum_v1`, 키 이름은 전 언어 같게 — Prefs 가 언어 접두를 붙인다). 서버 동기화는 나중에 uk 가 붙인다.

/// 간격 반복 간격(일). 맞히면 다음 간격, 틀리면 처음(1일)으로. 마지막(7일)을 맞히면 대기열에서 졸업.
const kReviewSteps = [1, 3, 7];

/// 통과 기준(%) — 사용자 원문 「80% 이상이 넘으면 코스가 넘어가고」.
const kPassPercent = 80;

/// 점수 = 정답 수 / 문제 수, 소수점 버림.
int scorePercent(int correct, int total) => total <= 0 ? 0 : (correct * 100) ~/ total;
bool isPass(int correct, int total) => scorePercent(correct, total) >= kPassPercent;

String ymd(DateTime d) => '${d.year.toString().padLeft(4, '0')}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';
DateTime parseYmd(String s) {
  final p = s.split('-').map(int.parse).toList();
  return DateTime(p[0], p[1], p[2]);
}
String addDays(String day, int n) {
  final d = parseYmd(day);
  return ymd(DateTime(d.year, d.month, d.day + n));
}

/// 복습 한 줄. lineId = `<편id>#<턴번호>`.
class ReviewItem {
  final String lineId;
  String due; // yyyy-MM-dd
  int step; // kReviewSteps 의 몇 번째 간격까지 왔나
  ReviewItem(this.lineId, this.due, this.step);
  factory ReviewItem.fromJson(Map j) => ReviewItem('${j['lineId']}', '${j['due']}', (j['step'] as num?)?.toInt() ?? 0);
  Map<String, dynamic> toJson() => {'lineId': lineId, 'due': due, 'step': step};
  String get dialogueId => lineId.split('#').first;
  int get turn => int.tryParse(lineId.split('#').last) ?? 0;
}

class Course {
  final String id;
  final List<String> dialogueIds;
  final List<String> practiced;
  final List<int> examScores;
  String? passedAt;
  Course(this.id, this.dialogueIds, {List<String>? practiced, List<int>? examScores, this.passedAt})
      : practiced = practiced ?? [],
        examScores = examScores ?? [];
  factory Course.fromJson(Map j) => Course(
        '${j['id']}',
        [for (final x in (j['dialogueIds'] as List? ?? const [])) '$x'],
        practiced: [for (final x in (j['practiced'] as List? ?? const [])) '$x'],
        examScores: [for (final x in (j['examScores'] as List? ?? const [])) (x as num).toInt()],
        passedAt: j['passedAt'] as String?,
      );
  Map<String, dynamic> toJson() => {'id': id, 'dialogueIds': dialogueIds, 'practiced': practiced, 'examScores': examScores, 'passedAt': passedAt};
  bool get allPracticed => dialogueIds.every(practiced.contains);
  bool get passed => passedAt != null;
}

/// `curriculum_v1` 한 벌. 기준 형식 + `today`(오늘 한 양 — 홈 카드 진행 막대용, 기준 문서에 없는 칸이라 uk 에 알림).
class CurriculumState {
  String? level;
  int dailyGoal; // 새 편 수: 1 가볍게 · 2 보통 · 3 집중
  Course? course;
  final List<String> passedDialogues;
  final List<ReviewItem> review;
  int streakCount;
  String? streakLastDay;
  String? todayDay;
  int todayNew, todayReview;
  /// 하루 새 편 수(가볍게·보통·집중 → 편 수) — 단계 JSON daily(§12 덧붙임), 없으면 1·2·3. 저장하지 않음.
  Map<int, int> dailyNew = const {1: 1, 2: 2, 3: 3};

  CurriculumState({
    this.level,
    this.dailyGoal = 2,
    this.course,
    List<String>? passedDialogues,
    List<ReviewItem>? review,
    this.streakCount = 0,
    this.streakLastDay,
    this.todayDay,
    this.todayNew = 0,
    this.todayReview = 0,
  })  : passedDialogues = passedDialogues ?? [],
        review = review ?? [];

  factory CurriculumState.fromJson(Map j) {
    final st = (j['streak'] as Map?) ?? const {};
    final td = (j['today'] as Map?) ?? const {};
    return CurriculumState(
      level: j['level'] == null ? null : '${j['level']}',
      dailyGoal: (j['dailyGoal'] as num?)?.toInt() ?? 2,
      course: j['course'] is Map ? Course.fromJson(j['course'] as Map) : null,
      passedDialogues: [for (final x in (j['passedDialogues'] as List? ?? const [])) '$x'],
      review: [for (final x in (j['review'] as List? ?? const [])) if (x is Map) ReviewItem.fromJson(x)],
      streakCount: (st['count'] as num?)?.toInt() ?? 0,
      streakLastDay: st['lastDay'] as String?,
      todayDay: td['day'] as String?,
      todayNew: (td['new'] as num?)?.toInt() ?? 0,
      todayReview: (td['review'] as num?)?.toInt() ?? 0,
    );
  }
  Map<String, dynamic> toJson() => {
        'level': level, // §12 끝줄(uk 11-23): 단계는 문자열 '1'..'5' 로 저장(읽을 땐 숫자·문자 둘 다 받음)
        'dailyGoal': dailyGoal,
        'course': course?.toJson(),
        'passedDialogues': passedDialogues,
        'review': [for (final r in review) r.toJson()],
        'streak': {'count': streakCount, 'lastDay': streakLastDay},
        'today': {'day': todayDay, 'new': todayNew, 'review': todayReview},
      };

  void _rollDay(String today) {
    if (todayDay == today) return;
    todayDay = today;
    todayNew = 0;
    todayReview = 0;
  }

  /// 오늘 복습할 줄(기한이 오늘이거나 지난 것).
  List<ReviewItem> dueReview(String today) => review.where((r) => r.due.compareTo(today) <= 0).toList();

  /// 오늘 남은 새 편 수.
  int newLeft(String today) => max(0, (dailyNew[dailyGoal] ?? dailyGoal) - (todayDay == today ? todayNew : 0));

  /// 오늘 분량을 다 했나(복습 0 + 새 편 목표 채움).
  bool dayDone(String today) => dueReview(today).isEmpty && newLeft(today) == 0;

  /// 줄을 대기열에 넣는다(이미 있으면 그대로). 내일부터.
  void enqueue(String lineId, String today) {
    if (review.any((r) => r.lineId == lineId)) return;
    review.add(ReviewItem(lineId, addDays(today, kReviewSteps[0]), 0));
  }

  /// 복습·연습 문제 한 개의 결과. 맞히면 다음 간격(마지막을 맞히면 졸업), 틀리면 1일 뒤 처음 간격으로.
  void grade(String lineId, bool correct, String today, {bool countReview = true}) {
    _rollDay(today);
    final i = review.indexWhere((r) => r.lineId == lineId);
    if (countReview && i >= 0 && review[i].due.compareTo(today) <= 0) todayReview++;
    if (!correct) {
      if (i >= 0) {
        review[i]
          ..step = 0
          ..due = addDays(today, kReviewSteps[0]);
      } else {
        review.add(ReviewItem(lineId, addDays(today, kReviewSteps[0]), 0));
      }
      _touchStreak(today);
      return;
    }
    if (i < 0) return _touchStreak(today);
    final next = review[i].step + 1;
    if (next >= kReviewSteps.length) {
      review.removeAt(i);
    } else {
      review[i]
        ..step = next
        ..due = addDays(today, kReviewSteps[next]);
    }
    _touchStreak(today);
  }

  /// 편 연습을 마침 — 코스의 연습 표시 + 오늘 새 편 +1 + 그 편 줄을 대기열에.
  void markPracticed(String dialogueId, Iterable<int> turns, String today) {
    _rollDay(today);
    final c = course;
    if (c != null && c.dialogueIds.contains(dialogueId) && !c.practiced.contains(dialogueId)) {
      c.practiced.add(dialogueId);
      todayNew++;
    }
    for (final t in turns) {
      enqueue('$dialogueId#$t', today);
    }
    _touchStreak(today);
  }

  /// 코스 시험 결과. 통과면 코스 완료·통과 편 기록, 아니면 틀린 편의 연습 표시를 지워 다시 연습하게.
  bool recordExam(int correct, int total, Set<String> wrongDialogues, String today, {int pass = kPassPercent}) {
    final c = course;
    if (c == null) return false;
    final s = scorePercent(correct, total);
    c.examScores.add(s);
    if (s >= pass) {
      c.passedAt = today;
      for (final id in c.dialogueIds) {
        if (!passedDialogues.contains(id)) passedDialogues.add(id);
      }
      return true;
    }
    c.practiced.removeWhere(wrongDialogues.contains);
    return false;
  }

  /// 오늘 분량을 처음 다 했을 때 연속 일수를 올린다(어제도 했으면 +1, 아니면 1).
  void _touchStreak(String today) {
    if (!dayDone(today) || streakLastDay == today) return;
    streakCount = streakLastDay == addDays(today, -1) ? streakCount + 1 : 1;
    streakLastDay = today;
  }

  /// 화면에 보일 연속 일수(어제·오늘 끊기지 않았을 때만).
  int streakShown(String today) => streakLastDay == today || streakLastDay == addDays(today, -1) ? streakCount : 0;
}

/// 확인 문제 한 개.
class CurQuestion {
  final String dialogueId;
  final int turn;
  final String kind; // meaning · blank
  final String prompt; // 보여 줄 줄(빈칸이면 ＿＿ 가 들어간 글)
  final String hint; // 아래 작은 글(뜻 고르기 = 없음, 빈칸 = 우리말 뜻)
  final List<String> choices;
  final int answer;
  const CurQuestion(this.dialogueId, this.turn, this.kind, this.prompt, this.hint, this.choices, this.answer);
  String get lineId => '$dialogueId#$turn';
}

/// 편의 줄로 문제를 만든다 — 뜻 고르기(4지선다)와 빈칸 낱말 고르기를 번갈아. 줄 수만큼, 최대 [limit].
/// [pool] = 오답 보기를 뽑을 다른 편들(같은 레벨). 같은 [seed] 면 같은 문제.
List<CurQuestion> buildQuestions(Dialogue d, {required int limit, List<Dialogue> pool = const [], int seed = 0, Set<int>? onlyTurns}) {
  final rnd = Random(seed ^ d.id.hashCode);
  final turns = d.turns.where((t) => t.tl.trim().isNotEmpty && t.ko.trim().isNotEmpty && (onlyTurns == null || onlyTurns.contains(t.num))).toList()..shuffle(rnd);
  // 오답 보기 = 같은 레벨 다른 편(모자라면 이 편)
  final others = pool.where((p) => p.id != d.id).toList();
  final kos = <String>{for (final p in others) for (final t in p.turns) t.ko.trim()}..removeWhere((s) => s.isEmpty);
  if (kos.length < 3) kos.addAll([for (final t in d.turns) t.ko.trim()].where((s) => s.isNotEmpty));
  final words = <String>{for (final p in others) for (final t in p.turns) ...surfaces(t)};
  if (words.length < 4) words.addAll([for (final t in d.turns) ...surfaces(t)]);
  final out = <CurQuestion>[];
  for (final t in turns) {
    if (out.length >= limit) break;
    final tl = shownLine(t.tl);
    final lem = surfaces(t).where(tl.contains).toList();
    if (out.length.isOdd && lem.isNotEmpty && words.length >= 4) {
      final l = lem[rnd.nextInt(lem.length)];
      final wrong = (words.toList()..remove(l)..shuffle(rnd)).take(3).toList();
      final ch = [l, ...wrong]..shuffle(rnd);
      out.add(CurQuestion(d.id, t.num, 'blank', tl.replaceFirst(l, '＿＿'), t.ko, ch, ch.indexOf(l)));
      continue;
    }
    final right = t.ko.trim();
    final wrong = (kos.toList()..remove(right)..shuffle(rnd)).take(3).toList();
    if (wrong.length < 3) continue;
    final ch = [right, ...wrong]..shuffle(rnd);
    out.add(CurQuestion(d.id, t.num, 'meaning', tl, '', ch, ch.indexOf(right)));
  }
  return out;
}

/// 화면에 보일 줄 — 이름 자리 `{name}` 는 ○○.
String shownLine(String tl) => tl.replaceAll(RegExp(r'\{[a-z_]+\}'), '○○');

/// 줄의 낱말 표면형(빈칸 후보) — 데이터 `lemmas` 가 있으면 그 표면형, 없으면 줄의 키릴 낱말(3자 이상).
List<String> surfaces(DialogueTurn t) {
  final tl = shownLine(t.tl);
  final fromLem = [for (final l in t.lemmas) if (l.$1.runes.length >= 2 && tl.contains(l.$1)) l.$1];
  if (fromLem.isNotEmpty) return fromLem;
  return [for (final m in RegExp(r'[\p{L}\p{M}-]+', unicode: true).allMatches(tl)) if (m.group(0)!.runes.length >= 3 && m.group(0) != '○○') m.group(0)!];
}

/// 코스 시험 문제 수: 편당 최소 3, 전체 최대 30.
int examPerDialogue(int dialogues) => dialogues <= 0 ? 0 : max(3, min(10, 30 ~/ dialogues));

/// 추천으로 채우기: 아직 통과·선택 안 한 편에서 주제가 겹치지 않게 돌아가며.
List<String> recommend(List<Dialogue> levelList, Set<String> passed, Set<String> picked, int count) {
  final left = levelList.where((d) => !passed.contains(d.id) && !picked.contains(d.id)).toList();
  final byIsland = <String, List<Dialogue>>{};
  for (final d in left) {
    byIsland.putIfAbsent(d.island, () => []).add(d);
  }
  final usedIslands = <String>{
    for (final id in picked)
      for (final d in levelList)
        if (d.id == id) d.island
  };
  final out = <String>[];
  var round = 0;
  while (out.length + picked.length < count && byIsland.values.any((l) => l.length > round)) {
    for (final isl in [...byIsland.keys.where((k) => !usedIslands.contains(k)), ...byIsland.keys.where(usedIslands.contains)]) {
      if (out.length + picked.length >= count) break;
      final l = byIsland[isl]!;
      if (l.length > round) out.add(l[round].id);
    }
    round++;
  }
  return out;
}

/// 커리큘럼 단계(§12, 11-23 사용자 「토크버스커리큘럼은 5단계」·「내용도 모두 DB에서」) — 단계 목록·편 목록은 데이터.
/// 기본값 = 앱에 묶은 `assets/data/curriculum_mn.json`, 시작 때 서버(`/api/curriculum/mn`) rev 가 더 높으면 받아 기기에 두고 그것.
/// 앱에 없는 편 id 는 건너뛰고, 편이 0개인 단계는 숨긴다. JSON 을 못 읽으면 옛 동작(회화 레벨 R*)으로.
class CurriculumStage {
  final int n;
  final String title, desc;
  final List<String> dialogueIds;
  final List<int> pick;
  final int pass;
  final Map<int, int> daily; // 1 가볍게 · 2 보통 · 3 집중 → 하루 새 편 수
  final bool free; // 이용권 없이 열림(PAYWALL_SPEC §2, 서버 값 — 없으면 1단계만)
  const CurriculumStage(this.n, this.title, this.desc, this.dialogueIds, this.pick, this.pass, this.daily, {this.free = false});
  factory CurriculumStage.fromJson(Map j) => CurriculumStage(
        (j['n'] as num).toInt(),
        '${j['title'] ?? '${j['n']}단계'}',
        '${j['desc'] ?? ''}',
        [for (final x in (j['dialogueIds'] as List? ?? const [])) '$x'],
        [for (final x in (j['pick'] as List? ?? const [3, 5, 10])) (x as num).toInt()],
        (j['pass'] as num?)?.toInt() ?? kPassPercent,
        {
          1: ((j['daily'] as Map?)?['light'] as num?)?.toInt() ?? 1,
          2: ((j['daily'] as Map?)?['normal'] as num?)?.toInt() ?? 2,
          3: ((j['daily'] as Map?)?['focus'] as num?)?.toInt() ?? 3,
        },
        free: j['free'] is bool ? j['free'] as bool : (j['n'] as num).toInt() == 1,
      );
}

class CurriculumStages {
  CurriculumStages._();
  static CurriculumStages instance = CurriculumStages._();
  static const asset = 'assets/data/curriculum_mn.json';
  static const url = 'https://talkverse.uk/api/curriculum/mn';

  int rev = 0;
  List<CurriculumStage>? stages; // null = JSON 없음 → 회화 레벨(R*)로
  /// 무료 한도(PAYWALL_SPEC §2) — 문법 스텝 앞 N개, 언어감각 앞 N급. JSON 최상위 값, 없으면 2·5(S5 통일, 사용자 11-29).
  int freeSteps = 2, freeSenseLevels = 5;
  Future<void>? _loading;

  /// 시험용 — 받은 JSON 을 바로 넣는다.
  @visibleForTesting
  void setForTest(Map<String, dynamic>? j) {
    _loading = Future.value();
    stages = j == null ? null : _parse(j);
    rev = (j?['rev'] as num?)?.toInt() ?? 0;
    _limits(j);
  }

  static List<CurriculumStage> _parse(Map<String, dynamic> j) =>
      [for (final s in (j['stages'] as List? ?? const [])) CurriculumStage.fromJson(s as Map)]..sort((a, b) => a.n.compareTo(b.n));

  Future<void> load() => _loading ??= _load();

  void _limits(Map<String, dynamic>? j) {
    freeSteps = (j?['freeSteps'] as num?)?.toInt() ?? 2;
    freeSenseLevels = (j?['freeSenseLevels'] as num?)?.toInt() ?? 5;
  }

  Future<void> _load() async {
    Map<String, dynamic>? best;
    try {
      best = json.decode(utf8.decode((await rootBundle.load(assetPath(asset))).buffer.asUint8List())) as Map<String, dynamic>;
    } catch (_) {}
    File? cache;
    try {
      cache = File('${await dataDir()}/curriculum_mn.json');
      if (await cache.exists()) {
        final c = json.decode(await cache.readAsString()) as Map<String, dynamic>;
        if (((c['rev'] as num?) ?? 0) > ((best?['rev'] as num?) ?? -1)) best = c;
      }
    } catch (_) {}
    if (best != null) {
      try {
        stages = _parse(best);
        rev = (best['rev'] as num?)?.toInt() ?? 0;
        _limits(best);
      } catch (_) {
        stages = null;
      }
    }
    unawaited(_refresh(cache)); // 서버 판은 뒤에서 받아 다음 실행부터(지금 화면을 흔들지 않게)
  }

  Future<void> _refresh(File? cache) async {
    if (cache == null) return;
    final client = HttpClient()..connectionTimeout = const Duration(seconds: 8);
    try {
      final req = await client.getUrl(Uri.parse(url));
      req.headers.set(HttpHeaders.userAgentHeader, 'talkverse-mn/0.1');
      final res = await req.close().timeout(const Duration(seconds: 12));
      if (res.statusCode != 200) return;
      final body = await res.transform(utf8.decoder).join();
      final j = json.decode(body) as Map<String, dynamic>;
      if (((j['rev'] as num?) ?? 0) <= rev) return;
      _parse(j); // 형식 확인
      await cache.parent.create(recursive: true);
      await cache.writeAsString(body, flush: true);
    } catch (e) {
      debugPrint('CurriculumStages: 서버 받기 실패 $e');
    } finally {
      client.close(force: true);
    }
  }

  /// 단계의 편(앱에 있는 것만, JSON 순서).
  List<Dialogue> dialogues(int n) {
    final s = stages?.where((s) => s.n == n).firstOrNull;
    if (s == null) return const [];
    return [for (final id in s.dialogueIds) ?DialogueService.instance.byId(id)];
  }

  CurriculumStage? stage(String level) => stages?.where((s) => '${s.n}' == level).firstOrNull;
}

/// 커리큘럼 단계 목록 — JSON 이 있으면 편이 1개 이상인 단계 번호('1'~'5'), 없으면 회화 레벨(R*, 옛 이야기 L1 제외).
List<String> get curriculumLevels {
  final st = CurriculumStages.instance.stages;
  if (st != null) return [for (final s in st) if (CurriculumStages.instance.dialogues(s.n).isNotEmpty) '${s.n}'];
  return [for (final l in DialogueService.levels) if (l.startsWith('R') && DialogueService.instance.count(l) > 0) l];
}

/// 옛 R 값 → 단계 번호(기본 대응 R0+R1 → 1, R2 → 2 … R5 → 5).
String levelFromOld(String l) {
  final m = RegExp(r'^R(\d)$').firstMatch(l);
  if (m == null) return l;
  final r = int.parse(m.group(1)!);
  return '${r <= 1 ? 1 : r}';
}

class CurriculumService {
  CurriculumService._();
  static final CurriculumService instance = CurriculumService._();
  static const key = 'curriculum_v1';

  CurriculumState state = CurriculumState();
  bool _loaded = false;
  final ValueNotifier<int> changed = ValueNotifier(0);

  /// 테스트에서 날짜를 고정할 때.
  @visibleForTesting
  DateTime Function() now = DateTime.now;
  String get today => ymd(now());

  Future<void> ensureLoaded() async {
    if (_loaded) return;
    await DialogueService.instance.ensureLoaded();
    await CurriculumStages.instance.load();
    final raw = (await Prefs.getInstance()).getString(key);
    if (raw != null) {
      try {
        state = CurriculumState.fromJson(json.decode(raw) as Map);
      } catch (_) {}
    }
    if (CurriculumStages.instance.stages != null && state.level != null) state.level = levelFromOld(state.level!);
    applyStage();
    _loaded = true;
  }

  Future<void> save() async {
    await (await Prefs.getInstance()).setString(key, json.encode(state.toJson()));
    changed.value++;
  }

  /// 단계(또는 옛 회화 레벨 R*)의 편 가운데 **지금 열 수 있는 편**. 오답 보기 풀로 회화 레벨(d.region)을 넘겨도 된다.
  /// 이용권이 없으면 잠긴 편은 건너뛴다 — 코스 고르기·추천·연습·시험·단계 완료가 모두 열 수 있는 편만으로 센다(uk 12-03). 이용권을 사면 전편이 들어온다.
  List<Dialogue> levelList([String? level]) {
    final l = level ?? state.level;
    final n = int.tryParse(l ?? '');
    final all = n != null && CurriculumStages.instance.stages != null ? CurriculumStages.instance.dialogues(n) : DialogueService.instance.list(region: l);
    return [for (final d in all) if (!Entitlement.dialogueLocked(d)) d];
  }

  /// 코스에 든 편 가운데 지금 열 수 있는 편(옛 코스에 잠긴 편이 남아 있어도 뺀다).
  List<Dialogue> courseOpen(Course c) =>
      [for (final id in c.dialogueIds) DialogueService.instance.byId(id)].whereType<Dialogue>().where((d) => !Entitlement.dialogueLocked(d)).toList();

  /// 시험 열림 — 코스의 열 수 있는 편을 모두 연습했을 때.
  bool examReady(Course c) {
    final open = courseOpen(c);
    return open.isNotEmpty && open.every((d) => c.practiced.contains(d.id));
  }

  /// 화면 이름 — 단계면 JSON 제목(「1단계」), 회화 레벨이면 급 이름.
  String levelTitle(String level) => CurriculumStages.instance.stage(level)?.title ?? (DialogueService.levelKo[level] ?? level);
  String levelDesc(String level) => CurriculumStages.instance.stage(level)?.desc ?? '';
  List<int> pickSizes(String level) => CurriculumStages.instance.stage(level)?.pick ?? const [3, 5, 10];
  /// 이 단계가 이용권 없이 열리나(서버 free, 없으면 1단계만). 옛 회화 레벨(R*)이면 R0·R1 만.
  bool levelFree(String level) {
    final st = CurriculumStages.instance.stage(level);
    if (st != null) return st.free;
    return level == 'R0' || level == 'R1' || level == '1';
  }

  int passFor(String? level) => (level == null ? null : CurriculumStages.instance.stage(level)?.pass) ?? kPassPercent;

  /// 지금 단계의 하루 새 편 수를 상태에 건다(단계를 바꿀 때마다).
  void applyStage() => state.dailyNew = (state.level == null ? null : CurriculumStages.instance.stage(state.level!)?.daily) ?? const {1: 1, 2: 2, 3: 3};

  /// 레벨의 편을 모두 통과했나.
  bool levelDone(String level) {
    final l = levelList(level);
    return l.isNotEmpty && l.every((d) => state.passedDialogues.contains(d.id));
  }

  /// 다음 단계(편이 있는 것), 없으면 null.
  String? nextLevel(String level) {
    final lv = curriculumLevels;
    final i = lv.indexOf(level);
    return i >= 0 && i + 1 < lv.length ? lv[i + 1] : null;
  }

  Future<void> startCourse(List<String> ids) async {
    state.course = Course('c${now().millisecondsSinceEpoch}', ids);
    await save();
  }
}
