# lissen-337 — Audiobooks not getting finished on server
- Verdict: **READY-A candidate** (screening only, NOT PROVEN, nothing run/downloaded)
- Issue: https://github.com/GrakovNe/lissen-android/issues/337 opened 2026-01-16, latest server+app at report (version unstated). Substantive ~30w, short-clear. Commenter debugging (in issue): on last chapter finish app jumps to first chapter and syncs progress currentTotalTime=0.0, resetting server progress — wrong server data, not merely missing.
- Fix: PR #385 https://github.com/GrakovNe/lissen-android/pull/385 in release 1.9.5 (2026-04-10) "Fix #337"; patch cancels synchronization when playback ends/wraps. App fix.
- Before: 1.9.4 (2026-04-07) app-release.apk 74748549B. After: 1.9.5 (2026-04-10) app-release.apk 74748549B (same size, different build). Single official APK, no abi splits in app/build.gradle.kts at either tag (universal presumed; x86_64 native libs verify at download — prove gate).
- Cleartext exact both tags: app/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true" at 1.9.4 and 1.9.5 (raw verified AH3). Lowercase http:// scheme accepted pre-fix (PR383 only fixed uppercase HTTP://).
- Server: Audiobookshelf advplyr/audiobookshelf:2.33.1 amd64 digest sha256:5a8a20c28e0193ab8b038623dd16d2f68f490c2544cc7debfe4658f42c71b3f9 (era of fix pair; report server unstated, compat gate). Port 10231.
- Website: ABS web player play same book through chapters to natural end — finished=true, progress=duration.
- Wrong: mediaProgress isFinished=false, currentTime~=0 after finishing; right: isFinished=true/currentTime=duration.
- Cap: Lissen 0/3, uncapped family. Dedupe: not in merged194.
- Gates: signer+x86_64 libs; seed 12 short tracks/chapters; final track must end naturally (not seek-past) deterministically 3x; next-track affordance/labels recount; timing/sync wait standardized.

## App steps (post-sign-in, 15)
1. Tap library/audiobooks 2. Tap seeded 12-track book 3. Tap Play
4-14. Tap Next track 11 times (tracks 2..12), letting each start
15. Let final track play to end, then pause/close player

## Website steps
ABS web: open book, Play, Next chapter 11 times to chapter 12, let it finish. API mediaProgress finished.

## Neutral goal
Listen to the seeded 12-track audiobook from the start, skipping to each next track, and let the final track play to the end so the book is finished.
