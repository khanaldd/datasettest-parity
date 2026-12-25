# Validation — PROVEN

- Case: piwigo-166
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51768595633
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"metadata": "missing/default"}}
- Verified steps: 19 agent actions incl. login: 1 tap protocol selector, 2 pick http, 3 type server, 4 type username, 5 type password, 6 tap Login, 7 open Parity Album, 8 tap FAB, 9 tap Upload Photos, 10 pick parity-piwigo.jpg, 11 type title, 12 type author, 13 type description, 14 tap privacy, 15 pick Everybody, 16 tap Tags, 17 pick parity-tag-1, 18 tap Confirm, 19 tap Upload. Excluded: photos-permission Allow (20th if counted), settings check (Strip Private Metadata verified OFF, its default, both arms), scrolls, harness seed/API verification.
- Server check `pwg.images.getInfo`: buggy image date_creation=null, latitude=null, longitude=null; fixed/website date_creation=2023-05-17 12:34:56, latitude=51.500000, longitude=0.125000 (seeded EXIF fixture).
- Second route: buggy APK, minimal upload form (title only, no author/description/privacy/tags) — also missing/default (new image id 8).
- Per-arm fixture variant (JPEG comment segment, EXIF unchanged) prevents Piwigo md5 dedup from skipping repeat uploads; each arm created a new image (buggy ids 2-4, fixed 5-7, second 8, website 9). This supersedes the earlier ROUTE-DEPENDENT filing (run 51762165552), whose second route was dedup-skipped and read back a fixed-arm image.
- Website oracle also right standalone in run 51736758906; explore buggy wrong 51751023494, explore-fixed right 51751212435.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"metadata": "missing/default"} | {"metadata": "missing/default"} |
| buggy-2 | {"metadata": "missing/default"} | {"metadata": "missing/default"} |
| buggy-3 | {"metadata": "missing/default"} | {"metadata": "missing/default"} |
| fixed-1 | {"metadata": "missing/default"} | {"metadata": "seeded EXIF DateTimeOriginal+GPS"} |
| fixed-2 | {"metadata": "seeded EXIF DateTimeOriginal+GPS"} | {"metadata": "seeded EXIF DateTimeOriginal+GPS"} |
| fixed-3 | {"metadata": "seeded EXIF DateTimeOriginal+GPS"} | {"metadata": "seeded EXIF DateTimeOriginal+GPS"} |
| second-route | {"metadata": "seeded EXIF DateTimeOriginal+GPS"} | {"metadata": "missing/default"} |
| website | {"metadata": "missing/default"} | {"metadata": "seeded EXIF DateTimeOriginal+GPS"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
