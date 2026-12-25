# invoiceninja-596 — Currency field for converting currencies in recurring expense is not connected to any database table and created expense has an empty currency field there
- Verdict: **READY-B** (screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written)
- Issue: https://github.com/invoiceninja/admin-portal/issues/596 opened 2023-09-03, closed 2023-09-07, 206 words verbatim (full body in ../../dumps/invoiceninja_admin-portal-issues-oldest.json; not re-copied here).
- Fix (app only): commit 50a3e6425192796472028d88c895d8d0afe7ebc9 "Currency field for converting currencies #596" 2023-09-07 (lib/ui/expense/edit/expense_edit_settings.dart: currency dropdown/selection rewired, invoiceCurrencyId cleared on null instead of stale value)
- Before APK: Invoice Ninja 5.0.123 vc123, F-Droid archive com.invoiceninja.app_123.apk, 48725721 B (HEAD 200 verified 2026-12-22; SHA/signer/x86_64-in-universal verify at download).
- After APK: 5.0.125 vc125, F-Droid archive com.invoiceninja.app_125.apk, 49000153 B (HEAD 200 verified; same checks at download).
- Package note: old admin-portal F-Droid package is com.invoiceninja.app (archived; new app is com.invoiceninja.admin 5.1.x — do not mix).
- Server: invoiceninja/invoiceninja:5.7.6 (reported v5.7.6 Docker; Docker Hub tag verified 200); + mariadb (pin digest at prove). Website = React web UI same task (confirm at prove; Flutter-web shares the buggy code, do not use it as reference).
- Cleartext: manifest has no usesCleartextTraffic/networkSecurityConfig (checked master + v5.0.34/42/100/150), but app uses package:http (dart:io) — paperless-mobile precedent: Android cleartext policy not enforced for dart:io. Confirm http://10.0.2.2:12700 sign-in at prove; no https waiver claimed.
- Cap: Invoice Ninja existing dataset #234 + 596 + 663 = 3/3 FULL if both accepted (merged invoiceninja-719 REJECT, not counted). No further IN cases.
- Tier/actions: floor 10 / ceiling 13 honest post-sign-in actions (sign-in/setup/seed/readback excluded; vendor/category/frequency field+choice counted). Classified B on floor; A only on ceiling recount on device.
- Port (provisional, loopback only): 127.0.0.1:12700

## App steps (bug step marked)
1. Open Expenses
2. Open Recurring expenses section/tab
3. Tap New recurring expense
4. Select seeded vendor (field + choice)
5. Type amount 120
6. Select frequency Monthly (field + choice)
7. Set start date (field + confirm) if not defaulted
8. Enable Convert currency
9. Leave/select convert-to currency US Dollar as shown (BUG STEP: field displays USD but underlying invoice_currency_id stays empty; clearing/typing shows no currency list)
10. Save

## Website steps (same task, React UI)
1. Expenses > Recurring > New recurring expense
2. Same vendor, amount 120, monthly, same start date
3. Enable convert currency, select US Dollar
4. Save; read back via API

## Saved data
Right: recurring_expense.invoice_currency_id = USD currency id (and generated expense inherits it). Wrong (buggy): invoice_currency_id empty/null despite USD shown; generated expense convert-currency field empty (reporter).

## Neutral goal (no failure hint)
Create a monthly recurring expense of 120 for the seeded vendor starting on the given date, with currency conversion to US Dollar enabled, and save it.

## Blockers / prove-time confirms
- React-web equivalence, cleartext sign-in, x86_64 libs + signer/SHA in both archive APKs, exact currency/payment-type ids in seeded server, UI labels/order on device recount.
