import 'dart:convert';

import 'package:flutter/material.dart' hide Text;

import '../core/tr_text.dart';

import '../core/l10n.dart';
import '../core/pane.dart';
import '../core/platform.dart';
import '../core/prefs.dart';
import '../core/theme.dart';
import '../services/dialogue_audio.dart';
import '../services/ko_reading.dart';
import '../services/script_sync.dart';
import '../services/tts_service.dart';
import '../services/usage.dart';
import '../widgets/l0_map.dart';

/// L0 「자주 쓰는 문장」 — 화자가 가장 많이 쓰는 문장(사용자 12-02, 본보기 = 베트남어앱 l0_course_screen).
/// 하루 20문장, 2일차부터 맨 위에 전날까지의 누적 복습(달성률 표시, 칭찬만). 회화가 아니라 한 문장씩.
/// 원고 `assets/data/sentences/mn_l0.json`(tools/l0_build_mn.py) — 서버 원고(ScriptSync)에 고친 판이 있으면 그것. 무료.
/// 소리: 서버 녹음(편 `l0_dayN`, 턴 = 그날의 몇 번째) → 없으면 앱 음성.
class L0Item {
  final String id, tl, rd, ko;
  final int day, n;
  const L0Item(this.id, this.day, this.n, this.tl, this.rd, this.ko);
}

class L0Data {
  static const perDay = 20;
  static const rel = 'sentences/mn_l0.json';
  static Future<(List<String>, List<L0Item>)>? _f;

  static Future<(List<String>, List<L0Item>)> load() => _f ??= () async {
        final j = json.decode(await ScriptSync.instance.load(rel)) as Map<String, dynamic>;
        final per = <int, int>{};
        final items = [
          for (final s in (j['sentences'] as List).cast<Map<String, dynamic>>())
            L0Item('${s['id']}', (s['day'] as num).toInt(), per.update((s['day'] as num).toInt(), (v) => v + 1, ifAbsent: () => 1), '${s['tl']}', '${s['rd'] ?? ''}', '${s['ko']}'),
        ];
        return ([for (final d in (j['days'] as List? ?? const [])) '$d'], items);
      }();

  static int dayCount(List<L0Item> all) => all.isEmpty ? 0 : all.map((x) => x.day).reduce((a, b) => a > b ? a : b);
  static List<L0Item> newOf(List<L0Item> all, int day) => all.where((x) => x.day == day).toList();
  static List<L0Item> reviewOf(List<L0Item> all, int day) => all.where((x) => x.day < day).toList();

  /// 누적 복습 안내(사용자 원문 2026-11-25, 전 언어 공통).
  static String message(int day) {
    if (day >= 10) return tr('놀랍지 않나요? 하루 10~20분이면 2주 만에 200문장을 80% 이상 말할 수 있어요.');
    if (day >= 6) return tr('한 주 더 복습하면 80%가 돼요.');
    if (day >= 5) return tr('5일을 채웠어요. 달성률이 50% 이상 올라갈 거예요.');
    return tr('달성률이 10%가 나와도 괜찮아요. 믿고 5일만 누적 복습해 보세요.');
  }

  static int rate(Set<String> known, List<L0Item> items) => items.isEmpty ? 0 : (items.where((x) => known.contains(x.id)).length * 100 / items.length).round();
}

/// 상황 묶음(지도 핀) — `sentences/mn_l0_bundles.json`. 하루 차례와 별도로 같은 문장을 상황별로 연다(L0_MAP_GUIDE 12-13).
/// 끝낸 묶음 = 묶음 문장을 전부 「말할 수 있음」으로 표시함 — 따로 기록하지 않아 옛 진도가 그대로 이어진다.
class L0Bundle {
  final String id, title, place;
  final List<String> ids;
  const L0Bundle(this.id, this.title, this.place, this.ids);

  static Future<List<L0Bundle>>? _f;
  static Future<List<L0Bundle>> load() => _f ??= ScriptSync.instance
      .load('sentences/mn_l0_bundles.json')
      .then((raw) => [
            for (final b in ((json.decode(raw) as Map<String, dynamic>)['sets'] as List).cast<Map<String, dynamic>>())
              L0Bundle('${b['id']}', '${b['title']}', '${b['place']}', [for (final i in b['ids'] as List) '$i']),
          ])
      .catchError((Object _) => const <L0Bundle>[]);

  bool doneBy(Set<String> known) => ids.every(known.contains);
}

/// 칭찬만 한다 — 얼마 만에 오든, 몇 %든(사용자 2026-11-25).
class L0Cheer {
  static int step(int pct) => pct ~/ 10 * 10;
  static String? rate(int best, int pct) {
    final s = step(pct);
    if (s <= best || s == 0) return null;
    if (s >= 100) return tr('🏆 달성률 100%! 전부 말했어요. 정말 대단해요!');
    if (s >= 80) return trf('🎉 달성률 {0}% 달성! 목표였던 80%를 넘었어요!', [s]);
    if (s >= 50) return trf('🎉 달성률 {0}% 달성! 절반을 넘었어요. 입에 붙기 시작했어요.', [s]);
    if (s >= 20) return trf('👏 달성률 {0}% 달성! 지난번보다 더 많이 말했어요.', [s]);
    return tr('👏 달성률 10% 달성! 첫 고지를 넘었어요. 이대로만 하면 돼요.');
  }

  static String gap(int? gap, int streak) {
    if (gap == null) return tr('🌱 첫 복습을 해냈어요. 시작이 제일 어려운 거예요!');
    if (gap <= 0) return tr('💪 오늘 또 했어요! 한 번 더 한 만큼 입에 더 붙어요.');
    if (gap == 1) return trf('🔥 {0}일째 매일 하고 있어요. 최고예요!', [streak]);
    if (gap <= 3) return tr('👍 3일 안에 돌아왔어요. 잊기 전에 딱 맞춰 왔어요!');
    if (gap <= 7) return tr('😊 일주일 안에 돌아왔어요. 다시 온 게 제일 잘한 거예요!');
    return tr('🤗 다시 돌아왔어요! 돌아온 것만으로 충분히 잘했어요.');
  }

  static String _day(DateTime d) => '${d.year}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

  /// 복습 한 번을 기록하고 칭찬 줄들을 돌려준다.
  static Future<List<String>> record(int pct, {DateTime? now}) async {
    final p = await Prefs.getInstance();
    final today = now ?? DateTime.now();
    final last = DateTime.tryParse(p.getString('l0_last_v1') ?? '');
    final g = last == null ? null : DateTime(today.year, today.month, today.day).difference(DateTime(last.year, last.month, last.day)).inDays;
    var streak = p.getInt('l0_streak_v1') ?? 0;
    streak = g == null ? 1 : g == 0 ? (streak < 1 ? 1 : streak) : g == 1 ? streak + 1 : 1;
    final best = p.getInt('l0_best_v1') ?? 0;
    final r = rate(best, pct);
    await p.setString('l0_last_v1', _day(today));
    await p.setInt('l0_streak_v1', streak);
    if (step(pct) > best) await p.setInt('l0_best_v1', step(pct));
    return [?r, gap(g, streak)];
  }
}

/// 기록(문장 id) — 말할 수 있는 문장, 새 문장을 본 날, 누적 복습을 마친 날. Prefs 가 언어 접두(mn_)를 붙인다.
class L0Progress {
  static const _known = 'l0_known_v1', _days = 'l0_days_v1', _reviewed = 'l0_reviewed_v1';
  static Future<Set<String>> _get(String k) async => ((await Prefs.getInstance()).getStringList(k) ?? const []).toSet();
  static Future<Set<String>> known() => _get(_known);
  static Future<Set<String>> days() => _get(_days);
  static Future<Set<String>> reviewed() => _get(_reviewed);
  static Future<void> _add(String k, String v) async {
    final p = await Prefs.getInstance();
    await p.setStringList(k, {...?p.getStringList(k), v}.toList());
  }

  static Future<void> markDay(int d) => _add(_days, '$d');
  static Future<void> markReviewed(int d) => _add(_reviewed, '$d');
  static Future<void> setKnown(String id, bool ok) async {
    final p = await Prefs.getInstance();
    final s = {...?p.getStringList(_known)};
    ok ? s.add(id) : s.remove(id);
    await p.setStringList(_known, s.toList());
  }
}

Future<void> _speak(L0Item x) async {
  if (await DialogueAudio.instance.play('l0_day${x.day}', x.n, script: x.tl)) return;
  await TtsService.instance.speakAs(x.tl, gender: 'female');
}

Widget _meter(int pct) => Row(children: [
      Expanded(
        child: ClipRRect(
          borderRadius: BorderRadius.circular(4),
          child: LinearProgressIndicator(value: pct / 100, minHeight: 8, backgroundColor: AppColors.line, color: pct >= 80 ? AppColors.matcha : AppColors.beni),
        ),
      ),
      const SizedBox(width: 10),
      Text(trf('달성률 {0}%', [pct]), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800, color: AppColors.sumi)),
    ]);

class L0CourseScreen extends StatefulWidget {
  const L0CourseScreen({super.key});
  @override
  State<L0CourseScreen> createState() => _L0CourseScreenState();
}

class _L0CourseScreenState extends State<L0CourseScreen> {
  List<String> _titles = const [];
  List<L0Item>? _all;
  List<L0Bundle> _bundles = const [];
  List<L0Place> _places = const [];
  Set<String> _known = {}, _days = {}, _reviewed = {};

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final (t, all) = await L0Data.load();
    final b = await L0Bundle.load(), pl = await L0Place.load();
    final k = await L0Progress.known(), d = await L0Progress.days(), r = await L0Progress.reviewed();
    if (!mounted) return;
    setState(() {
      _titles = t;
      _all = all;
      _bundles = b;
      _places = [for (final p in pl) if (b.any((x) => x.place == p.id)) p];
      _known = k;
      _days = d;
      _reviewed = r;
    });
  }

  @override
  Widget build(BuildContext context) {
    final all = _all;
    return Scaffold(
      backgroundColor: AppColors.washi,
      appBar: AppBar(title: Text(tr('L0 자주 쓰는 문장')), actions: const [KoReadingToggleAction()]),
      body: all == null
          ? const Center(child: CircularProgressIndicator())
          : ListView(padding: EdgeInsets.fromLTRB(16, 12, 16, 24 + bottomInset(context)), children: [
              Text(tr('몽골 사람들이 가장 많이 쓰는 문장이에요. 하루 20문장씩, 2일차부터는 전날까지 배운 문장을 먼저 복습해요.'), style: const TextStyle(fontSize: 13, color: AppColors.sumiLight, height: 1.45)),
              const SizedBox(height: 10),
              _meter(L0Data.rate(_known, all)),
              const SizedBox(height: 4),
              Text(trf('{0}문장 중 {1}문장을 말할 수 있어요', [all.length, all.where((x) => _known.contains(x.id)).length]), style: const TextStyle(fontSize: 12, color: AppColors.muted)),
              if (_places.isNotEmpty) ...[
                const SizedBox(height: 14),
                Text(tr('동네 지도 — 장소를 누르면 그곳에서 쓰는 문장이 열려요'), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800, color: AppColors.sumiLight)),
                const SizedBox(height: 6),
                L0PlaceMap(
                  places: _places,
                  done: {for (final p in _places) p.id: _bundles.where((b) => b.place == p.id && b.doneBy(_known)).length},
                  total: {for (final p in _places) p.id: _bundles.where((b) => b.place == p.id).length},
                  onTap: (p) => _openPlace(all, p),
                ),
                const SizedBox(height: 14),
                Text(tr('하루 20문장 차례'), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800, color: AppColors.sumiLight)),
              ],
              const SizedBox(height: 8),
              for (var d = 1; d <= L0Data.dayCount(all); d++) _dayRow(all, d),
            ]),
    );
  }

  /// 장소 핀 → 그 장소의 묶음 목록(아래 시트) → 묶음 문장.
  Future<void> _openPlace(List<L0Item> all, L0Place p) async {
    final sets = _bundles.where((b) => b.place == p.id).toList();
    final pick = await showModalBottomSheet<L0Bundle>(
      context: context,
      backgroundColor: AppColors.washi,
      showDragHandle: true,
      builder: (c) => SafeArea(
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 8),
            child: Text('${p.emoji} ${tr(p.name)}', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w900, color: AppColors.sumi)),
          ),
          for (final b in sets)
            ListTile(
              key: ValueKey('l0-set-${b.id}'),
              title: Text(tr(b.title), style: const TextStyle(fontWeight: FontWeight.w700)),
              subtitle: Text(trf('{0}문장 · 말할 수 있는 문장 {1}', [b.ids.length, b.ids.where(_known.contains).length])),
              trailing: b.doneBy(_known) ? const Icon(Icons.check_circle, color: AppColors.matcha) : const Icon(Icons.chevron_right),
              onTap: () => Navigator.pop(c, b),
            ),
          const SizedBox(height: 8),
        ]),
      ),
    );
    if (pick == null || !mounted) return;
    final byId = {for (final x in all) x.id: x};
    await openPane(context, (_) => L0SetScreen(title: '${p.emoji} ${tr(pick.title)}', id: pick.id, items: [for (final i in pick.ids) ?byId[i]]));
    _load();
  }

  Widget _dayRow(List<L0Item> all, int d) {
    final items = L0Data.newOf(all, d);
    final seen = _days.contains('$d'), rev = d == 1 || _reviewed.contains('$d');
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        color: AppColors.washi,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12), side: const BorderSide(color: AppColors.line)),
        child: InkWell(
          key: ValueKey('l0-day$d'),
          borderRadius: BorderRadius.circular(12),
          onTap: () async {
            await openPane(context, (_) => L0DayScreen(day: d, title: d <= _titles.length ? _titles[d - 1] : ''));
            _load();
          },
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Row(children: [
              SizedBox(width: 52, child: Text(trf('{0}일차', [d]), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800, color: AppColors.ai))),
              Expanded(
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(d <= _titles.length ? tr(_titles[d - 1]) : '', style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700, color: AppColors.sumi)),
                  Text(trf('{0}문장 · 말할 수 있는 문장 {1}', [items.length, items.where((x) => _known.contains(x.id)).length]), style: const TextStyle(fontSize: 12, color: AppColors.muted)),
                ]),
              ),
              if (seen && rev) const Icon(Icons.check_circle, color: AppColors.matcha, size: 20) else const Icon(Icons.chevron_right, color: AppColors.muted),
            ]),
          ),
        ),
      ),
    );
  }
}

/// 하루치 — (2일차부터) 누적 복습 → 새 20문장.
class L0DayScreen extends StatefulWidget {
  final int day;
  final String title;
  const L0DayScreen({super.key, required this.day, this.title = ''});
  @override
  State<L0DayScreen> createState() => _L0DayScreenState();
}

class _L0DayScreenState extends State<L0DayScreen> {
  List<L0Item>? _all;
  Set<String> _known = {}, _reviewed = {};

  @override
  void initState() {
    super.initState();
    Usage.l0Day(widget.day);
    L0Progress.markDay(widget.day);
    _load();
  }

  @override
  void dispose() {
    DialogueAudio.instance.stop();
    TtsService.instance.stop();
    super.dispose();
  }

  Future<void> _load() async {
    final (_, all) = await L0Data.load();
    final k = await L0Progress.known(), r = await L0Progress.reviewed();
    if (!mounted) return;
    setState(() {
      _all = all;
      _known = k;
      _reviewed = r;
    });
  }

  @override
  Widget build(BuildContext context) {
    final all = _all, d = widget.day;
    if (all == null) return const Scaffold(backgroundColor: AppColors.washi, body: Center(child: CircularProgressIndicator()));
    final items = L0Data.newOf(all, d), review = L0Data.reviewOf(all, d);
    return Scaffold(
      backgroundColor: AppColors.washi,
      appBar: AppBar(title: Text('${trf('{0}일차', [d])} · ${tr(widget.title)}', overflow: TextOverflow.ellipsis), actions: const [KoReadingToggleAction()]),
      body: ListView(padding: EdgeInsets.fromLTRB(16, 12, 16, 24 + bottomInset(context)), children: [
        if (review.isNotEmpty)
          Container(
            margin: const EdgeInsets.only(bottom: 14),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(color: AppColors.washiDeep, borderRadius: BorderRadius.circular(12), border: Border.all(color: AppColors.ai)),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              Text(trf('먼저 누적 복습 · {0}문장', [review.length]), style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: AppColors.sumi)),
              const SizedBox(height: 4),
              Text(L0Data.message(d), style: const TextStyle(fontSize: 12.5, color: AppColors.sumiLight, height: 1.45)),
              const SizedBox(height: 8),
              _meter(L0Data.rate(_known, review)),
              const SizedBox(height: 8),
              FilledButton(
                key: const ValueKey('l0-review'),
                style: FilledButton.styleFrom(backgroundColor: AppColors.ai),
                onPressed: () async {
                  await openFull(context, (_) => L0ReviewScreen(day: d, items: review));
                  _load();
                },
                child: Text(_reviewed.contains('$d') ? tr('누적 복습 한 번 더') : tr('누적 복습 시작')),
              ),
            ]),
          ),
        Text(trf('오늘의 새 문장 {0}개', [items.length]), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800, color: AppColors.sumiLight)),
        const SizedBox(height: 6),
        for (final x in items)
          _card(x, _known.contains(x.id), (v) async {
            await L0Progress.setKnown(x.id, v);
            _load();
          }),
        const SizedBox(height: 4),
        Text(tr('말할 수 있는 문장에 표시해 두면 달성률에 들어가요.'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 11.5, color: AppColors.muted)),
      ]),
    );
  }
}

/// 상황 묶음 하나의 문장 — 하루 화면과 같은 카드(듣기·말할 수 있음 표시).
class L0SetScreen extends StatefulWidget {
  final String title, id;
  final List<L0Item> items;
  const L0SetScreen({super.key, required this.title, required this.id, required this.items});
  @override
  State<L0SetScreen> createState() => _L0SetScreenState();
}

class _L0SetScreenState extends State<L0SetScreen> {
  Set<String> _known = {};

  @override
  void initState() {
    super.initState();
    Usage.l0Set(widget.id);
    _load();
  }

  @override
  void dispose() {
    DialogueAudio.instance.stop();
    TtsService.instance.stop();
    super.dispose();
  }

  Future<void> _load() async {
    final k = await L0Progress.known();
    if (mounted) setState(() => _known = k);
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        backgroundColor: AppColors.washi,
        appBar: AppBar(title: Text(widget.title, overflow: TextOverflow.ellipsis), actions: const [KoReadingToggleAction()]),
        body: ListView(padding: EdgeInsets.fromLTRB(16, 12, 16, 24 + bottomInset(context)), children: [
          _meter(L0Data.rate(_known, widget.items)),
          const SizedBox(height: 10),
          for (final x in widget.items)
            _card(x, _known.contains(x.id), (v) async {
              await L0Progress.setKnown(x.id, v);
              _load();
            }),
          const SizedBox(height: 4),
          Text(tr('말할 수 있는 문장에 표시해 두면 달성률에 들어가요.'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 11.5, color: AppColors.muted)),
        ]),
      );
}

/// 문장 카드 — 번호·몽골어·읽기·뜻·듣기·말할 수 있음.
Widget _card(L0Item x, bool known, Future<void> Function(bool) onKnown) => Container(
      margin: const EdgeInsets.only(bottom: 8),
      padding: const EdgeInsets.fromLTRB(12, 10, 4, 10),
      decoration: BoxDecoration(color: AppColors.washi, borderRadius: BorderRadius.circular(12), border: Border.all(color: AppColors.line), boxShadow: kCardShadow),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        SizedBox(width: 26, child: Text('${x.n}', style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800, color: AppColors.ai))),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(x.tl, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: AppColors.sumi, height: 1.35)),
            if (x.rd.isNotEmpty) KoReadingText(x.rd, style: const TextStyle(fontSize: 11.5, color: AppColors.sumiLight)),
            Text(x.ko, style: const TextStyle(fontSize: 13.5, color: AppColors.ai, fontWeight: FontWeight.w600)),
          ]),
        ),
        IconButton(tooltip: tr('듣기'), icon: const Icon(Icons.volume_up, color: AppColors.beni, size: 22), onPressed: () => _speak(x)),
        Checkbox(value: known, activeColor: AppColors.matcha, onChanged: (v) => onKnown(v ?? false)),
      ]),
    );

/// 누적 복습 — 한국어를 보고 몽골어로 말해 본 뒤 답을 연다. 「알아요」만 달성률에 든다.
class L0ReviewScreen extends StatefulWidget {
  final int day;
  final List<L0Item> items;
  const L0ReviewScreen({super.key, required this.day, required this.items});
  @override
  State<L0ReviewScreen> createState() => _L0ReviewScreenState();
}

class _L0ReviewScreenState extends State<L0ReviewScreen> {
  late final List<L0Item> _q = [...widget.items]..shuffle();
  int _i = 0, _ok = 0;
  List<String> _cheer = const [];
  bool _open = false;

  @override
  void dispose() {
    DialogueAudio.instance.stop();
    TtsService.instance.stop();
    super.dispose();
  }

  Future<void> _answer(bool know, {bool finish = false}) async {
    await L0Progress.setKnown(_q[_i].id, know);
    if (know) _ok++;
    final end = finish || _i + 1 >= _q.length;
    final asked = _i + 1;
    if (end) {
      await L0Progress.markReviewed(widget.day);
      _cheer = await L0Cheer.record((_ok * 100 / asked).round());
    }
    if (!mounted) return;
    setState(() {
      _i = end ? _q.length : _i + 1;
      _asked = asked;
      _open = false;
    });
  }

  int _asked = 0;

  @override
  Widget build(BuildContext context) {
    final done = _i >= _q.length;
    return Scaffold(
      backgroundColor: AppColors.washi,
      appBar: AppBar(title: Text(done ? tr('누적 복습 끝') : '${tr('누적 복습')} ${_i + 1} / ${_q.length}')),
      body: SafeArea(child: Padding(padding: const EdgeInsets.fromLTRB(20, 12, 20, 20), child: done ? _result() : _card(_q[_i]))),
    );
  }

  Widget _result() {
    final pct = _asked == 0 ? 0 : (_ok * 100 / _asked).round();
    return Column(mainAxisAlignment: MainAxisAlignment.center, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      Text(trf('{0}문장 중 {1}문장을 알아요', [_asked, _ok]), textAlign: TextAlign.center, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: AppColors.sumi)),
      const SizedBox(height: 16),
      _meter(pct),
      const SizedBox(height: 14),
      for (final c in _cheer)
        Container(
          margin: const EdgeInsets.only(bottom: 8),
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
          decoration: BoxDecoration(color: AppColors.washiDeep, borderRadius: BorderRadius.circular(12)),
          child: Text(c, style: const TextStyle(fontSize: 14.5, fontWeight: FontWeight.w700, color: AppColors.sumi, height: 1.4)),
        ),
      const SizedBox(height: 10),
      FilledButton(key: const ValueKey('l0-review-done'), style: FilledButton.styleFrom(backgroundColor: AppColors.ai), onPressed: () => Navigator.of(context).pop(), child: Text(tr('오늘의 새 문장으로'))),
    ]);
  }

  Widget _card(L0Item x) => Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        LinearProgressIndicator(value: _i / _q.length, minHeight: 4, backgroundColor: AppColors.line, color: AppColors.ai),
        const Spacer(),
        Text(x.ko, textAlign: TextAlign.center, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: AppColors.sumi, height: 1.4)),
        const SizedBox(height: 8),
        Text(tr('몽골어로 말해 본 뒤 답을 열어요'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 12.5, color: AppColors.muted)),
        const SizedBox(height: 20),
        if (_open) ...[
          Text(x.tl, textAlign: TextAlign.center, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w900, color: AppColors.ai, height: 1.35)),
          if (x.rd.isNotEmpty) KoReadingText(x.rd, textAlign: TextAlign.center, style: const TextStyle(fontSize: 12.5, color: AppColors.sumiLight)),
          Center(child: IconButton(tooltip: tr('듣기'), icon: const Icon(Icons.volume_up, color: AppColors.beni, size: 26), onPressed: () => _speak(x))),
        ],
        const Spacer(),
        if (!_open)
          FilledButton(
            key: const ValueKey('l0-open'),
            style: FilledButton.styleFrom(backgroundColor: AppColors.sumi, minimumSize: const Size.fromHeight(50)),
            onPressed: () {
              setState(() => _open = true);
              _speak(x);
            },
            child: Text(tr('답 보기')),
          )
        else
          Row(children: [
            Expanded(child: OutlinedButton(key: const ValueKey('l0-no'), style: OutlinedButton.styleFrom(minimumSize: const Size.fromHeight(50)), onPressed: () => _answer(false), child: Text(tr('아직이에요')))),
            const SizedBox(width: 10),
            Expanded(child: FilledButton(key: const ValueKey('l0-yes'), style: FilledButton.styleFrom(backgroundColor: AppColors.matcha, minimumSize: const Size.fromHeight(50)), onPressed: () => _answer(true), child: Text(tr('알아요')))),
          ]),
        TextButton(onPressed: _open ? () => _answer(false, finish: true) : null, child: Text(tr('여기까지만 하기'), style: const TextStyle(fontSize: 12.5))),
      ]);
}
