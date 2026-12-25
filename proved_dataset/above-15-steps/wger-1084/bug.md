# wger-1084 — Workout log not logging on correct date
> Status update (AU5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.
- Verdict: **HOLD-A/B** (screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written)
- Issue: https://github.com/wger-project/flutter/issues/1084 opened 2026-01-18, ~255 words.
- Fix: Closed 2026-01-19 with commit 1d2bcc62dda2b9508c05e420cbf6e4879b547b44 per prior ledger. First fixed release UNKNOWN; read fix diff to confirm trigger (copy-to-new-entry date logic).
- Before: wger Android 1.10.0 reported. Exact APK asset/x86_64/signer UNVERIFIED.
- After: First fixed wger Android version UNKNOWN.
- Server: Reported TrueNAS community Docker v1.0.39, wger 2.4-dev (2.4.0a3). Exact reproducible Docker pin UNRESOLVED (dev build).
- Cleartext: wger cleartext previously unproven (manifest/config absent, Dart bypass not established). Exact-tag verification required; no https waiver.
- Cap: wger 0/3.
- Tier/actions: Tier A/B recount, 12 honest post-sign-in actions (draft recount; login/setup/seed/readback excluded). Tier B = 6-11, Tier A = 12+. No https/PR waiver applied.
- Port (draft, loopback only): 127.0.0.1:9553

## Blockers before READY
- first fixed release unknown
- cleartext unproven
- dev server pin unresolved
- determinism/trigger needs fix-diff reading
- 12+ count depends on genuine second-exercise route; single-set route is Tier B ~10
- Full verbatim report body capture (see bug-report.txt note).

## App steps
1. Open seeded routine
2. Open today workout/log
3. Open first seeded exercise
4. Tap copy to new entry
5. Tap weight field
6. Type seeded weight
7. Tap reps field
8. Type seeded reps
9. Save set
10. Open second seeded exercise
11. Copy/adjust/save its set (genuine second exercise, recount on device)
12. Finish workout  <-- BUG STEP

## Website steps (same task)
1. Open same routine in wger web UI
2. Log same exercises/sets for today
3. Finish; read back workout log dates via API

## Saved data
Buggy: entries saved under earlier date (2026-01-16 in report) / duplicated there, today empty. Correct: entries saved under today.

## Neutral goal (no failure hint)
Log the seeded routine workout for today by copying the previous entries and adjusting weight/reps as given, then finish the workout.

## Resolution O2 (2026-12-22, screening only) — READY-B, NOT PROVEN
First-fixed 1.10.1 (fix 1d2bcc62 containment: 1.10.0...fix ahead1, fix...1.10.1 ahead19); pair GitHub app-release.apk 100,488,208/100,619,276 B universal, x86_64 inspect at download; cleartext via http ^1.6.0 dart:io stack both tags (no cronet/native adapter; paperless-596 precedent) despite config lacking cleartextTrafficPermitted; server wger/server:2.4 digest-pinned + postgres:15.14-alpine/redis:7.4-alpine/nginx:1.27-alpine in compose; verbatim 255w/~130 substantive retrieved, not copied into pack (quote limit). Recount floor11/ceiling12, classified B. See ../RESOLUTION-O2.md.
