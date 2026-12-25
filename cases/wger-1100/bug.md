# wger-1100 — weight-unit option reverts to kg, log saved in kg instead of lbs (HOLD-B, screening only, NOT PROVEN)
- Issue: https://github.com/wger-project/flutter/issues/1100 opened 2026-01-31, 145 words total incl. template (short-flagged, clear), reporter spyspirit0 (user), Android, app 1.10.1, server Truenas docker 2.5.0a1+git5bf6cd5 (dev).
- Wrong server data (claimed shape): profile/routine set to lbs, new rep entry defaults kg; changing weight unit to lbs and closing popup reverts to kg (same for repetition unit). Saving the intended numeric weight therefore stores weight with kg unit instead of lb unit, API-visible on workout log. Distinct cause from wger-1084 (copy date) and wger-990 (RiR null->0).
- Fix: maintainer rolandgeider closed 2026-02-11 saying he refactored that part, units can be edited again, test next version. NO linked PR/commit in issue comments — fix linkage UNVERIFIED (gate open). First-fixed presumed 1.10.2 (exists by 2026-03-13 per wger-1147 report), UNVERIFIED ancestry.
- Pair: buggy 1.10.1 (reported) -> fixed 1.10.2 presumed; official GitHub app-release.apk universal pattern as wger-1084/990, x86_64/signer/size/sha UNKNOWN, verify at approved download. Nothing downloaded.
- Cleartext: wger dart:io http stack precedent at 1.9.1-1.10.1 (wger-990/1084 READY-B); exact-tag 1.10.1/1.10.2 pubspec+manifest UNVERIFIED in AO2 — gate open, no https waiver.
- Server: reported dev 2.5.0a1; compose pins stable wger/server:2.4 digest (same pin as merged wger-1084/990) + postgres:15.14-alpine/redis:7.4-alpine/nginx:1.27-alpine, port 127.0.0.1:10920. Compatibility of 1.10.x app with 2.4 server assumed from 1084 precedent, stated not proven.
- Website same task: UNVERIFIED — must confirm wger web log entry allows choosing lb weight unit and saves lb; if web has no unit field (profile-unit only), oracle fails like wger-790 REJECT. Gate open.
- Shape ruling needed: blocked-option (moneybuster-81 REJECT precedent) vs wrong-saved (unit field wrong on saved log). HOLD until parent rules; do not count READY.
- Determinism: fixed seed, unit revert reported every time; repeat 3/3 at prove.
- Cap: wger READY 1084+990=2/3; this HOLD would fill 3/3 if promoted. 790/1197/576 REJECTED do not consume.
- Honest actions floor 10 / ceiling 13, tier B by floor (no padding):
## App steps (post-sign-in, seeded routine+exercise, profile lbs)
1. Open routine
2. Open exercise (day/start may combine — floor)
3. Add new log entry
4. Expand detailed options toggle
5. Tap weight-unit selector
6. Select lbs
7. Close popup (reverts to kg on buggy)
8. Tap weight field, type 100
9. Tap reps field, type 5
10. Save
Ceiling adds open day, separate field taps = 13.
## Website steps
Same routine/exercise on wger web: add log entry weight 100, unit lbs, reps 5, save; read back via API.
## Saved data
Buggy: weight=100, weight_unit=kg. Correct (fixed/website): weight=100, weight_unit=lb. API workout-log endpoint.
## Neutral goal (no failure hint)
Log a set of 100 lb for 5 reps for the given exercise in the seeded routine, setting the weight unit to pounds in the entry options before saving.
