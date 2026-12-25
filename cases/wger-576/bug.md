# wger-576 — ingredient log datetime saved hours wrong / wrong day (timezone serialization)

- Issue: https://github.com/wger-project/flutter/issues/576 opened 2024-05-08, closed 2025-08-28 (completed). Reporter UTC+2: app POST /api/v2/nutritiondiary/ datetime `<today>T00:00:00.000`, items classified yesterday; web POST correct instant with Z. Verbatim in bug-report.txt.
- Ranked pool status was REJECT (H1) "no linked fix" — that was WRONG, found on re-verification 2026-12-24:
  - PR #566 "Nutrition cleanup" merged 2024-05-12 (478464f) — reporter said it fixed the midnight-post part (added time field).
  - PR #828 timezone attempt closed unmerged 2025-05-27.
  - PR #891 "Better handling of time zones" merged 2025-08-28T20:42:22Z, merge 8a1b615cd64703287460f06d08802d4da03c0500, body "Closes #576". Diff: nutrition Log datetime toJson naive `toIso8601String()` -> `dateToUtcIso8601` (toUtc), same for plan creation_date, workout log date, routine created.
- Pair: buggy 1.8.4 (2025-08-28T12:25Z, hours before merge; compare 1.8.4...8a1b615 ahead 5 behind 0) app-release.apk 104,140,715 B. Fixed 1.9.0 (2025-09-23, release notes list PR #891; compare 8a1b615...1.9.0 ahead 98 behind 0) app-release.apk 98,083,079 B. Official GitHub releases, universal (x86_64/signer checked in workflow).
- Cleartext http://10.0.2.2: no cleartextTrafficPermitted in network_security_config at 1.8.4 (checked), but pubspec http ^1.5.0 both tags, no dio/cronet => dart:io stack, same pattern as wger-990/wger-1084. Login in explore is the verification.
- Server: wger/server:2.4 digest-pinned (same pin as wger-990) + postgres:15.14-alpine/redis:7.4-alpine/nginx:1.27-alpine, TIME_ZONE=Europe/Berlin pinned (wger docker settings default env TIME_ZONE Europe/Berlin).
- Reproduction shape (honest label): with device TZ == server TZ the naive-local bug is invisible after PR #566; PR #891's stated bug is entries "saved some hours wrong or on a different day" when device TZ != server TZ. Prove shape: device America/New_York, log 2025-06-15 16:00 local (EDT, UTC-4). Buggy sends naive 16:00, Berlin server stores 16:00+02:00 = 14:00Z (6h wrong, would classify under wrong local day near midnight). Fixed sends 20:00Z. Website (browser America/New_York) must store 20:00Z — reporter evidenced web correct; kill-check first.
- Cap/shape/label waived by parent direction 2026-12-24 (top-down ~20); technical gates not waived.

## Journey (agent actions, step = one action incl. login; recount from locked run)
Login: tap Use custom server, type server URL, type username, type password, tap Log in (field taps in harness setup counted separately in report if they occur).
Then: tap Nutrition tab, tap + (new plan), tap Description field, type Parity576, tap Save (lands on plan detail), tap Log ingredient FAB, tap ingredient search field, type Parity576, tap suggestion, tap Weight field, type 100, tap Save.
Date/time fields default to pinned device clock 2025-06-15 16:00 — no picker steps, no padding.

## Saved data (GET /api/v2/nutritiondiary/)
Buggy: datetime instant 2025-06-15T14:00:00Z, amount 100.
Correct (fixed + website): 2025-06-15T20:00:00Z, amount 100.

## Neutral goal
Create nutritional plan Parity576, then log 100 g of ingredient Parity576 Oats to the nutrition diary for 2025-06-15 at 16:00 local time.
