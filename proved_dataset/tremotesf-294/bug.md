# tremotesf-294 — "Start Now" sends torrent-start, queued torrent stays queued (HOLD-B, screening only, NOT PROVEN)

- Issue: https://github.com/equeim/tremotesf-android/issues/294 opened 2024-05-04 by mvastola, 84w verbatim body (bug-report.txt) — **short-clear flagged**, below 150w preference; no waiver assumed.
- Report: play button does "Start Now", while choosing "start now" adds torrent to download queue when too many downloads in progress (reversed requests).
- Fix (app): commit a114194428c1ba104407f546c5bd47b6fb633a3c "Fix torrent-start/torrent-start-now requests (#294)" 2024-05-06; diff swaps startTorrents/startTorrentsNow branches in TorrentsListFragmentViewModel.kt and TorrentPropertiesFragmentViewModel.kt (clone-verified). First-fixed stable 2.11.0; last buggy stable 2.10.2 (same pair as tremotesf-292, distinct cause/screen/request; same reporter, same era — parent distinctness audit flag).
- Pair: official GitHub app-fdroid-release.apk 2.10.2 3,772,724B -> 2.11.0 3,585,155B (sizes from merged tremotesf-292 pack, same assets; verify signer/x86_64/native libs at approved download). NOT downloaded.
- Cleartext: http://10.0.2.2:13400 exact both tags per tremotesf-292 pack (AndroidManifest usesCleartextTraffic="true" at 2.10.2 and 2.11.0, clone-verified there).
- Docker: linuxserver/transmission:4.0.5-r3-ls240@sha256:f722d66f77ea2b73c4bbb34eb7957e603dd590311efce99c28d465a33f7e7d7a (pin reused from tremotesf-292), 127.0.0.1:13400->9091. NOT run.
- Wrong server-saved data: with download queue enabled, queue size 1, one stalled downloading torrent seeded, second torrent queued (RPC status=3 queuedDL). Buggy "Start Now" sends torrent-start, status stays 3. Fixed sends torrent-start-now, status becomes 4 (downloading, forced past queue). Website: Transmission web UI right-click torrent -> "Resume now" (also when queue full) -> status 4; exact 4.0.5 web menu wording verify at prove.
- Deterministic in principle (code-proven reversed branch); queue-seed determinism NOT evidenced by screening: stalled magnets must hold queue slot without peers/completion across arms. Seed/reset procedure in docker/seed.md.
- Honest actions: floor2/ceil3 tier B (select/long-press queued torrent, tap Start Now; ceiling if overflow menu needed). Sign-in/server setup/queue seeding excluded, no padding. Not tier A; no multi-field journey claimed.
- Cap: Tremotesf ready 2/3 (53, 292); this would fill 3/3 if promoted. Dedupe: not in merged 239; qbitcontroller-234/fluffychat-3997 not re-packed (prior reject / AW2 pack port13200).
- Blockers: (1) 84w short report, short-clear only; (2) queue-seed 3/3 determinism unevidenced; (3) wrong-state vs missing-save shape is reversed-request, parent audit; (4) website Resume-now at exact 4.0.5 unverified in source; (5) signer/x86_64 at download.
- NOT reproduced/proven. Screening only: nothing downloaded/run/emulated/Docker-started/posted/pushed/PC-written.

## Neutral goal
Start the queued torrent immediately, bypassing the download queue.

## App steps (signed in, queue seeded)
1. Long-press the queued torrent "parity-queued"
2. Tap "Start Now"
(Ceiling 3 if an overflow/menu tap is needed first.)

## Website steps
1. Right-click queued torrent "parity-queued"
2. Click "Resume now"

## Check
RPC torrent-get status for parity-queued: right=4 downloading (forced), wrong=3 queuedDL. Reset queue seed between arms.
