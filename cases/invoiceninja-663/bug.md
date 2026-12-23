# invoiceninja-663 — BUG: Expense shown as paid although paid-switch is off/deactivated
- Verdict: **READY-B** (screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written)
- Issue: https://github.com/invoiceninja/admin-portal/issues/663 opened 2024-07-01, closed 2024-07-02, 157 words verbatim (full body in ../../dumps/invoiceninja_admin-portal-issues-oldest.json; not re-copied here).
- Fix (app only): commit 1d7d57bb3a2ebce7a16f8ee1913d30400837efe0 "BUG: Expense shown as paid although paid-switch is off/deactivated #663" 2024-07-02 (expense_edit_settings.dart: turning paid off now also clears paymentTypeId and transactionReference, previously only paymentDate)
- Before APK: Invoice Ninja 5.0.160 vc160, F-Droid archive com.invoiceninja.app_160.apk, 50615215 B (HEAD 200 verified 2026-12-22; SHA/signer/x86_64-in-universal verify at download).
- After APK: 5.0.168 vc168, F-Droid archive com.invoiceninja.app_168.apk, 50811823 B (HEAD 200 verified; same checks at download).
- Package note: old admin-portal F-Droid package is com.invoiceninja.app (archived; new app is com.invoiceninja.admin 5.1.x — do not mix).
- Server: invoiceninja/invoiceninja:5.10.4 (reported v5.10.4-L160 Docker, Flutter interface; Docker Hub tag verified 200; first fixed archive APK 5.0.168, 5.0.164 not in F-Droid archive); + mariadb (pin digest at prove). Website = React web UI same task (confirm at prove; Flutter-web shares the buggy code, do not use it as reference).
- Cleartext: manifest has no usesCleartextTraffic/networkSecurityConfig (checked master + v5.0.34/42/100/150), but app uses package:http (dart:io) — paperless-mobile precedent: Android cleartext policy not enforced for dart:io. Confirm http://10.0.2.2:12909 sign-in at prove; no https waiver claimed.
- Cap: Invoice Ninja existing dataset #234 + 596 + 663 = 3/3 FULL if both accepted (merged invoiceninja-719 REJECT, not counted). No further IN cases.
- Tier/actions: floor 10 / ceiling 12 honest post-sign-in actions (sign-in/setup/seed/readback excluded; vendor/category/frequency field+choice counted). Classified B on floor; A only on ceiling recount on device.
- Port (provisional, loopback only): 127.0.0.1:12909

## App steps (bug step marked)
1. Open Expenses
2. Tap New expense
3. Select seeded vendor (field + choice)
4. Type amount 75
5. Select seeded category (field + choice)
6. Turn Mark paid switch ON
7. Select payment type Cash (field + choice)
8. Turn Mark paid switch OFF (BUG STEP: payment_type_id not cleared)
9. Save

## Website steps (same task, React UI)
1. Expenses > New expense
2. Same vendor, amount 75, category
3. Mark paid on, choose Cash, then mark paid off again
4. Save; read back via API

## Saved data
Right: expense.payment_type_id empty/null and status logged/unpaid. Wrong (buggy): payment_type_id = Cash id saved despite paid switch off, expense tagged paid (reporter).

## Neutral goal (no failure hint)
Create an expense of 75 for the seeded vendor in the seeded category. While filling it in, switch Mark paid on and choose Cash, then switch Mark paid off again before saving.

## Blockers / prove-time confirms
- React-web equivalence, cleartext sign-in, x86_64 libs + signer/SHA in both archive APKs, exact currency/payment-type ids in seeded server, UI labels/order on device recount.
