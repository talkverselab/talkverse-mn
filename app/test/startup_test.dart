import 'dart:async';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/embed_env.dart' as env;
import 'package:mn_app/core/ui_lang.dart';
import 'package:mn_app/embed.dart';
import 'package:mn_app/screens/dialogue_screen.dart';
import 'package:mn_app/screens/sync_screen.dart';
import 'package:mn_app/screens/ui_lang_select_screen.dart';
import 'package:mn_app/services/dialogue_service.dart';
import 'package:mn_app/services/script_sync.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 켤 때 할 일이 끝나지 않아도 첫 화면은 바로 그려진다(uk 12-25 20:45). 통합 앱(embedded)도 같은 길을 지난다.
class _NoAnswer extends HttpOverrides {
  int asked = 0;
  @override
  HttpClient createHttpClient(SecurityContext? context) => _SilentClient(() => asked++);
}

class _SilentClient implements HttpClient {
  _SilentClient(this.onAsk);
  final void Function() onAsk;
  @override
  Future<HttpClientRequest> getUrl(Uri url) {
    onAsk();
    return Completer<HttpClientRequest>().future; // 끝내 답이 없는 서버
  }

  @override
  Future<HttpClientRequest> openUrl(String method, Uri url) => getUrl(url);
  @override
  dynamic noSuchMethod(Invocation invocation) => null;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dir = Directory.systemTemp.createTempSync('startup');
  setUpAll(() => TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path));
  tearDownAll(() => dir.deleteSync(recursive: true));

  test('서버 원고는 3초까지만 기다린다', () => expect(ScriptSync.startupWait, const Duration(seconds: 3)));

  testWidgets('하는 중 → 시작 화면, 끝나면 언어 고르기(받을 그림이 없을 때)', (t) async {
    UiLang.chosen = false;
    final st = ValueNotifier<bool?>(null);
    await t.pumpWidget(GermanUniverseApp(startup: st));
    expect(find.byType(StartingScreen), findsOneWidget);
    st.value = false;
    await t.pump();
    expect(find.byType(StartingScreen), findsNothing);
    expect(find.byType(UiLangSelectScreen), findsOneWidget);
    expect(find.byType(SyncScreen), findsNothing);
    expect(t.takeException(), isNull);
  });

  testWidgets('늦게 온 원고가 떠 있는 회화 목록에 보인다', (t) async {
    final svc = DialogueService.instance;
    Dialogue ep(String id, String title) => Dialogue.fromJson({
          'id': id, 'region': 'R1', 'island': 'friends', 'title': title, 'emoji': '💬', 'scene': '', 'free': true, 'speakers': {'A': '{name}'},
          'turns': [{'num': 1, 'speaker': 'A', 'tl': 'Сайн уу?', 'rd': '센오', 'ko': '안녕?'}],
        });
    addTearDown(() => svc.debugSetAll([]));
    svc.debugSetAll([ep('r1_friends_a1', 'OLD')]);
    await t.pumpWidget(const MaterialApp(home: DialogueListScreen(region: 'R1', island: 'friends')));
    expect(find.textContaining('OLD'), findsOneWidget);
    svc.debugSetAll([ep('r1_friends_a1', 'NEW'), ep('r1_friends_a2', 'ADDED')]);
    svc.revision.value++;
    await t.pump();
    expect(find.textContaining('OLD'), findsNothing);
    expect(find.textContaining('NEW'), findsOneWidget);
    expect(find.textContaining('ADDED'), findsOneWidget);
  });

  testWidgets('통합 앱 — 서버가 답하지 않아도 embedInit 이 바로 끝나고 시작 화면이 보이며, 기다림이 끝나면 넘어간다', (t) async {
    SharedPreferences.setMockInitialValues({});
    final net = _NoAnswer();
    final old = HttpOverrides.current;
    HttpOverrides.global = net;
    addTearDown(() => HttpOverrides.global = old);
    final sw = Stopwatch()..start();
    await t.runAsync(() => embedInit());
    expect(sw.elapsed, lessThan(const Duration(seconds: 3)));
    expect(env.embedded, isTrue);
    await t.pumpWidget(embedApp(onSwitchLanguage: () {}));
    expect(find.byType(StartingScreen), findsOneWidget);
    expect(net.asked, greaterThan(0), reason: '서버 확인은 이미 뒤에서 돌고 있다');
    await t.runAsync(() => Future<void>.delayed(const Duration(seconds: 11))); // 첫 설치 = 그림 목록을 10초까지
    await t.pump();
    expect(find.byType(StartingScreen), findsNothing);
    expect(find.byType(UiLangSelectScreen), findsOneWidget);
    expect(t.takeException(), isNull);
  });
}
