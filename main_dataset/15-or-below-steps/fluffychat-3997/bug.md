# fluffychat-3997 — forwarding a thread message to the room saves it back into the thread (READY-B nominal)
- Status: READY-B nominal (tier B sub-12 labelled), screening only, NOT reproduced, NOT proven. Parent audit required.
- Issue: https://github.com/krille-chan/fluffychat/issues/3997 opened 2026-11-16 by skillz-xx, 278w verbatim (bug-report.txt), Android app 2.11.5, self-hosted Synapse-compatible homeserver.
- Wrong server-saved: forwarded m.room.message event carries content.m.relates_to {rel_type:m.thread, event_id:<thread root>, is_falling_back:true, m.in_reply_to:{event_id:<thread root>}} although user chose the room main timeline; read back via GET /_matrix/client/v3/rooms/{roomId}/messages (or /event/{eventId}). Right: no m.relates_to at all on forwarded copy.
- Fix in app: commit 14c361949e95cf7aa316528e04c671e5a5f7ba59 "fix: do not forward message relations" closes #3997 (2026-12-02, lib/pages/chat/chat.dart: ContentShareItem(event.content.copy()..remove('m.relates_to'))), plus a328a424 image-viewer same. Clone-verified; first stable containing = v2.12.0, last stable before = v2.11.6.
- Pair official x86_64: GitHub releases fluffychat.apk v2.11.6 198,533,580 B (2026-11-19) -> v2.12.0 206,156,828 B (2026-12-21), metadata via GitHub API, NOT downloaded. abiFilters armeabi-v7a/arm64-v8a/x86_64/x86 in android/app/build.gradle.kts at both exact tags (clone-verified); universal APK. Signer/SHA verify at download-OK.
- Cleartext http://10.0.2.2:12800 exact tags: no usesCleartextTraffic/networkSecurityConfig in AndroidManifest at v2.11.6/v2.12.0, but HTTP stack is dart:io IOClient(HttpClient) on Android (lib/utils/custom_http_client.dart identical both tags) — Android cleartext policy not enforced on dart:io sockets (same basis as merged paperless-mobile-120 READY-B; upstream HEAD network config comment confirms local HTTP homeservers worked via previous dart:io behavior). Confirm http:// homeserver entry accepted at prove; if blocked, demote HOLD-B.
- Server Docker exact pin: matrixdotorg/synapse:v1.167.1@sha256:7349ce7195d8154b9aa1ba683cbae695d94b8eae172819bd3b372b94f2eb0550 host 127.0.0.1:12800->8008; website vectorim/element-web:v1.12.38@sha256:12705b22eedb9345ea42b882e6296730b4c335e4dc02b7831ca2abeb79a9b99f host 127.0.0.1:12801->80 (Docker Hub API 2026-12-23). Made-up accounts only, unencrypted room (no E2EE), registration via seed config/admin API, no secrets in files.
- Website same task: Element Web v1.12.38 ForwardDialog transformEvent strips "m.relates_to" (raw source at exact tag verified 2026-12-23); forward same thread reply to same room, event must have no m.relates_to.
- Deterministic: seed room with root message + thread reply (rel_type m.thread) via API; forward that reply from inside thread view to same room. Buggy copies content incl. m.relates_to; fixed/website strip it. No timing/sensor/second-device dependence.
- Honest post-sign-in actions: floor 6 / ceiling 8 (tier B): 1 tap room, 2 tap thread/replies, 3 long-press thread reply, 4 tap Forward, 5 select same room in dialog, 6 confirm/next, 7 tap Send (8 if share preview needs extra tap). Sign-in/homeserver setup excluded, no padding.
- Cap/dedupe: FluffyChat 0 existing in merged 239 + this = 1/3; no fluffychat-* in MASTER-INDEX. Element cap full is a different app/package (flag for parent if Matrix-family cap intended).
- NOT reproduced. Screening only, nothing downloaded/run/posted/pushed.

## App steps
1. Tap seeded room
2. Tap thread replies on root message
3. Long-press the seeded thread reply (unique body text)
4. Tap Forward
5. Select the same room in forward dialog
6. Tap confirm/next
7. Tap Send

## Check
See check.json.
