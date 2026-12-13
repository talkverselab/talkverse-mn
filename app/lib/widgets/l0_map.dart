import 'dart:convert';

import 'package:flutter/material.dart' hide Text;

import '../core/embed_env.dart';
import '../core/l10n.dart';
import '../core/theme.dart';
import '../core/tr_text.dart';
import '../services/script_sync.dart';

/// 동네 지도의 장소 하나 — `assets/data/map_places.json`(서버 원고가 있으면 그것). 자리(0~1) = 그림 지도 위 ix·iy.
/// 본보기 = 한국어앱 `features/l0/l0_map.dart`(L0_MAP_GUIDE, 2026-12-13). 핀 자리는 모든 나라 지도가 같다.
class L0Place {
  final String id, name, emoji;
  final double x, y;
  const L0Place(this.id, this.name, this.emoji, this.x, this.y);

  static List<L0Place> parse(String raw) => [
        for (final p in ((jsonDecode(raw) as Map<String, dynamic>)['places'] as List).cast<Map<String, dynamic>>())
          L0Place(p['id'] as String, p['name'] as String, p['emoji'] as String? ?? '📍', ((p['ix'] ?? p['x']) as num).toDouble(), ((p['iy'] ?? p['y']) as num).toDouble()),
      ];

  static Future<List<L0Place>>? _f;
  static void clear() => _f = null;
  static Future<List<L0Place>> load() => _f ??= ScriptSync.instance.load('map_places.json').then(parse).catchError((Object _) => const <L0Place>[]);
}

/// L0 상황 지도 — 몽골 동네 그림(assets/images/map/l0_town.jpg, 서버 art/map/mn) 위에 장소 핀. 핀을 누르면 [onTap].
/// 누르는 칸은 44 이상, 이름표는 핀 사이 너비 안에서 한 줄(외부 리뷰: 핀이 작고 이름이 가려짐).
class L0PlaceMap extends StatelessWidget {
  final List<L0Place> places;
  final Map<String, int> done; // 장소별 끝낸 묶음 수
  final Map<String, int> total; // 장소별 묶음 수
  final void Function(L0Place) onTap;
  const L0PlaceMap({super.key, required this.places, required this.done, required this.total, required this.onTap});

  @override
  Widget build(BuildContext context) => AspectRatio(
        aspectRatio: 3 / 2,
        child: Container(
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(borderRadius: BorderRadius.circular(18), border: Border.all(color: AppColors.line), color: const Color(0xFFEAF4E4)),
          child: LayoutBuilder(builder: (context, c) {
            // 동그라미는 작게, 누르는 칸(동그라미+이름표, 이름표 너비)은 44 이상 — 위아래 핀(집↔학교 0.22)과 겹치지 않게(12-13 컷)
            final pin = (c.maxWidth / 12).clamp(30.0, 52.0);
            // 가장 가까운 두 핀의 가로 간격(0.19)보다 조금 좁게 — 이름표끼리 닿지 않는다
            final label = (c.maxWidth * 0.18).clamp(44.0, 130.0);
            return Stack(children: [
              Positioned.fill(
                child: Image.asset(assetPath('assets/images/map/l0_town.jpg'), fit: BoxFit.cover, errorBuilder: (_, _, _) => const SizedBox.shrink()),
              ),
              for (final p in places)
                Positioned(
                  left: p.x * c.maxWidth - label / 2,
                  top: p.y * c.maxHeight - pin * 0.9,
                  width: label,
                  child: _Pin(place: p, size: pin, done: done[p.id] ?? 0, total: total[p.id] ?? 0, onTap: () => onTap(p)),
                ),
            ]);
          }),
        ),
      );
}

class _Pin extends StatelessWidget {
  final L0Place place;
  final double size;
  final int done, total;
  final VoidCallback onTap;
  const _Pin({required this.place, required this.size, required this.done, required this.total, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final all = total > 0 && done >= total;
    return Semantics(
      button: true,
      label: tr(place.name),
      child: GestureDetector(
        key: ValueKey('l0-pin-${place.id}'),
        behavior: HitTestBehavior.opaque,
        onTap: onTap,
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          Stack(clipBehavior: Clip.none, children: [
            Container(
              width: size,
              height: size,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: Colors.white,
                shape: BoxShape.circle,
                border: Border.all(color: all ? AppColors.matcha : AppColors.sumi, width: 2),
                boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.16), blurRadius: 6, offset: const Offset(0, 2))],
              ),
              child: Text(place.emoji, style: TextStyle(fontSize: size * 0.44)),
            ),
            if (total > 0)
              Positioned(
                right: -8,
                top: -4,
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 1),
                  decoration: BoxDecoration(color: done > 0 ? AppColors.matcha : AppColors.muted, borderRadius: BorderRadius.circular(10), border: Border.all(color: Colors.white, width: 1.5)),
                  child: Text('$done/$total', style: const TextStyle(fontSize: 10, fontWeight: FontWeight.w900, color: Colors.white)),
                ),
              ),
          ]),
          const SizedBox(height: 2),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 1),
            decoration: BoxDecoration(color: Colors.white.withValues(alpha: 0.92), borderRadius: BorderRadius.circular(8)),
            // 한 줄, 길면 글자를 줄인다(「Underpas/s」처럼 낱말이 끊기지 않게)
            child: FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(tr(place.name), maxLines: 1, softWrap: false, style: TextStyle(fontSize: (size * 0.3).clamp(10.0, 12.5), height: 1.15, fontWeight: FontWeight.w800, color: AppColors.sumi)),
            ),
          ),
        ]),
      ),
    );
  }
}
