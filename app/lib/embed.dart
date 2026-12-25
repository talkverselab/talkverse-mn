import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart' hide Text;

import 'core/embed_env.dart';
import 'core/l10n.dart';
import 'core/platform.dart';
import 'core/theme.dart';
import 'core/tr_text.dart';
import 'data/account.dart';
import 'data/db/app_database.dart';
import 'data/db/seed_loader.dart';
import 'data/purchase.dart';
import 'services/tts_service.dart';
import 'screens/main_screen.dart';
import 'screens/ui_lang_select_screen.dart';
import 'screens/sync_screen.dart';
import 'services/usage.dart';
import 'services/achievement_service.dart';
import 'services/content_sync.dart';
import 'services/ko_reading.dart';
import 'services/learner_prefs.dart';
import 'services/script_sync.dart';

export 'core/embed_env.dart' show embedded;

/// 통합 앱(Talkverse) 연결점 — `~/talkverse/talkverse-app/EMBED_GUIDE.md`(2026-11-09, 일본어앱 d0da8b6 와 같은 방식).
/// 단독 앱 `main()`: `await embedInit(standalone: true)` → `runApp(embedApp(onOrientation: …))`.
/// 통합 앱: `await embedInit()` → 이 언어 화면을 열 때 `embedApp(onSwitchLanguage: …)`.

late final AppDatabase appDb;
bool _inited = false;

/// 켤 때 시간이 걸리는 일(낱말 넣기·서버 원고·그림 목록)의 결과 — null 이면 하는 중([StartingScreen]), 끝나면 내려받기 화면을 띄울지.
final ValueNotifier<bool?> _startup = ValueNotifier(null);

/// 「다른 언어 배우기」 — 통합 앱이 넘긴 콜백(없으면 메뉴를 안 보인다).
VoidCallback? switchLanguage;

/// 초기화(화면 방향·runApp 제외). 여러 번 불러도 한 번만 한다.
/// 기기 안 설정만 읽고 바로 돌아온다 — 오래 걸리는 일은 [_startupWork] 가 첫 화면을 그린 뒤에 한다(uk 12-25: 인터넷이 느리면 25초까지 로고만 보였다).
Future<void> embedInit({bool standalone = false}) async {
  if (_inited) return;
  _inited = true;
  embedded = !standalone;
  WidgetsFlutterBinding.ensureInitialized();
  appDb = AppDatabase();
  await KoReadingPrefs.load();
  await UiLang.init(); // 화면 언어(설명 언어) — 번역 묶음은 서버 원고로도 받는다
  await LearnerPrefs.load(); // 학습자 이름·성별 — 화자 A 의 목소리·{name}
  await AchievementService.instance.load(); // 성과(편 완주·그림 카드)
  Account.load(); // Talkverse ID — 저장된 로그인 표시 + 뒤에서 토큰 갱신(기다리지 않음)
  Usage.init().ignore(); // 화면 열람 기록(환불 규정의 열람률) — 실패해도 앱에는 영향 없음
  // 통합 앱이면 스토어 구매 스트림은 공용 결제가 듣고 이 언어 상품만 Purchase.onPurchaseUpdates 로 넘긴다
  Purchase.ownStream = standalone;
  Purchase.configure('mn', kMnPlans); // 상품 ID·가격 = ~/talkverse/PRICING.md(2026-11-09 사용자 확정)
  _startupWork().then((v) => _startup.value = v); // 기다리지 않는다
}

/// 첫 화면을 그린 뒤 셋을 함께 한다. 하나가 실패해도 앱은 열린다.
Future<bool> _startupWork() async {
  Future<void> seed() async {
    try {
      await SeedLoader(appDb).seedIfNeeded();
    } catch (e) {
      debugPrint('SeedLoader: $e'); // 번호를 저장하지 않았으니 다음에 켤 때 다시 넣는다
    }
  }

  // 회화 원고는 켤 때마다 무조건 서버 판을 확인해 받는다 — 그림 내려받기(선택·「나중에」)와 따로(일본어앱 빌드 114, 사용자 지시 2026-11-17).
  // 느린 망에서는 startupWait 까지만 기다리고 앱을 연다(받기는 뒤에서 이어지고, 끝나면 회화 목록과 번역 묶음을 다시 읽는다).
  Future<void> script() async {
    try {
      await ScriptSync.instance.refresh().then((changed) async {
        if (changed) await UiLang.reload();
      }).timeout(ScriptSync.startupWait);
    } catch (_) {}
  }

  // 그림(장면 컷·단어 그림): 여기서는 목록만 받는다. 새 그림이 있으면 내려받기 화면이 크기를 보이고 묻는다(12-25).
  // 목록은 첫 설치 때만 10초까지 기다리고(내려받기 화면을 띄울지 정해야 한다), 한 번 물어본 뒤로는 원고와 같은 시간까지만.
  Future<bool> art() async {
    try {
      final v = WidgetsBinding.instance.platformDispatcher.views.first;
      final wide = v.physicalSize.shortestSide / v.devicePixelRatio >= 600;
      final wait = await ContentSync.instance.askedBefore() ? ScriptSync.startupWait : const Duration(seconds: 10);
      return await ContentSync.instance.init(large: wide).timeout(wait);
    } catch (_) {
      return false;
    }
  }

  final (_, _, syncFirst) = await (seed(), script(), art()).wait;
  return syncFirst;
}

/// 앱 전체 알림 띠 — 눌렀는데 소리가 없을 때 알린다(외부 리뷰 12-13).
final _messenger = GlobalKey<ScaffoldMessengerState>();
bool _noAudioHooked = false;
void _hookNoAudio() {
  if (_noAudioHooked) return;
  _noAudioHooked = true;
  TtsService.noAudio.addListener(() => _messenger.currentState
    ?..hideCurrentSnackBar()
    ..showSnackBar(SnackBar(content: Text(tr('아직 음성이 없는 낱말·문장입니다.')), duration: const Duration(seconds: 2))));
}

/// runApp 에 넘기는 위젯. [onSwitchLanguage] 가 있으면 프로필 설정 맨 위에 「다른 언어 배우기」.
/// [onOrientation] = 단독 앱이 화면 방향을 다시 계산할 때(통합 앱은 넘기지 않는다).
Widget embedApp({VoidCallback? onSwitchLanguage, void Function(double shortest)? onOrientation}) {
  switchLanguage = onSwitchLanguage;
  _hookNoAudio();
  return GermanUniverseApp(startup: _startup, onOrientation: onOrientation);
}

class GermanUniverseApp extends StatelessWidget {
  /// 켤 때 할 일의 결과(null = 하는 중).
  final ValueListenable<bool?> startup;
  final void Function(double shortest)? onOrientation;
  const GermanUniverseApp({super.key, required this.startup, this.onOrientation});

  @override
  Widget build(BuildContext context) {
    // 표시 언어가 바뀌면 key 가 바뀌어 앱 전체가 새로 그려진다 (홈으로 돌아감).
    return ValueListenableBuilder<String>(
      valueListenable: UiLang.notifier,
      builder: (context, lang, _) => MaterialApp(
        scaffoldMessengerKey: _messenger,
        key: ValueKey('app-$lang'),
        title: tr('몽골어유니버스'),
        debugShowCheckedModeBanner: false,
        theme: AppTheme.light(),
        darkTheme: AppTheme.dark(),
        themeMode: ThemeMode.light,
        // 아이폰 Dynamic Type·갤럭시 글자 크기 설정이 커도 타일이 깨지지 않게 1.2배까지만
        builder: (context, child) {
          final mq = MediaQuery.of(context);
          if (onOrientation != null) WidgetsBinding.instance.addPostFrameCallback((_) => onOrientation!(mq.size.shortestSide));
          return MediaQuery(
            data: mq.copyWith(textScaler: mq.textScaler.clamp(maxScaleFactor: 1.2)),
            child: Builder(builder: (c) => avoidDisplayFeatures(c, child ?? const SizedBox.shrink())), // 듀오 옆 상태 표시줄·경첩 비키기(core/platform.dart, 외부 리뷰 12-13)
          );
        },
        home: ValueListenableBuilder<bool?>(
          valueListenable: startup,
          builder: (_, syncFirst, _) => switch (syncFirst) {
            null => const StartingScreen(),
            true when !SyncScreen.passed => const SyncScreen(next: _LangGate()),
            _ => const _LangGate(),
          },
        ),
      ),
    );
  }
}

/// 켤 때 할 일을 하는 동안 바로 보이는 시작 화면 — 이어지는 내려받기 화면과 같은 바탕·이름.
class StartingScreen extends StatelessWidget {
  const StartingScreen({super.key});

  @override
  Widget build(BuildContext context) => Scaffold(
        backgroundColor: AppColors.washi,
        body: Center(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            ShaderMask(
              shaderCallback: (r) => AppColors.wordmark.createShader(r),
              child: Text(tr('몽골어유니버스'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w900, color: Colors.white)),
            ),
            const SizedBox(height: 28),
            const SizedBox(width: 28, height: 28, child: CircularProgressIndicator(strokeWidth: 3, color: AppColors.beni)),
          ]),
        ),
      );
}

/// 처음 켰을 때 화면 언어부터 고른다(43개국 출시, 2026-12-03). 한 번 고르면 바로 홈.
class _LangGate extends StatefulWidget {
  const _LangGate();

  @override
  State<_LangGate> createState() => _LangGateState();
}

class _LangGateState extends State<_LangGate> {
  @override
  Widget build(BuildContext context) =>
      UiLang.chosen ? const MainScreen() : UiLangSelectScreen(onDone: () => setState(() {}));
}
