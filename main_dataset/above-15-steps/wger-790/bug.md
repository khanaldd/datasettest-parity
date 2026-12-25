# wger-790 — gym-mode session start/end saved 00:00/00:00
- Issue: https://github.com/wger-project/flutter/issues/790 (app 1.8.1, server 2.3)
- Fix PR794 merged 2025-04-17 (07f38a8d), first fixed 1.8.2.
- Mechanism (source-verified 2026-12-24): today's session time_start/time_end
  null -> 1.8.1 stringToTime(null)=00:00 seeds session form controllers ->
  Save writes 00:00/00:00 via editSession. 1.8.2 stringToTimeNull +
  controllers filled start=gym start / end=now -> actual times saved.
- Oracle re-verified: prior REJECT claimed web session form had no time
  fields (docs-based). React SessionForm.tsx at 2025-04-28
  (28ac1108) has Start/End MUI TimePickers submitting time_start/time_end.
  Website same task: set Start/End, Submit -> actual times.
- Pair official GitHub app-release.apk 1.8.1 47,066,020B -> 1.8.2
  46,896,449B (asset metadata verified via API 2026-12-24); x86_64/signer
  verified in workflow download step. Cleartext: pubspec http ^1.2.2 both
  tags, no dio/cronet => dart:io, same as wger-990/1084 login to
  http://10.0.2.2 proven in CI explore runs.
- Server wger/server:2.4 digest-pinned (same pin as wger-990/1084).
- Neutral goal: run seeded routine in gym mode, log 2 sets x 2 exercises,
  finish and save the workout session.
Status: NOT PROVEN until locked buggy x3 / fixed x3 / website / second-route.
