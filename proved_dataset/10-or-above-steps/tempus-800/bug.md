# tempus-800 — [BUG] - Editing the playlist breaks the track list in it
> Status update (AV5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.
- CORRECTION to prior screening: PR fix was rejected as "no verbatim user report", but this issue is the verbatim report and the fix PR body explicitly says "Fixes #800". Parent may still drop to avoid rework; evidence recorded here.
- Issue: https://github.com/eddyizm/tempus/issues/800 opened 2026-06-20, 137 words body (BELOW 150 preference - flagged).
- Fix: PR #1041 https://github.com/eddyizm/tempus/pull/1041 merged 2026-08-27 (59fb47fa0b3747ced14ae187a2e9b74cc697fdf4), body starts "Fixes #800"; in v4.26.1 release notes. NOTE issue still open at screening despite merged fix - flag..
- Before: v4.25.5 (2026-08-23, last release before fix merge; issue tested 4.23.2-dev for 969 / reported 4.19.0 for 800). After: v4.26.1 (2026-09-02, release notes list the fix PR; note v4.26.0 same day - use 4.26.1 as first confirmed).
- Server: Navidrome 0.63.2 (version named in #969 testing; Docker tag deluan/navidrome:0.63.2 verified present on Docker Hub at screening).
- Cleartext: source-verified at both tags - AndroidManifest android:usesCleartextTraffic="true" + network_security_config base-config cleartextTrafficPermitted="true" (raw files at v4.25.5 and v4.26.1).
- x86_64: official universal APK - app/build.gradle splits.abi enable=true, universalApk=true, no abiFilters restriction at both tags; single app-tempus-release.apk asset per release (no per-ABI split assets). Verify ABI/signer at download.
- Action count: 17 (medium) after B23 route repair: report step 0 (create playlist, add 4 tracks) + edit via list overflow (report route: from main screen, not inside playlist). UI labels to verify on device; recount honestly if add-tracks flow differs, HOLD if <12.
- Cap: no existing Tempus case in dataset/INDEX; 969+800 = 2 of max 3/app.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Tap Playlists
2. Tap New playlist / create
3. Tap name field
4. Type Parity Edit 800
5. Tap Add tracks
6. Tap Parity Track 1
7. Tap Parity Track 2
8. Tap Parity Track 3
9. Tap Parity Track 4
10. Tap Done/Save playlist
11. Tap overflow (…) on Parity Edit 800 in the playlist list
12. Tap Edit / Edit details
13. Tap name field and rename to Parity Edit 800 Renamed
14. Remove Parity Track 4 from edit list
15. Drag Parity Track 3 above Parity Track 2
16. Tap Save  <-- BUG STEP (whole list sent as songIdToAdd, appends)
17. Open renamed playlist to verify contents

## Website steps (Navidrome web UI, same task)
1. Log in, Playlists, create "Parity Edit 800" with Parity Track 1,2,3,4 in order, save.
2. Edit it: rename to "Parity Edit 800 Renamed", remove Parity Track 4, move Parity Track 3 above Parity Track 2.
3. Save, reopen playlist; read back via Subsonic getPlaylist (exactly Track 1, Track 3, Track 2).

## Saved data
Buggy: edited list appended: removed track retained, remaining tracks duplicated (7 entries). Correct: exactly renamed playlist with 3 entries in edited order.

## Neutral goal (no failure hint)
Create a playlist "Parity Edit 800" containing Parity Track 1, Parity Track 2, Parity Track 3 and Parity Track 4 in that order. Then edit it from the playlist list: rename it to "Parity Edit 800 Renamed", remove Parity Track 4, move Parity Track 3 above Parity Track 2, and save.
