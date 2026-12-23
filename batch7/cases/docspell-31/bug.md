# docspell-31 — shared file saved on server with document-id instead of filename (READY-B, screening only, NOT PROVEN)

- Issue: https://github.com/docspell/android-client/issues/31 (2021-07-07, 106w verbatim, mirisbowring; bug-report.txt). App version unstated.
- Wrong server-saved data: sharing `2021-05-18 hotel recipe.pdf` to Docspell Share saves server document named e.g. `137887.pdf`; WebUI converted/original/document name all that number. Website upload keeps real filename. API-checkable item/attachment name.
- Fix (app): PR #58 DISPLAY_NAME parser, merged 2022-02-28, first-fixed v0.7.0. Pre-fix `uri.getLastPathSegment()`.
- Pair/cleartext exact (merged pack + W1 + X2 recheck): buggy v0.4.0 vc4 (usesCleartextTraffic=true, no NSC; HttpRequest.java:80 getLastPathSegment, multipart part `file` filename=that) -> fixed v0.8.0 vc20 (first cleartext-capable fixed; NSC cleartextTrafficPermitted=true; v0.5.0/v0.7.0 NSC-blocked). http://10.0.2.2:12701 source URL exact route.
- x86_64 gate CLOSED (screening): single official APK asset per release, no splits; both tags app/build.gradle: no abiFilters/splits, deps only appcompat/material/constraintlayout/zxing-java/swiperefresh/okhttp/desugar (pure Java, no native dep). Signer/native-lib contents verify at approved download per precedent — not downloaded here.
  - before docspell-share-0.4.0.apk 3,608,230B https://github.com/docspell/android-client/releases/download/v0.4.0/docspell-share-0.4.0.apk
  - after docspell-share-0.8.0.apk 4,270,256B https://github.com/docspell/android-client/releases/download/v0.8.0/docspell-share-0.8.0.apk
  - package org.docspell.docspellshare. NOTE identical size 0.7.0-0.9.0 in API metadata — verify hash/signer/version at download.
- Docker gate CLOSED (screening, not run): era pin server v0.34.0 (2022-03-21, same day as fixed app v0.8.0). Official era compose at eikek/docspell v0.34.0 docker/docker-compose/docker-compose.yml, floating tags exact-pinned in docker/compose.yml:
  - docspell/restserver:v0.34.0 amd64 sha256:4b33c0d8520dc0b93f26c0d6f25763b08b3271e2a03fdf0089802092c8e819e5 (Docker Hub metadata 2026-12-22, pushed 2022-03-21)
  - docspell/joex:v0.34.0 amd64 sha256:ee6dd1edae07154e90c08db32340813b34cb00e988b7ca0824ce89a34e6eb4d7
  - postgres:14.2 amd64 sha256:d6809f4833ca6caf11a4969a7f41420d3e5fcf26b8c9ca4253c34d5a5fa377cc (era compose exact)
  - solr:8.11.1 amd64 sha256:9da258c26ec3cd05bdfd790ee6567bd5db2a161a8a7fdf1694a6a3dce97cdd4e (era compose solr:8 exact-pinned to era 8.11.1)
  - consumedir/dsc dropped (watch-folder not in task). Port 127.0.0.1:12701:7880 (merged audit 9615 / old pack 9660 — parent renumber at merge).
- Compat CLOSED: server v0.34.0 docs/api/upload.md + UploadRoutes.scala: POST multipart/form-data part `file` to /api/v1/open/upload/item/<source-id> (Android client route) and /api/v1/sec/upload/item (webapp); filename taken from multipart part. Both client arms post same part name; only filename value differs.
- Determinism (W1): stock Files/DocumentsUI internal-storage share URI last segment `primary:Download/<name>` != display name, same root cause; thread records primary:-prefix + numeric outcomes. Exact saved string (server sanitisation) is prove readback, not assumed. If prove stock route saves correct name, case rejects at prove.
- Website same task: Docspell web upload same seeded PDF -> item name = real filename.
- Check: GET /api/v1/sec/item/search (ItemRoutes.scala v0.34.0) authenticated; item/attachment name field. Reset/delete item between arms; wait joex processing.
- Cap Docspell 0/3. Dedupe: merged row151 HOLD-B, this is resolution not new unique.
- Honest actions ~6 tier B (open Files, locate PDF, share, pick Docspell Share, pick/confirm target, confirm upload). Setup excluded.
- NOT reproduced/proven. Screening only: nothing downloaded/run/Docker-started/posted/pushed.

## Neutral goal
Upload the seeded PDF to Docspell using the share action so it appears in Docspell with its filename.

## Saved data
Buggy: server item/attachment name = document-id-derived (numeric or primary:-prefixed), not seeded filename. Correct (fixed+website): seeded filename.
