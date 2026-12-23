# lespas-174 — READY-B (staging R4, NOT PROVEN)
- LesPas #174 — moving photo to remote album resets server file date to now
- Issue: https://github.com/scubajeff/lespas/issues/174
- Report: verbatim retrieved in full closed dump (raw/lespas-p2.json); 193w body + comments. User (2.9.10, Pixel 5, Android 14): moving a picture from phone/backup to a remote album gives it the 'now' timestamp on the server; file date before move 08.06.24, after move 23.06.24 in Nextcloud frontend. Maintainer could not replicate with EXIF-bearing file; fix commit f3b60cd (2024-06-22) 'process additional timestamp pattern from media filename. fixes #174' adds aPattern YYYY[-_]MM[-_]DD[-_]HH[-_]MM[-_]SS to Tools.parseDateFromFileName.
- Pair: buggy 2.9.10 (reported; compare 2.9.10...f3b60cd ahead 11 = fix absent) -> first-fixed 2.9.11 (fix ancestor, compare behind 81). F-Droid archive site.leos.apps.lespas precedent (lespas-40/105); exact asset/size/signer/x86_64 verify at approved download, not downloaded.
- Cleartext exact: usesCleartextTraffic=true + networkSecurityConfig in AndroidManifest.xml at tags 2.9.10 AND 2.9.11 (raw read 2026-12-22) => http://10.0.2.2:12907.
- Server: nextcloud:29.0.4-apache (Docker Hub tag 200; era Jun 2024, NC version unstated in report - pin/compat gate at seed). No extra server app needed (WebDAV).
- Seed (deterministic): EXIF-absent JPEG named e.g. IMG_2024-06-08-12-10-00.jpg (matches ONLY new aPattern; old patterns need contiguous YYYYMMDD or aperture millis) placed in emulator DCIM/gallery; same file on disk with mtime 2024-06-08 12:10 for web arm. Remote album pre-created on server.
- Journey (~9 post-sign-in): open Les Pas, gallery, select seeded photo, move/add to remote album, choose album, confirm, wait sync. Web arm: upload same file into same album via Nextcloud web (browser lastModified = seeded mtime).
- Check: WebDAV PROPFIND getlastmodified. Buggy: ~now (move time). Fixed + web: 2024-06-08 12:10 (filename/lastModified). Wrong server-saved data, deterministic.
- Cap: LesPas ready 105(A)+40(B)=2/3 -> this fills 3/3.
- Gates: archive x86_64/signer, NC29.0.4 compat with 2.9.10/11, picker route for seeded DCIM file, EXIF-absent confirmation, device action recount, web-upload mtime preservation confirm at prove.
- NOT PROVEN. Screening only; nothing downloaded/run/posted/pushed/PC.

## R-merge2 audit 2026-12-22
Merged verdict READY-B; see AUDIT.md. Screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written.
