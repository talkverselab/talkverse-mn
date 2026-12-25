import 'package:flutter/material.dart' hide Text;

import '../core/tr_text.dart';

import '../core/l10n.dart';
import '../core/theme.dart';
import '../services/content_sync.dart';

/// 그림(장면 컷·단어 그림) 내려받기 화면 — 개수·크기를 먼저 보이고 「지금 받기 / 나중에」를 묻는다(12-25, 독일어앱과 같게).
/// 「지금 받기」를 누르기 전에는 받지 않고, 「나중에」·「그만 받기」는 정말 멈춘다.
/// [next] 가 있으면 켤 때(끝나면 그 화면으로), 없으면 프로필 설정에서 연 것(끝나면 닫는다).
class SyncScreen extends StatefulWidget {
  final Widget? next;
  const SyncScreen({super.key, this.next});

  /// 한 번 지나갔으면 화면 언어를 바꿔 앱이 다시 그려져도 다시 띄우지 않는다(uk 12-10 00:55).
  static bool passed = false;

  @override
  State<SyncScreen> createState() => _SyncScreenState();
}

class _SyncScreenState extends State<SyncScreen> {
  final _sync = ContentSync.instance;
  bool _left = false;
  bool _started = false;
  int _failed = 0;
  bool _listing = false; // 설정에서 열었는데 목록이 아직 없어 받는 중

  bool get _fromSettings => widget.next == null;

  @override
  void initState() {
    super.initState();
    if (_fromSettings && !_sync.listed) _list();
  }

  @override
  void dispose() {
    _stop();
    super.dispose();
  }

  /// 뒤로 가기로 닫아도 몰래 이어 받지 않는다. 나가는 순간 한 번만 멈춘다 —
  /// 치워질 때(dispose)는 그 뒤라, 그때 멈추면 새로 연 화면의 받기를 끊는다.
  void _stop() {
    if (_started && !_left) _sync.cancel();
    _left = true;
  }

  void _list() {
    _listing = true;
    _sync.list().whenComplete(() {
      if (mounted) setState(() => _listing = false);
    });
  }

  Future<void> _start() async {
    setState(() {
      _started = true;
      _failed = 0;
    });
    final ended = await _sync.download();
    if (!mounted || _left) return;
    if (!ended) {
      setState(() => _started = false); // 다른 데서 멈춘 것 — 「받지 못했어요」가 아니다
      return;
    }
    final left = _sync.left;
    if (left > 0) {
      setState(() => _failed = left);
    } else if (_fromSettings) {
      setState(() => _started = false); // 「모두 받았어요」를 보인다
    } else {
      _go();
    }
  }

  void _later() {
    _sync.later().ignore();
    _go();
  }

  void _go() {
    _left = true;
    final next = widget.next;
    if (next == null) {
      Navigator.of(context).pop();
      return;
    }
    SyncScreen.passed = true;
    Navigator.of(context).pushReplacement(PageRouteBuilder(
      pageBuilder: (_, _, _) => next,
      transitionsBuilder: (_, a, _, child) => FadeTransition(opacity: a, child: child),
      transitionDuration: const Duration(milliseconds: 350),
    ));
  }

  Widget _note(String s, {Color color = AppColors.sumiLight, FontWeight? weight}) =>
      Text(s, textAlign: TextAlign.center, style: TextStyle(fontSize: 13, color: color, height: 1.5, fontWeight: weight));

  Widget _main(String s, VoidCallback onTap) => FilledButton(
        onPressed: onTap,
        style: FilledButton.styleFrom(backgroundColor: AppColors.beni, foregroundColor: Colors.white, minimumSize: const Size.fromHeight(50), shape: const StadiumBorder()),
        child: Text(s, textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.w800)),
      );

  Widget _sub(String s, VoidCallback onTap) => OutlinedButton(
        onPressed: onTap,
        style: OutlinedButton.styleFrom(foregroundColor: AppColors.sumi, minimumSize: const Size.fromHeight(46), side: const BorderSide(color: AppColors.line), shape: const StadiumBorder()),
        child: Text(s, textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.w700)),
      );

  List<Widget> _ask() {
    if (_listing) return const [Center(child: CircularProgressIndicator(strokeWidth: 3, color: AppColors.beni))];
    if (!_sync.listed) {
      return [
        _note(tr('그림 목록을 받지 못했어요. 인터넷 연결을 확인해 주세요.')),
        const SizedBox(height: 22),
        _main(tr('다시 시도'), () => setState(_list)),
        const SizedBox(height: 10),
        _sub(tr('닫기'), _go),
      ];
    }
    final (n, mb) = _sync.estimate;
    if (n == 0) return [_note(tr('그림을 모두 받았어요.')), const SizedBox(height: 22), _sub(_fromSettings ? tr('닫기') : tr('앱 열기'), _go)];
    return [
      if (!_fromSettings) ...[_note(tr('처음 한 번만 그림을 내려받습니다. 다음부터는 바로 열립니다.')), const SizedBox(height: 14)],
      Text(trf('그림 {0}장 · 약 {1}MB', [n, mb]), textAlign: TextAlign.center, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: AppColors.sumi)),
      const SizedBox(height: 8),
      _note(tr('와이파이에서 받기를 권해요.')),
      if (!_fromSettings) _note(tr('「나중에」를 고르면 받지 않고 앱을 엽니다. 프로필의 「그림 내려받기」에서 언제든 받을 수 있어요.')),
      const SizedBox(height: 22),
      _main(tr('지금 받기'), _start),
      const SizedBox(height: 10),
      _sub(tr('나중에'), _later),
    ];
  }

  List<Widget> _running(SyncProgress p) => [
        ClipRRect(
          borderRadius: BorderRadius.circular(8),
          child: LinearProgressIndicator(value: p.total == 0 ? null : p.ratio, minHeight: 10, backgroundColor: AppColors.washiDeep, color: AppColors.beni),
        ),
        const SizedBox(height: 10),
        Text('${p.done} / ${p.total}', textAlign: TextAlign.center, style: const TextStyle(fontSize: 12, color: AppColors.muted)),
        const SizedBox(height: 24),
        if (_failed > 0) ...[
          _note(trf('그림 {0}장을 받지 못했어요.', [_failed]), color: AppColors.beni, weight: FontWeight.w700),
          const SizedBox(height: 10),
          _main(tr('다시 받기'), _start),
          const SizedBox(height: 10),
        ],
        _sub(_fromSettings ? (_failed > 0 ? tr('닫기') : tr('그만 받기')) : (_failed > 0 ? tr('앱 열기') : tr('그만 받고 앱 열기')), _later),
      ];

  @override
  Widget build(BuildContext context) => PopScope(
      onPopInvokedWithResult: (didPop, _) {
        if (didPop) _stop();
      },
      child: Scaffold(
        backgroundColor: AppColors.washi,
        body: SafeArea(
          child: Center(
            child: SingleChildScrollView(
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 420),
                child: Padding(
                  padding: const EdgeInsets.all(28),
                  child: ValueListenableBuilder<SyncProgress>(
                    valueListenable: _sync.progress,
                    builder: (context, p, _) => Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                      Center(child: ShaderMask(shaderCallback: (r) => AppColors.wordmark.createShader(r), child: Text(tr('몽골어유니버스'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w900, color: Colors.white)))),
                      const SizedBox(height: 28),
                      Text(_started && _failed == 0 ? tr('그림을 내려받는 중') : tr('그림 내려받기'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: AppColors.sumi)),
                      const SizedBox(height: 12),
                      ...(_started ? _running(p) : _ask()),
                    ]),
                  ),
                ),
              ),
            ),
          ),
        ),
      ));
}
