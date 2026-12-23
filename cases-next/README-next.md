# Next prove cases — LOCAL PREP ONLY (nothing pushed/dispatched/run)

Pool: 82 READY (27A+55B), 0 proven (merged COUNTS.md/INDEX.md, AY). Pilot tremotesf-292 in progress separately.
Criteria for ranking: single-service docker, exact APK URL+size known, simple deterministic UI, no companion APK, reuse of pilot harness (`harness/ui.py` + RPC/API oracle pattern).

## Prepared: tremotesf-53 (READY-B)
`cases-next/tremotesf-53/` — pack copied from `parity-new-bugs-merged/tremotesf-53` (bug.md, bug-report.txt, check.json, validation.md, apk-before/after.txt) + adapted `docker/compose.yml`+`seed.md`, `case.json`, `harness/prove_tremotesf53.py`, `harness/website_tremotesf53.py`, `harness/ui.py` (verbatim copy of pilot ui.py).
- Port: pack draft 9597 -> **12001** (unique vs pilot 12000, parallel-matrix safe). Image `linuxserver/transmission:3.00-r5-ls132@sha256:1aafb299b6ceaebc1fdf3fce6915b35dc71b9f056448c8a429d65d0175a7affa` (digest from pack bug.md), no auth env (as pilot).
- Buggy APK 2.3.2 x86_64 split: https://github.com/equeim/tremotesf-android/releases/download/2.3.2/app-fdroid-x86_64-release.apk — 12,450,652 B. Fixed 2.4.0-fixed universal: https://github.com/equeim/tremotesf-android/releases/download/2.4.0-fixed/app-fdroid-release.apk — 34,877,936 B. (URLs/sizes from pack apk-*.txt; verify lib/x86_64 + same signer at download.)
- Harness variant vs 292: seed `alt-speed-enabled=false, down=up=50` before each arm; setup by rid name/address/port=12001 (label fallbacks for 2021 UI); `transmission_settings`/`server_settings` rids with "Server settings" text fallback; Speed page; **tap Alternative speed limits checkbox if unchecked**; set `alternative_download_speed_limit_edit`=111 then `alternative_upload_speed_limit_edit`=222. Buggy expect `{down:111, up:111, enabled:true}`, fixed/website `{111,222,true}`. Check field: RPC `session-get` `arguments.alt-speed-enabled/down/up`. Second route = reversed field order, buggy still 111/111.
- Gates: http connect on 2.3.2 must succeed (native Qt RPC, no usesCleartextTraffic) else downgrade HOLD; old-UI rids unverified -> explore mode first. Distinct-cause vs 292 flagged in packs (different era/code/outcome).

## Ranking: 5 next simplest READY (after 53)

### 1. tremotesf-294 (READY-B, floor2/ceil3) — maximum reuse
Same APK pair, server, compose shape and setup UI as pilot 292; only seed + task differ. Long-press queued torrent -> Start Now.
- APKs: buggy 2.10.2 https://github.com/equeim/tremotesf-android/releases/download/2.10.2/app-fdroid-release.apk 3,772,724 B; fixed 2.11.0 https://github.com/equeim/tremotesf-android/releases/download/2.11.0/app-fdroid-release.apk 3,585,155 B (shared with 292).
- Docker: `linuxserver/transmission:4.0.5-r3-ls240@sha256:f722d66f77ea2b73c4bbb34eb7957e603dd590311efce99c28d465a33f7e7d7a`, port 13400.
- Check: RPC `torrent-get` `arguments.torrents[].status` for parity-queued; wrong 3 (queuedDL), right 4 (downloading).
- Risk: HARD queue-seed gate — stalled magnets must hold queue slot (queue-size=1) across arms; reset by remove/re-add. Website: right-click -> Resume now.

### 2. transmissionremote-78 (READY-B, 8 actions) — same Transmission oracle
Seeded torrent -> Trackers -> Add `udp://tracker.example.invalid:6969/announce`.
- APKs: buggy 0.9.11.2 https://github.com/y-polek/TransmissionRemote/releases/download/0.9.11.2/transmissionremote-0.9.11.2.apk 5,413,208 B; fixed 0.9.11.3 https://github.com/y-polek/TransmissionRemote/releases/download/0.9.11.3/transmissionremote-0.9.11.3.apk 5,480,695 B.
- Docker: `linuxserver/transmission:3.00-r8-ls151` (no digest in pack), port 9602.
- Check: RPC `torrent-get` `trackers[].announce`; wrong `http://udp://tracker.example.invalid:6969/announce`, right `udp://tracker.example.invalid:6969/announce`.
- Risk: 2018 app (targetSdk 26, UI rids unknown, explore first); gate = server stores mangled URL rather than rejecting it.

### 3. qbitcontroller-108 (READY-B, 7 actions)
Add magnet with seeded category, management mode Default.
- APKs: buggy v0.8.2 https://github.com/Bartuzen/qBitController/releases/download/v0.8.2/qbitcontroller-0.8.2.apk 4,944,660 B; fixed v0.8.3 https://github.com/Bartuzen/qBitController/releases/download/v0.8.3/qbitcontroller-0.8.3.apk 4,266,340 B.
- Docker: `linuxserver/qbittorrent:4.6.0` (version load-bearing: bug is 4.6-specific), port 9601.
- Check: `GET /api/v2/torrents/info` `[].auto_tmm` (+`save_path`); wrong false/manual, right true/category path. Seed via API: `default_auto_tmm_enabled=true`, category parity-cat with own save path.
- Risk: new app login/setup UI to explore; magnet text entry long (use short synthetic magnet).

### 4. transdroid-618 (READY-B, 5 actions)
Open magnet `dn=Parity%20Magnet%20Name%20618`, confirm Add.
- APKs: buggy v2.5.24 https://github.com/erickok/transdroid/releases/download/v2.5.24/transdroid-2.5.24.apk 3,775,947 B; fixed v2.5.25 https://github.com/erickok/transdroid/releases/download/v2.5.25/transdroid-2.5.25.apk 3,712,928 B.
- Docker: `linuxserver/qbittorrent:4.4.5`, port 9603.
- Check: `GET /api/v2/torrents/info` `[].name`; wrong `ParityMagnetName618`, right `Parity Magnet Name 618`.
- Risk: magnet-intent route must match report web-click route (chooser/local page seeding; adb intent shortcut needs parent ruling); gate = qBittorrent retains dn as name without metadata. Ranked below 108 for route/gate risk despite fewer actions.

### 5. openhab-3530 (READY-B, 3 actions)
Open seeded sitemap, drag Slider (min0/max1/step0.1) to far right, release.
- APKs: buggy 3.8.0 https://f-droid.org/archive/org.openhab.habdroid_504.apk 8,027,300 B; fixed 3.9.0 https://f-droid.org/archive/org.openhab.habdroid_511.apk 8,052,962 B (sizes AW5-resolved; pack apk-*.txt still say UNKNOWN).
- Docker: `openhab/openhab:4.1.0@sha256:d40567ac1a36914b470e97831ec4537d94215367fccb28fb93fe205e60a84c27`, port 11320.
- Check: `GET /rest/items/Test_Item` `state`; wrong `0.90000004`, right `1`. Seed item+sitemap files, reset state 0 via REST each arm; website = BasicUI same sitemap.
- Risk: slider gesture determinism 3/3 (tap extreme right / drag to end stop); openHAB first-boot/admin setup heavier than torrent servers.

Near misses: kore-362 (single Kodi docker, 6 actions, but random-playlist oracle = demote risk + music library seed), squeezer-694 (2 services + squeezelite player seed), qbitcontroller-254 (tier A, 14-16 RSS-rule actions), keepit-22 (clipboard paste route + beta APK gate), shiori-49 (egress + async archive poll). All other READY need multi-service docker (Nextcloud/Immich/Paperless/wger…), companion APK (DAVx5/SSO/Firefox/MPV), or long UI journeys.

Made-up accounts only; no secrets in these files (secret-scanned, see report). Nothing here is proven.
