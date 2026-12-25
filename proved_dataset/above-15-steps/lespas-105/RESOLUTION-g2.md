# Resolution g2 — lespas-105: READY-TO-PROVE (not proven)

Verdict: **READY** (ready to attempt proof; nothing downloaded/run). Pack updated to five photos.

## 5th photo / action recount: GENUINE, reaches 12
Report task is plural throughout: "adding pictures to a new remote album", "any new photos I add", steps "select photos" / "Create a new remote album for those photos": https://github.com/scubajeff/lespas/issues/105 . Quantity of photos in the album is a goal parameter of the same single task, not a repeated separate task or verification padding. Five photos therefore genuinely count:
1 tap '+', 2-6 tap photos 20230128_120001.jpg .. 20230128_120005.jpg, 7 tap Add/Done, 8 tap create-new-remote-album, 9 tap album-name field, 10 type "Parity LesPas 105", 11 tick remote-album checkbox, 12 tap Create/Confirm. Final album-open is observation and is NOT counted. Audit 11 (four photos) -> **12 post-sign-in** with the fifth.
Website route updated to upload the same five files; check.json/seed updated with 20230128_120005.jpg.

## Picker gate (prove gate, recorded)
Mechanism: buggy 2.7.2 PickVisualMedia hides original filenames (DISPLAY_NAME is a numeric id), fixed 2.7.3 reverts to GetContent (commit 3cd7584a, pack evidence). Android Photo Picker returning numeric display names instead of originals is documented upstream: https://issuetracker.google.com/issues/268079113 . Two-sided prove gate on the actual emulator Android version: (a) buggy picker must actually hide names (else no repro), and (b) fixed GetContent must actually expose original names on that Android version (modern GetContent may route through a picker that also hides names — if fixed also renames, pair fails and pack drops). Record picker UI/Android version per route; do not change the goal to force a result.

## Criteria recount
- Verbatim: yes, 176-178 words in bug-report.txt.
- App fix: commit 3cd7584a reverting PickVisualMedia, "fixed #105"; 2.7.2 reported buggy, 2.7.3 first fixed (pack ancestry evidence).
- Wrong saved: server album files get incrementing numeric names, originals lost; fixed/website preserve all five original filenames (check.json PROPFIND).
- Website correct: Nextcloud Files upload preserves filenames.
- Actions: **12** with five photos, above.
- Deterministic: yes subject to picker gate; wait for upload completion, check final server state, repeat.
- APK pair: F-Droid archive site.leos.apps.lespas_79.apk (2.7.2) -> _80.apk (2.7.3), ABIs incl. x86_64 and cleartext source-verified at both tags (pack evidence); signer/SHA at download.
- Docker: nextcloud:25.0.2-apache exact tag in compose (contemporary inferred, reporter server version unstated — flagged in bug.md); WebDAV only, no server app needed. Exact-tag existence to re-confirm at download/pull time.
- Cap: LesPas 1/3.
