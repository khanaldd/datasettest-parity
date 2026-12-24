# immich-4691 — asset description ignores first typed character

- Status: READY-TO-PROVE (G2 upgrade; screening only, NOT reproduced, NOT proven).
- Report: https://github.com/immich-app/immich/issues/4691 (waclaw66, 2023-10-29), verbatim in bug-report.txt; 116 words body incl. template, substantive bug/steps ~35 words — short, flagged (below 150 preference).
- Reported: Immich server 1.83.0, mobile 1.83.0, Fedora 38. Platform checkbox Mobile only.
- Fix: PR #4697 "fix(mobile): first char miss in new description", body "Fixes #4691", merged 2023-10-29, merge commit b117985f667fce5f227460be7a72ecb8e5acf0a7. Root cause per PR: controller text reset to remote description on rebuild when isTextEmpty flips, dropping first typed character. First fixed release v1.84.0 (published 2023-11-01; changelog lists PR #4697; v1.83.0 published 2023-10-28, no intervening release evidenced).
- Cleartext: AndroidManifest.xml at v1.83.0 and v1.84.0 both android:usesCleartextTraffic="true" (raw source read 2026-12-22) => http://10.0.2.2:12500 allowed.
- APK pair: official GitHub app-x86_64-release.apk both sides (see apk-before/after.txt).
- Server: Immich v1.83.0 reported; docker/compose.yml adapted from official v1.83.0 compose, all Immich images pinned v1.83.0, typesense/redis/postgres digest-pinned as upstream, port 127.0.0.1:12500.
- Cap: Immich 2/3 (immich-26280 READY + this).
- Visible-fault caveat: dropped first character is visible in the field while typing; a Parity agent may notice and self-correct. Record any self-correction at prove; hand/fixed-script proof is deterministic (type once, close/save, read back). If agent self-corrects 3/3, reclassify route-dependent, do not count proven.

## App steps (first screen after sign-in; 3 seeded photos with empty descriptions)
1. Tap Albums
2. Tap create album
3. Type 'Harbour Parity4691'
4. Confirm create
5. Tap add photos
6. Select photo 1
7. Select photo 2
8. Select photo 3
9. Confirm add
10. Open photo 1
11. Tap info/details
12. Tap description field
13. Type 'Alpha harbour at dawn' <-- BUG STEP: first character dropped
14. Close/save description
15. Move to photo 2, open details
16. Tap description field, type 'Bravo pier at noon' <-- BUG STEP
17. Close/save description
18. Move to photo 3, open details
19. Tap description field, type 'Charlie boats at dusk' <-- BUG STEP
20. Close/save description

Action count: 20 listed (long); honest recount stripping repeat descriptions 2-3 and photo selections 2-3 still 12 (steps 1-5, select photo 1, confirm, open, info, tap field, type, close). Login/seed/readback excluded.

## Website steps
Create album 'Harbour Parity4691', add same 3 photos, open each photo info panel, type same descriptions, save. Descriptions stored in full (reporter platform = Mobile only; web is reference).

## Saved data (API GET /api/assets/{id}, exifInfo.description; verify exact v1.83 path at seed)
- Buggy field shows: 'lpha harbour at dawn', 'ravo pier at noon', 'harlie boats at dusk'; observed server data after blur/close: '','','' (controller reset, nothing saved; explore 51524538094). Fixed explore 51527210505 and website 51542298839 save full text.
- Fixed: 'Alpha harbour at dawn', 'Bravo pier at noon', 'Charlie boats at dusk'
- Website: same as fixed

## Neutral goal
"Create an album 'Harbour Parity4691' with the three provided photos, then add these descriptions: photo 1 'Alpha harbour at dawn', photo 2 'Bravo pier at noon', photo 3 'Charlie boats at dusk'."
