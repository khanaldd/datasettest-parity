# linkwarden-1617 — Android app cannot create a new tag on a link (READY-A, screening only, NOT PROVEN)
- Issue: https://github.com/linkwarden/linkwarden/issues/1617 opened 2026-02-25 by arqueon, app 1.1.1. Verbatim 226w incl template (~180 substantive) in bug-report.txt. Reporter: web interface and Chrome extension work correctly; mobile app allows neither creating new tags nor assigning existing ones during creation/editing; typing "Nature" shows "No tags match" with no create option.
- App fix: official builds release apk-v1.2.3 (2026-04-22) notes "Added the ability to create tags while editing links"; maintainer closed #1617 "closing this as complete" 2026-07-30. Source confirms mechanism: EditLinkSheet.tsx at server tag v2.14.0 (app 1.2.2) has only "Search tags"/"No tags match"; at v2.14.1 (app 1.2.3) it gains canAddTag/handleAddTag and an `Add tag "<name>"` button.
- Pair: buggy linkwarden-v1.2.1.apk (last official builds APK before fix; reporter 1.1.1, 1.2.0/1.2.1 notes list no tag creation) -> fixed linkwarden-v1.2.3.apk, both official linkwarden/builds releases, package app.linkwarden. Sizes in apk-*.txt.
- Wrong saved data (API): saved link's tags[] lacks "Nature" on buggy (tag cannot be created, so organised link saves untagged); fixed app and website save tags=[{name:"Nature"}]. Other fields (name, collection, description, url) identical. Check GET /api/v1/links/{id} with Bearer access token (seed-created, env only).
- Website same task correct: reporter-explicit (self-hosted web interface works correctly).
- Deterministic: missing UI affordance, no timing/network/second device. Seed must have NO pre-existing "Nature" tag (else buggy could select it) and one collection "Reading Parity".
- Actions: 15 enumerated below, floor 14 (if URL field autofocuses, drop step 2) — tier A. Sign-in/server setup/seed/readback excluded.
- Cleartext: usesCleartextTraffic=true in apps/mobile/app.json expo-build-properties at both v2.14.0 and v2.14.1 source tags. Emulator server http://10.0.2.2:10060.
- x86_64: single universal official APK per release (~139MB, Expo/RN, no abiFilters in config); verify lib/x86_64 present at download approval (not downloaded in screening).
- Docker pinned: ghcr.io/linkwarden/linkwarden:v2.14.1 (tag evidenced in Portainer template; upstream compose at v2.14.1) + postgres:16-alpine (upstream) + getmeili/meilisearch:v1.12.8 (upstream compose pin). Port 127.0.0.1:10060.
- Cap: Linkwarden 1/3 ready (1861 HOLD would be 2/3 tracked). Dedupe: not in merged 187; no Linkwarden case merged.
- NOT reproduced/proven. Nothing downloaded/run/posted/pushed.

## Neutral goal (no failure hint)
Save https://example.com/parity-linkwarden-1617 to Linkwarden and organise it: name it "Parity Linkwarden 1617", put it in collection "Reading Parity", give it the new tag "Nature", and add description "Tag creation check".

## App steps (signed in, collection seeded, no Nature tag exists)
1. Tap + (add link)
2. Tap URL field
3. Type https://example.com/parity-linkwarden-1617
4. Tap "Save to Linkwarden"
5. Open the new link's edit sheet (exact entry tap(s) to verify on device; counted as 1 floor)
6. Tap Name field
7. Clear and type "Parity Linkwarden 1617"
8. Tap collection row
9. Tap "Reading Parity"
10. Tap "No tags" row
11. Type Nature in Search tags
12. Tap `Add tag "Nature"`  <-- BUG STEP (absent on buggy; only "No tags match")
13. Tap Back
14. Tap Description field and type "Tag creation check"
15. Tap Save

## Website steps (same task, roughly same order)
1. Add link with same URL
2. Edit it: name "Parity Linkwarden 1617", collection "Reading Parity"
3. Add new tag "Nature", description "Tag creation check", save

## Saved data
Buggy: name/collection/description/url as entered, tags=[] (Nature missing). Fixed+website: same plus tags=[Nature].
Risks at prove: archival worker may fetch example.com (checked fields unaffected; do not check preserved formats/title auto-fill — name is typed after save, overwriting any fetched title); verify edit-sheet entry taps and that 1.2.1 accepts server v2.14.1 (1.2.3 notes "Support for Linkwarden 2.14.1"; if 1.2.1 rejects, fall back server v2.14.0 image tag and re-pin).
