# koharia-100 — In "Long Strip" reading mode the progress is not sent to the server if you scroll to a new volume
- Verdict: **READY-A candidate** (screening only, NOT PROVEN, nothing run/downloaded)
- Issue: https://github.com/Mister-album/Koharia/issues/100 opened 2026-09-25, Koharia "0.50." (=0.5.0 per maintainer reply), Komga 1.27.1, Galaxy Tab S6/Android 12. Substantive ~35w, short-clear (precedent koharia-72).
- Fix: maintainer comment on issue: progress check now also runs when scrolling into a preloaded volume; fix included in 0.6.0. No PR/commit linked — prove gate: fixed arm must actually sync book2. Note v0.6.0 released 2026-09-24, day before report on old 0.5.0; pair is still buggy->fixed.
- Before: v0.5.0 (2026-09-14) Koharia-v0.5.0-x86_64-release.apk 34278312B. After: v0.6.0 (2026-09-24) Koharia-v0.6.0-x86_64-release.apk 35011919B. Official explicit x86_64 assets.
- Cleartext exact both tags: app/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true" at v0.5.0 and v0.6.0 (raw verified AH3).
- Server: Komga gotson/komga:1.27.1 amd64 digest sha256:2912fb1b644a443fc645492d145e8c897928be25f5c8083830f8f0e748a75624 (Docker Hub, matches report). Port 12703.
- Website: Komga web reader read book1 fully then book2 to page 4 — same reading task, progress saved for both.
- Wrong server data: book2 readProgress absent/page 0 (only started book synced, per report); right: book2 page=4 (and book1 completed). Absent-progress precedent komelia-105/koharia-72 READY-B.
- Cap: Koharia ready 1/3 (72B) + this =2/3. Dedupe: not in merged194; komelia-109 is existing-dataset different app.
- Gates: signer match; seed series 2 books x>=6 pages; long-strip preload must cross volume deterministically 3x; UI labels/scroll-per-page recount on device (floor must stay >=12 without padding scrolls).

## App steps (post-sign-in, 16)
1. Open reader/settings 2. Tap reading mode 3. Tap Long Strip 4. Back to library
5. Tap seeded series 6. Tap book 1 7. Tap Read
8-12. Scroll through book1 pages 2,3,4,5,6 (5 scrolls)
13. Scroll into book2 page 1 (BUG STEP: preloaded volume) 14. Scroll to book2 page 2
15. Scroll to book2 page 3 16. Scroll to book2 page 4, then exit reader (exit not counted in floor)

## Website steps
Komga web: open series/book1, read to end; open book2, read to page 4; return to series. API readProgress book1 completed, book2 page 4.

## Neutral goal
Set reading mode to Long Strip, read book 1 of the seeded series to the end continuing into book 2, and stop on book 2 page 4.
