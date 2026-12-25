import 'package:drift/drift.dart' hide isNull;
import 'package:drift/native.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mn_app/core/prefs.dart';
import 'package:mn_app/data/db/app_database.dart';
import 'package:mn_app/data/db/seed_loader.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 자료 번호가 바뀌어 다시 채워도 학습 기록은 같은 문장에 남아야 한다(2026-12-26).
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late AppDatabase db;
  late SeedLoader seed;
  late Prefs prefs;

  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    prefs = await Prefs.getInstance();
    await prefs.clear(); // Prefs 는 한 번 만든 것을 계속 쓴다
    db = AppDatabase.forTesting(NativeDatabase.memory());
    seed = SeedLoader(db);
    await seed.seedIfNeeded();
  });
  tearDown(() => db.close());

  Future<TurnRow> same(TurnRow t) async => (await db.select(db.turns).get())
      .singleWhere((r) => r.level == t.level && r.episodeId == t.episodeId && r.num == t.num);

  test('다시 채워도 회화·동사 기록이 같은 문장에 남고, 없어진 턴의 기록만 버린다', () async {
    final turns = await db.select(db.turns).get();
    final t = turns[3];
    final when = DateTime(2026, 11, 1);
    await db.into(db.userProgress).insert(UserProgressCompanion.insert(
          turnId: Value(t.id),
          learned: const Value(true),
          favorite: const Value(true),
          lastReviewed: Value(when),
          reviewCount: const Value(5),
        ));
    // 새 자료에는 없는 턴
    final gone = await db.into(db.turns).insert(TurnsCompanion.insert(level: 'L1', num: 999, speaker: 'A', es: 'x'));
    await db.into(db.userProgress).insert(UserProgressCompanion.insert(turnId: Value(gone), learned: const Value(true)));
    const verb = 'явах'; // 동사표는 아직 비어 있지만 기록은 낱말로 남는다
    await db.into(db.verbProgress).insert(VerbProgressCompanion.insert(infinitive: verb, known: const Value(true)));

    await prefs.setInt('db_version', -1);
    await seed.seedIfNeeded();

    expect(await seed.turnCount(), turns.length);
    final now = await same(t);
    expect(now.id, isNot(t.id)); // id 는 정말 새로 매겨진다
    final p = (await db.select(db.userProgress).get()).single;
    expect(p.turnId, now.id);
    expect(p.learned, isTrue);
    expect(p.favorite, isTrue);
    expect(p.reviewCount, 5);
    expect(p.lastReviewed, when);
    expect((await db.select(db.verbProgress).get()).single.infinitive, verb);
  });

  test('다시 넣다가 실패하면 통째로 되돌아가 기록이 남는다', () async {
    final t = (await db.select(db.turns).get())[2];
    await db.into(db.userProgress).insert(UserProgressCompanion.insert(turnId: Value(t.id), learned: const Value(true)));
    await db.customStatement("CREATE TRIGGER stop BEFORE INSERT ON turns BEGIN SELECT RAISE(ABORT, 'stop'); END");
    await prefs.setInt('db_version', -1);
    await expectLater(seed.seedIfNeeded(), throwsA(anything));
    expect((await db.select(db.userProgress).get()).single.turnId, t.id);
    expect((await same(t)).id, t.id);
    expect(await seed.wordCount(), 1500);
    expect(prefs.getInt('db_version'), -1); // 다음에 켤 때 다시 한다

    await db.customStatement('DROP TRIGGER stop');
    await seed.seedIfNeeded();
    expect((await db.select(db.userProgress).get()).single.turnId, (await same(t)).id);
  });

  test('옛 앱이 턴 id 로 적은 말하기 기록도 다시 채운 뒤 같은 문장에 남는다', () async {
    final t = (await db.select(db.turns).get())[4];
    await prefs.setInt('speak_best_${t.id}', 3);
    await prefs.setInt('speak_best_99999', 2); // 주인 없는 기록
    await prefs.setInt('speak_stage', 2);
    await prefs.setInt('db_version', -1);
    await seed.seedIfNeeded();
    expect(prefs.getInt(SeedLoader.speakBestKey(await same(t))), 3);
    expect(prefs.getKeys().where((k) => k.startsWith('speak_best_')).length, 1);
    expect(prefs.getInt('speak_stage'), 2);
  });
}
