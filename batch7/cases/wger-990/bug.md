# wger-990 — copying previous set with no RiR saves RiR=0 instead of null (READY-B, screening only, NOT PROVEN)
- Issue: https://github.com/wger-project/flutter/issues/990 (2025-11-17, 193w verbatim, mobile 1.9.1, server 2.4.0a2+git)
- Wrong server data: previous log RiR unset (shown `(0 RiR)` vs `(0.0 RiR)` true zero); copy+save stores rir=0 instead of null.
- Root cause (code): 1.9.1 lib/helpers/json.dart stringToNum(null)=0 applied to rir in Log.fromJson; PR #989 switches rir/rir_target/repetitions/weight to stringToNumNull (null preserved).
- Fix/pair RESOLVED: PR #989 merge a7f281bd 2025-12-04; ancestry: in 1.9.2, NOT in 1.9.1 (git merge-base verified X3). First fixed = 1.9.2 (2025-12-04), buggy = 1.9.1 (2025-11-10, reported).
- APK official GitHub: 1.9.1 app-release.apk 98,427,701B -> 1.9.2 app-release.apk 100,229,140B, universal; x86_64/signer inspect at download. Nothing downloaded.
- Cleartext exact tags: network_security_config.xml no cleartextTrafficPermitted at BOTH tags, BUT pubspec http ^1.5.0 (1.9.1) / ^1.6.0 (1.9.2), no dio/cronet/native adapter => dart:io stack, same pattern as merged wger-1084 READY-B precedent.
- Server: wger/server:2.4 digest-pinned (same pin as wger-1084) + postgres:15.14-alpine/redis:7.4-alpine/nginx:1.27-alpine. Reported 2.4.0a2 dev, stable 2.4 inferred, stated.
- Website same task: wger web add log same weight/reps, RiR left empty -> rir null via API. Seed routine/exercise + previous log rir=null via web/API, identical both arms.
- Determinism: fixed seed values, no timing/locale dependence.
- Cap/dedupe: wger ready 1084 + this = 2/3 (1197/576 REJECT). Distinct cause.
- Honest actions ~7 tier B (floor 6/ceil 9; gym-mode route differs 1.9.2, do not pad):
## App steps (post-sign-in)
1. Open routine
2. Open workout/exercise log (gym mode on fixed)
3. Open previous entries
4. Tap copy on previous set (RiR unset)
5. Save log entry
6. Refresh only if manual
## Website steps
wger web: same exercise, add entry same weight/reps, RiR empty, save.
## Saved data
Buggy: new log rir=0. Correct: rir=null. API workout-log endpoint.
## Neutral goal (no failure hint)
Copy the previous set for the given exercise into a new log entry and save it.
