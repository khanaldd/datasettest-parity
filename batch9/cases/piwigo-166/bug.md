# piwigo-166 — app upload strips photo metadata, web upload keeps it (READY-B floor11, screening only, NOT PROVEN)
- Issue: https://github.com/Piwigo/piwigo-flutter-app/issues/166 (2023-08-08, 48w SHORT-flagged verbatim, nugget210 association NONE; bug-report.txt). Issue still OPEN, but fix+reporter-confirmation in comments. App/server versions unstated.
- Wrong server-saved data: photo uploaded via app arrives on server with EXIF metadata missing (date/GPS/camera class); same photo via web keeps all metadata (explicit in report). API-checkable via pwg.images.getInfo (date_creation/author/tags) + downloaded original EXIF.
- Fix (app): v2.2.1 release notes (2023-08-18) "Fixed a bug preventing metadatas from being sent during the upload #166"; maintainer 2023-08-11 "fixed...next update 2.2.1", reporter confirms fixed on 2.2.2. First-fixed v2.2.1, last buggy v2.2.0 (2023-08-04).
- Pair (official GitHub APKs, NOT downloaded): buggy v2.2.0 app-release.apk 26899172B -> fixed v2.2.1 app-release.apk 26910889B. Package com.piwigo.piwigo_ng. Cleartext exact: usesCleartextTraffic=true in android/app/src/main/AndroidManifest.xml at BOTH v2.2.0 and v2.2.1 tags (raw read AC4). Universal Flutter APK, x86_64 libflutter + signer verify at approved download.
- Docker: linuxserver/piwigo:13.3.0 digest-pinned (same pin as piwigo-139/61) + mariadb:10.6.12 digest-pinned, port 127.0.0.1:12916 (docker/compose.yml, NOT run). Official-image ruling gate shared with piwigo holds: piwigo/piwigo has no 13.3.0 tag; era server version unstated in report (compat gate).
- Website same task: Piwigo web upload same seeded EXIF photo to same album with same name/author/description/tags/privacy -> metadata present.
- Check: ws.php method=pwg.images.getInfo authenticated (date_creation etc.) and/or download original and read EXIF DateTimeOriginal/GPS; buggy = missing/default, fixed+website = seeded values. Delete image between arms. Seed photo must carry EXIF; app metadata-upload setting must be ON in both arms (setup, excluded from count) or bug is confounded.
- Cap Piwigo ready 139+166=2/3. Dedupe: distinct from 139 (tags) and 61 (camera duplicate).
- Honest actions ~14 (multi-field upload form verified in lib/views/upload/upload_page.dart at v2.2.0: author/description/tags/privacy fields present): open seeded album, FAB/upload, upload-from-gallery, pick seeded EXIF image, confirm, enter name, enter author, enter description, open tags, select tag, confirm tags, set privacy level, tap upload. =13-14. Setup/sign-in/metadata-setting/readback excluded. NOTE recount risk: report itself only requires upload; name/author/description/tags/privacy are the standard upload-form completion (same counting precedent as adopted piwigo-139 HOLD-A 14). If parent applies strict report-only counting, this collapses to ~6-7 tier B — flagged, not hidden.
- HOLD gates: 48w short ruling, open-issue/fix-by-release-notes ruling, linuxserver image ruling, metadata-setting-ON seed determinism, EXIF field choice for check (which metadata server exposes), x86_64/signer at download, recount precedent above.
- NOT reproduced/proven. Screening only; nothing downloaded/run/posted/pushed/PC.
## Neutral goal
Upload the seeded photo to the seeded album with its name, author, description, tag and privacy level.
## Saved data
Buggy: server photo metadata missing. Correct (fixed+website): seeded EXIF metadata present.

AE audit: tier B floor11 (AD), ready 2/3.
