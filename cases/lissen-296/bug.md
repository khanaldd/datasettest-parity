# lissen-296 — Latest podcast episodes get unmarked as finished
> Status update (AU5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.
- Verdict: **HOLD-A** (screening only, NOT PROVEN) — recount/affordance gate below
- Issue: https://github.com/GrakovNe/lissen-android/issues/296 opened 2025-10-28, Lissen 1.7.2, Audiobookshelf 2.30.0. ~95w substantive. Fully reproducible per report, multiple podcasts.
- Fix: release 1.12.11-release (2026-10-10) notes: "fix: do not report the prepared position before the user plays or seeks (#296) (#558)". Before: 1.12.10-release (2026-10-06) lissen-1.12.10-release.apk 15281669B. After: 1.12.11-release lissen-1.12.11-release.apk 15281865B. Single official APK, no abi splits at either tag (universal presumed, verify x86_64 libs).
- Cleartext exact both tags: network_security_config cleartextTrafficPermitted="true" (raw verified AH3).
- Server: advplyr/audiobookshelf:2.37.1 amd64 digest sha256:10f3490855630aa024ba618b90ba6f58f3d9d7063dd77e1d1e958fdc4ede7c70 (era of fix pair; report server 2.30.0, compat gate — or pin 2.30.0 amd64 sha256:ccb15a7017cea... full digest at seed). Port 12704.
- Website: ABS web mark episodes finished, reopen podcast — stays finished.
- Wrong: latest episode mediaProgress isFinished=false/currentTime reset merely on opening podcast in app; right: stays finished.
- Cap: Lissen +337 =2/3 if both. Dedupe clean vs merged194.
- HOLD reason: genuine 12+ route unproven. Mark-finished affordance in Lissen episode UI unverified (book mark-finished was feature request #440 in 2026-06). Proposed route below needs device/UI evidence; do not count padding navigation. Promote only if mark-finished (or play-to-end per episode) route verified >=12 genuine.

## Proposed app steps (13, UNVERIFIED affordance)
1. Tap Podcasts/library 2. Tap seeded podcast
3-10. For each of 4 newest episodes: open episode menu, tap Mark finished (2x4)
11. Back to podcast list 12. Reopen podcast (BUG STEP) 13. Open latest episode detail

## Website steps
ABS web: open podcast, mark same 4 episodes finished, reopen podcast; all stay finished.

## Neutral goal
Mark the four newest episodes of the seeded podcast as finished, then reopen the podcast to check them.
