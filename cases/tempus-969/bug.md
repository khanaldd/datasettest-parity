# tempus-969 — [BUG] - Adding a track through the playlist chooser can change the playlist visibility
> Status update (AV5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.
- CORRECTION to prior screening: PR fix was rejected as "no verbatim user report", but this issue is the verbatim report and the fix PR body explicitly says "Fixes #969". Parent may still drop to avoid rework; evidence recorded here.
- Issue: https://github.com/eddyizm/tempus/issues/969 opened 2026-08-09, 768 words body.
- Fix: PR #1029 https://github.com/eddyizm/tempus/pull/1029 merged 2026-08-25 (987366814e707db721494ef57c9d72df4ab0e61d), body starts "Fixes #969"; in v4.26.1 release notes.
- Before: v4.25.5 (2026-08-23, last release before fix merge; issue tested 4.23.2-dev for 969 / reported 4.19.0 for 800). After: v4.26.1 (2026-09-02, release notes list the fix PR; note v4.26.0 same day - use 4.26.1 as first confirmed).
- Server: Navidrome 0.63.2 (version named in #969 testing; Docker tag deluan/navidrome:0.63.2 verified present on Docker Hub at screening).
- Cleartext: source-verified at both tags - AndroidManifest android:usesCleartextTraffic="true" + network_security_config base-config cleartextTrafficPermitted="true" (raw files at v4.25.5 and v4.26.1).
- x86_64: official universal APK - app/build.gradle splits.abi enable=true, universalApk=true, no abiFilters restriction at both tags; single app-tempus-release.apk asset per release (no per-ABI split assets). Verify ABI/signer at download.
- Action count: 14 honest taps/typed fields after sign-in (draft UI labels to verify on device; no padding - search/open/verify are real navigation for this goal).
- Cap: no existing Tempus case in dataset/INDEX; 969+800 = 2 of max 3/app.
- NOT reproduced. Screening only, NOT YET RUN.

## App steps
1. Tap Playlists
2. Open Parity Public 969 (confirm seeded track)
3. Back to Library/Albums
4. Tap Search
5. Type Parity Album
6. Tap Parity Album result
7. Open overflow menu on Parity Track 2
8. Tap Add to playlist
9. Tap Parity Public 969 (do not touch public switch)  <-- BUG STEP
10. Open overflow menu on Parity Track 3
11. Tap Add to playlist
12. Tap Parity Public 969
13. Open Playlists tab
14. Open Parity Public 969 to verify contents

## Website steps (Navidrome web UI, same task)
1. Log in, open Albums, open Parity Album.
2. Add Parity Track 2 to the existing public playlist "Parity Public 969" via the track menu, without touching visibility.
3. Add Parity Track 3 the same way.
4. Open Playlists > Parity Public 969; read back via Subsonic getPlaylist (public=true, tracks 1-3).

## Saved data
Buggy: playlist public=false/absent (private) after adding tracks. Correct: public=true preserved.

## Neutral goal (no failure hint)
Add tracks Parity Track 2 and Parity Track 3 to the existing public playlist "Parity Public 969" (seeded public with Parity Track 1), without changing its visibility.

## Resolution g2 (2026-12-22)
See RESOLUTION-g2.md for verdict and evidence. Screening only; NOT PROVEN, nothing downloaded/run.

## Resolution H3 (2026-12-22, screening only, NOT PROVEN, nothing downloaded/run)
- Verdict: **REJECT**. Honest post-sign-in actions 7 (<12), no genuine >=12 route without invented enrichment/repetition. All else passes (verbatim 768w, PR1029 Fixes #969, v4.25.5->v4.26.1 universal+cleartext, Navidrome 0.63.2 pinned, cap 2/3). No genuine >=12 route: reporter reproduce is add ONE track to a seeded public playlist (search, type, open album, overflow, add to playlist, tap playlist =6, +1 navigation =7 max). Two tracks =9-10 repeat, third invented. Create-public-playlist-in-app route is contaminated: making it public uses the same chooser switch whose ViewModel value is retained (report's second problem), so a subsequent add may not trigger; seeded-public is the required starting state. Album-level add is shorter, not longer.

## Resolution M1 tier-B (2026-12-22, screening only, NOT PROVEN, nothing downloaded/run)
- Verdict: **READY-B** (tier B sub-12 authorized; tier A 12+ unchanged). Supersedes H3 REJECT,
  whose sole blocker was honest actions 7 (<12). All other gates verified in pack (see
  ../RESOLUTION-M1-tierB.md): verbatim 768w, PR #1029 Fixes #969, v4.25.5->v4.26.1 official
  universal pair + cleartext source-verified both tags, Navidrome 0.63.2 exact Docker, website
  same-task correct, wrong saved playlist.public API-checkable, cap Tempus 2/3.
- Honest goal/actions for prove: add ONE track to seeded public playlist "Parity Public 969"
  (search, type, open album, overflow, Add to playlist, tap playlist =6, +1 navigation =7).
  The 14-step two/three-track text above is superseded padding/repeat — do not use as goal.
  Seeded-public start required. Prove gates: signer/SHA/native libs at approved download,
  device recount, buggy public=false 3/3, fixed+website public=true.
