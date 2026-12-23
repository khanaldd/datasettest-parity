# squeezer-694 — Squeezer 2.2.4 alarm 9:00 saved as 00:09 via Settings/Alarm Clock (READY-B)
- Issue: https://github.com/kaaholst/android-squeezer/issues/694 opened 2021-04-24 by Legitwarrior, 63w captured body (short-clear, tier-B labelled).
- Fix: commit 4e177b2ac55292eeda523aa4099c0067b5c2ae7a "Fix bug in save selected time in TimeInputDialog" 2021-04-25, InputTimeDialog.java: `picker.getHour()*60 + picker.getMinute()*60` -> `(picker.getHour()*60 + picker.getMinute())*60`. Ancestor of tag 2.2.5, not of 2.2.4 (clone-verified, log 2.2.4..2.2.5). Maintainer: wrong only via Settings/Alarm Clock route; fixed in 2.2.5.
- Before: 2.2.4 (tag 2021-04-21, versionCode 97, reported version). After: 2.2.5 (tag 2021-05-25, versionCode 100, first stable with fix, maintainer-confirmed). Official F-Droid archive pair uk.org.ngo.squeezer_97.apk -> uk.org.ngo.squeezer_100.apk; fdroiddata builds list both versionName/versionCode/commit (2.2.4/97, 2.2.5/100). Universal APK expected (no native libs/abiFilters at either tag, clone-verified), x86_64 + signer + size/SHA verify at download. NOT downloaded.
- Cleartext http://10.0.2.2:12805: exact both tags — AndroidManifest android:usesCleartextTraffic="true" at 2.2.4 and 2.2.5 (clone-verified), no networkSecurityConfig.
- Server: lmscommunity/logitechmediaserver:8.2.0 (contemporary, Docker Hub amd64 digest sha256:88fea466ebf74ae1f7b7ba11b1c43d32c2fc626a693a05890d4d4fc50070fa39), host 127.0.0.1:12805->9000 (web/JSON-RPC), 127.0.0.1:12806->3483 slimproto for seeded squeezelite player (giof71/squeezelite:stable-alsa amd64 digest sha256:d70905310c153ddcb33aa130a60ce81a08928cf512f031bc6cac1ed6f2f80cd9, aux player only). Made-up credentials only, none in files.
- Website same task: LMS web UI Settings > Player > Alarm Clock, add alarm 9:00 for same seeded player; alarm time must read back 32400s.
- Wrong server-saved: buggy app sends alarm time 9*60+0*60=540s (00:09) instead of 32400s (9:00); fixed/website save 32400. Deterministic arithmetic, no timing/sensor/second-device dependence. Prove gate: use Settings/Alarm Clock route exactly (maintainer: 3-dot-menu route was already correct); delete all seeded-player alarms before each arm; if buggy arm saves 32400 via Settings route, demote HOLD-B.
- Honest post-sign-in actions: 6 floor / 9 ceiling (tier B sub-12 labelled; server/player setup excluded, no padding). See steps.
- Cap: Squeezer 0 existing + this = 1/3. Dedupe: no squeezer-* in merged pool (228).
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Tap Settings
2. Tap Alarm Clock
3. Tap add/new alarm (or alarm time row)
4. Set hour to 9 in time picker
5. Set minute to 00 in time picker
6. Tap OK/Save
(Ceiling 9 if player-select / enable-toggle / confirm rows are required on device; recount at prove, tier B either way.)

## Check
{
  "endpoint": "/jsonrpc.js slim.request [playerid, [\"alarms\",\"0\",\"10\",\"filter:all\"]]",
  "method": "POST",
  "field": "result.alarms_loop[].time (seconds after midnight)",
  "right": "32400 (9:00)",
  "wrong": "540 (00:09)",
  "note": "NOT YET RUN; seeded squeezelite player, clear alarms before each arm, Settings/Alarm Clock route only"
}
