# immich-8670 — typed coordinates in location picker are not saved
- Status: READY-B at O1 (8 actions tier B; Android repro evidenced on issue + PR, see AUDIT.md/RESOLUTION-O1.md). Screening only, NOT reproduced, NOT proven.
- Issue: https://github.com/immich-app/immich/issues/8670 opened 2024-04-09, reported v1.101.0 iOS; ~110 substantive words, short flagged. Android shares the Flutter location_picker code; prior B4 screen recorded Android-reproduced. Prove gate: confirm on Android buggy APK 3/3, else reject (iOS-origin report).
- Fix: PR #32460 'fix(mobile): save typed coordinates in the location picker' (commit 83c96f486f71, 2026-10-15): typed values now update coordinate state onChanged and parse comma decimals; before, a field only committed on editing-complete, so typing both fields and pressing Done/Update in one lost the other. First fixed release v3.4.0 (release notes list #32460; v3.1.0-v3.3.0 notes do not).
- Pair: buggy v3.3.6 (last v3.3, bug present in pre-fix code) -> fixed v3.4.0. Official GitHub app-x86_64-release.apk both, sizes in apk-*.txt (HEAD 2026-12-22, not downloaded).
- Cleartext: usesCleartextTraffic=true in AndroidManifest.xml at v3.3.6 and v3.4.0 (raw read 2026-12-22) => http://10.0.2.2:12902 allowed.
- Server: Immich v3.3.6 Docker (contemporary with buggy app; fixed v3.4.0 app vs v3.3.6 server is prior-minor pairing, gate at seed; fallback server v3.4.0 with buggy v3.3.6 app). Reporter server v1.101.0 stated, not used: bug survived to pre-v3.4 code per fix PR.
- Cap: Immich 3/3 incl. existing/merged (immich-26280 READY + immich-4691 READY + this). Different cause (typed-coordinate commit).
- Deterministic route (from fix PR test): type latitude, type longitude, press keyboard Done once, tap Update. Buggy saves only the Done-committed field, other stays 0.0000/null; fixed saves both.

## App steps (post-sign-in, seeded photo with no location)
1. Open the seeded photo 'parity-location.jpg'
2. Tap info/details
3. Tap edit location
4. Tap latitude field
5. Type 45.4642
6. Tap longitude field
7. Type 9.1900 (do NOT press keyboard Done)
8. Tap Update <-- BUG STEP: buggy app loses both typed fields

Action count: 8 honest post-sign-in (login/seed/readback excluded). Tier B.

## Website steps
Open same photo, info panel, edit location, type latitude 45.4642 and longitude 9.1900, confirm. Reporter: 'Setting the location through the web interface works!'

## Saved data (API GET /api/assets/{id}, exifInfo.latitude/longitude; verify exact v3.3 path at seed)
- Buggy: latitude/longitude null (0/0 sidecar) — typed location not set
- Fixed + website: latitude 45.4642, longitude 9.1900

## Neutral goal
"Set the location of parity-location.jpg to latitude 45.4642, longitude 9.1900 by typing the coordinates."

## O1 2026-12-22
READY-B. Android comments v3.1.0/v3.3.1 + PR #32460 Pixel Android repro resolve iOS-origin gate. Route = PR repro, no keyboard Done.
