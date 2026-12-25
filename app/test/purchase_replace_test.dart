import 'package:flutter_test/flutter_test.dart';
import 'package:in_app_purchase_android/billing_client_wrappers.dart';
import 'package:in_app_purchase_android/in_app_purchase_android.dart';
import 'package:mn_app/data/purchase.dart';

/// 안드로이드에서 구독 기간을 바꿀 때 옛 구독을 넘기는가(이중 구독 방지, 2026-12-25).
GooglePlayPurchaseDetails _p(String id, {int time = 0, PurchaseStateWrapper state = PurchaseStateWrapper.purchased}) =>
    GooglePlayPurchaseDetails.fromPurchase(PurchaseWrapper(
      orderId: 'o_$id', packageName: 'p', purchaseTime: time, purchaseToken: 't_$id', signature: 's', products: [id],
      isAutoRenewing: true, originalJson: '{}', isAcknowledged: true, purchaseState: state)).first;

void main() {
  setUp(() => Purchase.lang = 'mn');

  test('월 → 연: 옛 월 구독을 넘긴다 — 처음 산 지 오래된(자동 갱신된) 구독도', () {
    final old = _p('lang_mn_1m', time: DateTime(2025, 1, 1).millisecondsSinceEpoch);
    expect(Purchase.subToReplace('lang_mn_1y', [old])?.productID, 'lang_mn_1m');
  });

  test('넘기지 않는 것 — 같은 상품·다른 언어·종합·평생·결제 대기', () {
    expect(Purchase.subToReplace('lang_mn_1y', const []), isNull);
    expect(Purchase.subToReplace('lang_mn_1y', [_p('lang_mn_1y')]), isNull);
    expect(Purchase.subToReplace('lang_mn_1y', [_p('lang_kk_1m'), _p('all_1y'), _p('lang_mn_life')]), isNull);
    expect(Purchase.subToReplace('lang_mn_1y', [_p('lang_mn_1m', state: PurchaseStateWrapper.pending)]), isNull);
    expect(Purchase.subToReplace('lang_mn_life', [_p('lang_mn_1m')]), isNull);
    expect(Purchase.subToReplace('all_1y', [_p('lang_mn_1m')]), isNull);
  });

  test('둘이면 가장 최근 것', () {
    expect(Purchase.subToReplace('lang_mn_1y', [_p('lang_mn_1m', time: 1), _p('lang_mn_3m', time: 2)])?.productID, 'lang_mn_3m');
  });

  test('스토어가 돌려준 구독은 첫 구매가 오래됐어도 지금부터 3일은 연다', () {
    final now = DateTime.now();
    final old = Purchase.expiry('lang_mn_1m', _p('lang_mn_1m', time: DateTime(2025, 1, 1).millisecondsSinceEpoch));
    expect(old, greaterThan(now.add(const Duration(days: 2, hours: 23)).millisecondsSinceEpoch));
    expect(old, lessThan(now.add(const Duration(days: 3, minutes: 1)).millisecondsSinceEpoch));
    // 갓 산 1년 구독은 구매 시각 + 기간이 더 길다 · 평생은 기한 없음(0)
    expect(Purchase.expiry('lang_mn_1y', _p('lang_mn_1y', time: now.millisecondsSinceEpoch)), greaterThan(now.add(const Duration(days: 360)).millisecondsSinceEpoch));
    expect(Purchase.expiry('lang_mn_life', _p('lang_mn_life')), 0);
  });
}
