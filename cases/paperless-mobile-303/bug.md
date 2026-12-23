# paperless-mobile-303 — marking inbox document as seen unsets its owner
- Status: READY (ready-to-prove, prove-gates below; G1 2026-12-22). Screening only, NOT reproduced, NOT proven.
- Issue: https://github.com/astubenbord/paperless-mobile/issues/303 opened 2023-11-13. Report: verbatim in bug-report.txt, 739 words body, 199 excl. log block (~140 core).
- Fix evidence: Owner comment 2023-12-12 'Should be resolved in the latest version'; reporter confirmed fixed 2023-12-13; v3.1.4 published 2023-12-10/12 = first-fixed candidate (verify changelog/commit)
- Before: Paperless Mobile 3.1.1 (reported, IzzyOnDroid). After: 3.1.4 (GitHub app-x86_64-release.apk 43,153,565 B verified 2026-12-22).
- Server: Paperless-ngx 1.17.4 (reported). Docker port 127.0.0.1:12501 (draft compose, tag verify at prove time).
- Action count: 15 genuine post-sign-in (file the seeded inbox document: edit title/correspondent/type/tags/date + save, then inbox mark-seen; login/seed/readback excluded). GATE UI labels/flow on 3.1.1
- Cleartext http://10.0.2.2: Pattern from merged paperless-596 (Dart/Dio); UNVERIFIED at 3.1.1/3.1.4 - gate
- x86_64: explicit app-x86_64-release.apk both versions expected (3.1.4 verified; 3.1.1 verify, same signer channel)
- Cap: Paperless 3/3 (596 + 634 + this)
- NOT reproduced. Screening only: no download/emulator/Docker run/post/push.

## App steps
1. Open Inbox tab
2. Open seeded document 'invoice-parity303'
3. Tap edit (pencil)
4. Tap title field
5. Type 'Parity303 electricity invoice'
6. Tap correspondent field
7. Select 'Parity Energy'
8. Tap document type field
9. Select 'Invoice'
10. Tap tags field
11. Select 'household' (keep inbox tag)
12. Tap created-date field
13. Pick 2023-11-01, confirm
14. Tap save
15. Back to Inbox, swipe document left to mark as seen <-- BUG STEP: buggy app unsets owner

## Website steps (same task, roughly same order)
1. Open same inbox document in web UI
2. Set same title/correspondent/type/tags/date, save
3. Remove inbox tag / mark seen in web
4. Owner retained

## Saved data
Buggy: owner = null after mark-seen (inbox tag removed as expected)
Correct (fixed app + website): owner = test user retained, inbox tag removed

## Neutral goal (no failure hint)
File the inbox document: title 'Parity303 electricity invoice', correspondent 'Parity Energy', type 'Invoice', tag 'household', date 2023-11-01, save, then mark it as seen in the Inbox.

## Resolution G1 (2026-12-22, screening only, NOT PROVEN)
- Verdict: **READY (ready-to-prove)**. Words 199 excl. log, honest actions 15 pack count (17 unmerged: date pick+confirm, back+swipe; login/seed/readback excluded; edit fields are distinct filing selections, mark-seen is bug step), port 12501, cap Paperless 3/3 (596+634+303).
- Cleartext exact tags: pubspec.yaml + packages/paperless_api/pubspec.yaml at v3.1.1 and v3.1.4 both dio ^5.0.0 + pretty_dio_logger, no cronet_http/native_dio_adapter (blob URLs in RESOLUTION-G1.md) => dart:io HttpClient, Android cleartext policy not enforced. Manifests both tags: no usesCleartextTraffic/networkSecurityConfig. http://10.0.2.2:12501 expected, confirm at prove (same pattern as 596 READY).
- First-fixed v3.1.4 verified by chronology, changelog itself does NOT name #303: v3.1.3 released 08 Nov (pre-issue 13 Nov), v3.1.4 10 Dec is first release after issue, v3.1.5 16 Dec; owner 12 Dec 'resolved in latest version' = v3.1.4, reporter confirmed 13 Dec (F5 pack). v3.1.4 notes list #308/#309/#320, compare v3.1.3...v3.1.4 = 13 commits incl. 16/18 Nov. https://github.com/astubenbord/paperless-mobile/releases/tag/v3.1.4
- APK/x86_64: v3.1.4 app-x86_64-release.apk 43,153,565 B (F5 verified), Assets 6; v3.1.1 (24 Oct) same asset name verify at approved download, signer/fresh install. Versions 3.1.1+55 / 3.1.4+58 in pubspec.
- Server: Paperless-ngx 1.17.4 reported; compose ghcr.io/paperless-ngx/paperless-ngx:1.17.4 - gate verify exact tag (may be v1.17.4) + pin redis/postgres aux exact at seed. Seed doc owner=test user + inbox tag; gate app edit-save preserves owner before swipe, else seed-reset and swipe-only calibration (journey count then recheck).
- Saved data API GET /api/documents/{id}/ owner: buggy null after mark-seen, fixed+web test user id, inbox tag removed all routes.
