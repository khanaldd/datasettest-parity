# piwigo-139 — upload with multiple tags saves only one tag (READY-B, screening only, NOT PROVEN)
- Issue: https://github.com/Piwigo/piwigo-flutter-app/issues/139 (2023-02-06, 26w SHORT-flagged verbatim, kav72; bug-report.txt). Server v13.3.0, app version unstated ("Stable and Beta"), plugins Colored Tags/Tag groups (seed without plugins = determinism gate).
- Wrong server-saved data: adding multiple tags on upload saves only one tag on server image. Website upload with same tags saves all. API-checkable image tag_ids.
- Fix (app): commit 70e8fad/f607a80 2023-02-07 "Fixed upload with multiple tags", first in v2.0.1-beta (2023-02-14) and stable v2.1.0 (2023-06-27).
- Pair candidates (official GitHub APKs, NOT downloaded): buggy stable v1.2.1 app-release.apk 26241476B or beta v2.0.0-beta 24722663B -> fixed v2.0.1-beta 25717018B / v2.1.0 26697847B. Which channel reproduces = HOLD gate. Cleartext exact: usesCleartextTraffic=true at v1.2.1/v2.0.0-beta/v2.0.1-beta/v2.1.0 manifests. No abiFilters in android/app/build.gradle (Flutter universal; x86_64 libflutter verify at approved download). Package com.piwigo.piwigo_ng.
- Docker: linuxserver/piwigo:13.3.0 amd64 digest-pinned + mariadb:10.6.12 digest-pinned, port 127.0.0.1:12915 (docker/compose.yml, NOT run). Official-image ruling gate: piwigo/piwigo has no 13.3.0 tag.
- Website same task: Piwigo web upload same seeded image, same name/description/3 tags/privacy -> all 3 tags saved.
- Check: ws.php method=pwg.images.getInfo / pwg.tags.getImagesList authenticated; tag list for uploaded image id.
- Cap Piwigo 0/3 ready. Dedupe: not in merged 172.
- Honest actions ~14: open seeded album, FAB, upload-from-gallery, pick seeded image, confirm, enter name, enter description, open tags, select tag1, tag2, tag3, confirm tags, set privacy level, tap upload. Upload form fields name/description/tags/privacy verified in v1.2.1 UploadGalleryViewPage.dart. Setup/sign-in excluded.
- HOLD gates: 26w short ruling, buggy channel/pair, plugin-free determinism, linuxserver image ruling, x86_64/signer at download.
- NOT reproduced/proven. Screening only.
## Neutral goal
Upload the seeded photo to the seeded album with its name, description, three tags and privacy level.
## Saved data
Buggy: server image has only 1 of 3 tags. Correct (fixed+website): all 3 tags.
- AD1 audit: READY-B per RESOLUTION-AC1 (floor11/ceiling14, beta pair v2.0.0-beta->v2.0.1-beta, plugin seed spec, linuxserver precedent). NOT PROVEN, not run.
