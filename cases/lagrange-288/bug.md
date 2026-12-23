# lagrange-288 — READY-A (screening only, NOT proven)

Issue: https://github.com/van-geaux/lagrange-reader/issues/288 (319 words verbatim in bug-report.txt)
Fix: PR #289 commit bc717b4 'fix: advance audiobook asset identity to active track' (2026-10-13); first release v2.1.0 (release notes list bc717b4). Before v2.0.0 (reported version).
Server: BookOrbit ghcr.io/bookorbit/bookorbit:v3.3.0 (server version named in report) + pgvector/pgvector:pg18. GATE: exact GHCR tag v3.3.0 NOT verified (anonymous GHCR check did not complete; approval timed out 2026-12-22).
Cleartext http://10.0.2.2: network_security_config.xml base-config cleartextTrafficPermitted=true at v2.0.0 and v2.1.0 (raw.githubusercontent, checked 2026-12-22).
x86_64: Official x86_64 release assets Lagrange-2.0.0-x86_64.apk (30,369,570 B HEAD) and Lagrange-2.1.0-x86_64.apk (30,902,674 B HEAD).
Actions: 14 post-sign-in (login/setup/verification excluded)
Cap: see gates/index.

## App steps
1. Open Library tab
2. Tap the multipart audiobook
3. Tap Play
4. Open track/chapter list
5. Select track 3 of 4
6. Tap Play
7. Seek forward 30s
8. Seek forward 30s
9. Open track list
10. Select track 4
11. Tap Play
12. Seek forward 30s
13. Pause
14. Back to book page

## Website steps
1. Open same book in BookOrbit web player
2. Play, seek into track 3/4 equivalent position
3. Pause; progress saved correctly (verify at prove time)

## Saved data
Wrong (buggy APK): Server progress capped at first track's share (~25% for 4 equal tracks; report: ~4.86% for 20 parts), audioAssetId stays track 1.
Right (fixed APK + website): Progress reflects actual position across all tracks (~75-100%).

## Neutral goal
Listen to the multipart audiobook 'Parity Test Book' starting from the third track, continue into the fourth track, then pause. Your listening progress should be saved to the server.

## Gates
GHCR exact tag unverified; multipart seed grouping in BookOrbit unverified; progress-sync timing/determinism; website same-task unverified; API route TBD.

## RESOLUTION-E holds (2026-12-22, screening only, NOT PROVEN)
READY-TO-PROVE (conditional, NOT PROVEN). BookOrbit GHCR tag is `ghcr.io/bookorbit/bookorbit:3.3.0` (no v prefix; pack compose still says v3.3.0 - fix before prove) https://newreleases.io/project/github/bookorbit/bookorbit/release/v3.3.0 . Seed: Folder-as-Book, multi-track folder grouped, zero-padded tracks https://github.com/bookorbit/bookorbit-site/blob/HEAD/src/content/docs/library-file-structure.md . Web: built-in audiobook player / Read-Listen https://bookorbit.app/book-details . Recount 12: library, book, play, track list, track3, play, seek, track list, track4, play, seek, pause (back excluded). Gates: device recount if select auto-plays, signer/SHA at download, API progress route capture, sync-timing wait, compose tag correction.
