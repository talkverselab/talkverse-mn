import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/screens/sync_screen.dart';
import 'package:mn_app/services/content_sync.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 그림은 「지금 받기」를 누르기 전에는 받지 않고, 「나중에」·「그만 받기」는 정말 멈춘다(uk 12-25).
class _Server extends HttpOverrides {
  static const total = 30;
  final files = <String>[]; // 받아 간 그림
  Completer<void>? gate; // 있으면 그림은 이것이 끝나거나 연결이 끊길 때까지 답이 없다
  bool down = false;
  @override
  HttpClient createHttpClient(SecurityContext? context) => _Client(this);
}

class _Client implements HttpClient {
  _Client(this.s);
  final _Server s;
  final _closed = Completer<void>();
  @override
  Duration? connectionTimeout;
  @override
  void close({bool force = false}) {
    if (!_closed.isCompleted) _closed.complete();
  }

  @override
  Future<HttpClientRequest> getUrl(Uri u) async {
    if (s.down || _closed.isCompleted) throw const SocketException('끊김');
    if (u.path.endsWith('/scene/manifest')) return _Req('{"items":[]}');
    if (u.path.endsWith('/manifest')) {
      return _Req(json.encode({'items': [for (var i = 0; i < _Server.total; i++) {'key_512': 'w/$i.webp?v=1'}]}));
    }
    s.files.add(u.path);
    if (s.gate != null) {
      await Future.any([s.gate!.future, _closed.future]);
      if (_closed.isCompleted) throw const SocketException('끊김');
    }
    return _Req('x');
  }

  @override
  dynamic noSuchMethod(Invocation i) => null;
}

class _Headers implements HttpHeaders {
  @override
  dynamic noSuchMethod(Invocation i) => null;
}

class _Req implements HttpClientRequest {
  _Req(this.body);
  final String body;
  @override
  final HttpHeaders headers = _Headers();
  @override
  Future<HttpClientResponse> close() async => _Res(body);
  @override
  dynamic noSuchMethod(Invocation i) => null;
}

class _Res extends StreamView<List<int>> implements HttpClientResponse {
  _Res(String b) : super(Stream.value(utf8.encode(b)));
  @override
  int get statusCode => 200;
  @override
  dynamic noSuchMethod(Invocation i) => null;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dir = Directory.systemTemp.createTempSync('sync');
  final s = _Server();
  setUpAll(() {
    SharedPreferences.setMockInitialValues({});
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
        .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path);
  });
  tearDownAll(() => dir.deleteSync(recursive: true));

  // 한 기기에서 차례로 겪는 일이라 한 시험으로 잇는다(ContentSync 는 하나뿐).
  testWidgets('묻기 → 나중에 → 다시 안 물음 → 설정에서 받다가 멈춤 → 이어 받기', (t) async {
    HttpOverrides.global = s;
    addTearDown(() => HttpOverrides.global = null);
    final sync = ContentSync.instance;
    Future<void> settle() async {
      for (var i = 0; i < 8; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 60)));
        await t.pump(const Duration(milliseconds: 400));
      }
    }

    Future<void> tap(String label) async {
      await t.runAsync(() => t.tap(find.text(label)));
      await settle();
    }

    // 멈춤 뒤 정리는 바쁜 기계에서 늦을 수 있다 — 10초 안에 끝나야 한다
    Future<void> stopped() async {
      for (var i = 0; i < 100 && sync.progress.value.running; i++) {
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
        await t.pump();
      }
      expect(sync.progress.value.running, isFalse);
    }

    // 인터넷 없이 켠 뒤 설정에서 열면 알리고, 연결되면 다시 시도로 목록을 받는다
    s.down = true;
    expect(await t.runAsync(() => sync.init()), isFalse);
    expect(sync.listed, isFalse);
    await t.pumpWidget(const MaterialApp(home: SyncScreen()));
    await settle();
    expect(find.textContaining('목록을 받지 못했어요'), findsOneWidget);
    s.down = false;
    await tap('다시 시도');
    expect(find.text('지금 받기'), findsOneWidget);
    await t.pumpWidget(const SizedBox());

    // 처음 켤 때: 묻기만 하고 받지 않는다
    expect(await t.runAsync(() => sync.init()), isTrue);
    expect(sync.estimate, (_Server.total, 1));
    await t.pumpWidget(const MaterialApp(home: SyncScreen(next: Text('HOME'))));
    await settle();
    expect(find.textContaining('${_Server.total}'), findsOneWidget);
    expect(find.text('와이파이에서 받기를 권해요.'), findsOneWidget);
    expect(s.files, isEmpty);
    await tap('나중에');
    expect(find.text('HOME'), findsOneWidget);
    expect(s.files, isEmpty, reason: '「나중에」는 뒤에서도 받지 않는다');
    expect(await t.runAsync(() => sync.init()), isFalse, reason: '같은 그림이면 다시 묻지 않는다');
    expect(await t.runAsync(() => sync.askedBefore()), isTrue);

    // 설정에서 받다가 멈춘다
    final nav = GlobalKey<NavigatorState>();
    await t.pumpWidget(MaterialApp(key: UniqueKey(), navigatorKey: nav, home: const Text('PROFILE')));
    nav.currentState!.push(MaterialPageRoute<void>(builder: (_) => const SyncScreen()));
    await settle();
    s.gate = Completer();
    await tap('지금 받기');
    // 바쁜 기계에서는 받기 시작이 늦을 수 있다 — 10초 안에 시작해야 한다
    for (var i = 0; i < 100 && s.files.isEmpty; i++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 100)));
      await t.pump();
    }
    await settle();
    final asked = s.files.length;
    expect(asked, inInclusiveRange(1, 6));
    await tap('그만 받기');
    expect(find.text('PROFILE'), findsOneWidget);
    await stopped();
    expect(s.files.length, asked, reason: '멈춘 뒤에는 더 받지 않는다');
    expect(sync.left, _Server.total);

    // 뒤로 가기로 닫아도 멈춘다
    nav.currentState!.push(MaterialPageRoute<void>(builder: (_) => const SyncScreen()));
    await settle();
    await tap('지금 받기');
    nav.currentState!.pop();
    await settle();
    await stopped();

    // 받기→멈춤→받기→멈춤을 빨리 눌러도 멈춘 채로 있다
    await t.runAsync(() async {
      final a = sync.download();
      sync.cancel();
      final b = sync.download(); // 앞의 것이 정리되길 기다리는 중
      sync.cancel();
      final n = s.files.length;
      expect(await a, isFalse);
      expect(await b.timeout(const Duration(seconds: 3), onTimeout: () => true), isFalse);
      expect(s.files.length, n);
      expect(sync.progress.value.running, isFalse);
    });

    // 뒤로 나온 화면이 늦게 치워져도 새로 연 화면의 받기를 끊지 않는다
    nav.currentState!.push(MaterialPageRoute<void>(builder: (_) => const SyncScreen()));
    await settle();
    await tap('지금 받기');
    nav.currentState!.pop();
    nav.currentState!.push(MaterialPageRoute<void>(builder: (_) => const SyncScreen()));
    await t.pump();
    await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 60)));
    await t.pump(const Duration(milliseconds: 20));
    t.widgetList<FilledButton>(find.byType(FilledButton)).last.onPressed!();
    await settle(); // 앞 화면은 이 사이에 치워진다
    expect(sync.progress.value.running, isTrue);
    expect(find.textContaining('받지 못했어요'), findsNothing);
    await tap('그만 받기');
    await stopped();

    // 이어 받아 끝낸다
    s.gate = null;
    nav.currentState!.push(MaterialPageRoute<void>(builder: (_) => const SyncScreen()));
    await settle();
    await tap('지금 받기');
    await settle();
    expect(sync.left, 0);
    expect(find.text('그림을 모두 받았어요.'), findsOneWidget);
    expect(await t.runAsync(() => sync.init()), isFalse);
    expect(t.takeException(), isNull);
  });
}
