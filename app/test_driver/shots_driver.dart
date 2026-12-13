import 'dart:io';

import 'package:integration_test/integration_test_driver_extended.dart';

/// 컷 저장 드라이버 — 테스트의 binding.takeScreenshot(이름) 을 SHOT_OUT 폴더에 <이름>.png 로.
/// Flutter 3.50 의 flutter drive 는 기기 print 를 넘기지 않아 pane_shots.py 의 SHOT: 방식이 안 된다(12-13).
Future<void> main() => integrationDriver(onScreenshot: (name, bytes, [args]) async {
      final dir = Platform.environment['SHOT_OUT'] ?? 'build/shots';
      await File('$dir/$name.png').create(recursive: true).then((f) => f.writeAsBytes(bytes));
      return true;
    });
