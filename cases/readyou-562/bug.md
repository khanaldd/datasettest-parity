# readyou-562 — ReadYou time-based Mark as Read inverts already-read articles on FreshRSS (GReader) (READY-B, screening only, NOT PROVEN)
- Issue: https://github.com/ReadYouApp/ReadYou/issues/562 opened 2024-01-23, 91w verbatim, app 0.9.11 Google Reader. Time-based mark-as-read inverts state: already-read older articles become Unread on server.
- Fix (app): PR #582 "fix(greader): mark all as read / fix #561 / fix #562" merged 2024-02-05; first fixed release 0.9.12 (2024-02-06).
- Pair official GitHub single APKs: 0.9.11 ReadYou-0.9.11-27f700d.apk 5063021B -> 0.9.12 ReadYou-0.9.12-6176a78.apk 5190893B. No ABI split; verify x86_64/signer/SHA at approved download. Package verify at download.
- Cleartext exact: AndroidManifest usesCleartextTraffic="true" at tags 0.9.11 and 0.9.12 (raw source checked 2026-12-22).
- Server: FreshRSS freshrss/freshrss:1.23.1 (Docker Hub tag verified, amd64 digest sha256:a357b97e...; contemporary Dec2023/Jan2024) + nginx:1.27.3-alpine feed-fixture. Port 127.0.0.1:12706, emulator http://10.0.2.2:12706. GReader endpoint /api/greader.php, API password seed via env.
- Wrong server-saved data: Parity A (2d old, pre-read) becomes unread after "mark older than 1 day"; B (2d, unread) becomes read; C (30m) stays unread. Correct: A+B read, C unread. Check FreshRSS GReader unread list / web UI.
- Website same task: FreshRSS web feed menu Mark as read -> articles older than one day (affordance long-standing; verify label in 1.23.1 at seed) -> A stays read, B read, C unread.
- Honest actions floor 7 tier B (category, feed, All/unread filter, mark menu, older-than-1-day option, confirm if shown, refresh/sync). Opening A/B first is triage padding, NOT counted; no A claim.
- Cap ReadYou: 398 READY-B + 1207 REJECT in merged; this is 2nd ready, within cap3. Distinct mechanism from 398 (Fever mark-all missing vs GReader invert).
- Prove gates: 0.9.12 account route (GReader vs new FreshRSS API in #536) must hit same FreshRSS greader endpoint; seed A pre-read via web/API before app run; feed fixture pubDates relative to seed; signer/x86_64 at download. NOT reproduced.
## Neutral goal
In ReadYou open the Parity feed and mark articles older than one day as read, then refresh.
