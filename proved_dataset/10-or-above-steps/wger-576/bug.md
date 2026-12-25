# wger-576 — ingredient log datetime saved hours wrong / wrong day (timezone serialization)

- Issue: https://github.com/wger-project/flutter/issues/576 opened 2024-05-08, closed 2025-08-28 (completed). Reporter UTC+2: app POST /api/v2/nutritiondiary/ datetime `<today>T00:00:00.000`, items classified yesterday; web POST correct instant with Z. Verbatim in bug-report.txt.
- Ranked pool status was REJECT (H1) "no linked fix" — that was WRONG, found on re-verification 2026-12-24:
  - PR #566 "Nutrition cleanup" merged 2024-05-12 (478464f) — reporter said it fixed the midnight-post part (added time field).
  - PR #828 timezone attempt closed unmerged 2025-05-27.
  - PR #891 "Better handling of time zones" merged 2025-08-28T20:42:22Z, merge 8a1b615cd64703287460f06d08802d4da03c0500, body "Closes #576". Diff: nutrition Log datetime toJson naive `toIso8601String()` -> `dateToUtcIso8601` (toUtc), same for plan creation_date, workout log date, routine created.
- Pair: buggy 1.8.4 (2025-08-28T12:25Z, hours before merge; compare 1.8.4...8a1b615 ahead 5 behind 0) app-release.apk 104,140,715 B. Fixed 1.9.0 (2025-09-23, release notes list PR #891; compare 8a1b615...1.9.0 ahead 98 behind 0) app-release.apk 98,083,079 B. Official GitHub releases, universal (x86_64/signer checked in workflow).
- Cleartext http://10.0.2.2: no cleartextTrafficPermitted in network_security_config at 1.8.4 (checked), but pubspec http ^1.5.0 both tags, no dio/cronet => dart:io stack, same pattern as wger-990/wger-1084. Login in explore is the verification.
- Server: built pinned from wger commit fc05154c1a0ce1af8908694afc47f6366dfab9bc (2025-09-11; VERSION 2.4.0-alpha1, MIN_APP_VERSION 1.8.0, plan start/end fields present) + react commit 6ae69bd75045e92dd28385c0e20ea184578fb80e, postgres:15.14-alpine/redis:7.4-alpine/nginx:1.27-alpine, TIME_ZONE=Europe/Berlin pinned. No Docker Hub tag fits both apps: 2.3-dev (2025-04-05) plan API has no start/end and fixed 1.9.0 NutritionalPlan.fromJson requires them (MissingRequiredKeysException, explore-fixed 51729520952); 2.4 MIN_APP_VERSION 1.10.0 blocks buggy 1.8.4 with Update needed (explore 51717943328). Local Dockerfile = upstream production Dockerfile with wger+react pinned and editable install (non-editable excludes wger/settings_global.py via .gitignore, bootstrap fails).
- Reproduction shape (honest label): with device TZ == server TZ the naive-local bug is invisible after PR #566; PR #891's stated bug is entries "saved some hours wrong or on a different day" when device TZ != server TZ. Prove shape: device America/New_York, server Europe/Berlin, log 100 g for today at the form's default local time (goal read from UI fields). Buggy sends naive local datetime, Berlin server interprets it as Berlin time, stored instant 6h early (hours_off=-6 in EST/CET; would classify under wrong local day near midnight). Fixed sends UTC, stored instant exact (hours_off=0). Website (browser America/New_York) stored exact instant.
- Cap/shape/label waived by parent direction 2026-12-24 (top-down ~20); technical gates not waived.

## Journey (verified 20 full-agent steps incl. login; 21 incl. couldn't-connect OK dialog)
Setup (8): tap Use custom server, tap server field, type server URL, tap username field, type username, tap password field, type password, tap Log in. (Tap OK on couldn't-connect dialog when it appears.)
Task (12): tap Nutrition tab, tap + new-plan FAB, tap description field, type Parity576, tap Save, tap Log ingredient FAB, tap ingredient search field, type Parity576, tap suggestion, tap weight field, type 100, tap Save.
Date/time fields default to today/now America/New_York — goal read from UI, no picker steps, no padding.

## Saved data (GET /api/v2/nutritiondiary/)
Buggy: stored instant 6h before goal (hours_off=-6), amount 100. E.g. goal 2026-12-25T03:31-05:00, stored 2026-12-25T03:31+01:00.
Correct (fixed + website): stored instant = goal (hours_off=0), amount 100. E.g. fixed goal 2026-12-25T03:42-05:00, stored 2026-12-25T09:42+01:00.

## Neutral goal
Create nutritional plan Parity576, then log 100 g of ingredient Parity576 Oats to the nutrition diary for today at the current local time.
