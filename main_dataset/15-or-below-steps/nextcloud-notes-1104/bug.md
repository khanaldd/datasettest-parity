# nextcloud-notes-1104 — READY-B (O1) — NOT YET RUN

- Issue: https://github.com/nextcloud/notes-android/issues/1104 (opened 2021-03-24, closed 2021-04-25)
- App: Nextcloud Notes Android (it.niedermann.owncloud.notes). Buggy 3.2.2 (reported; regression vs 3.1.4) -> first fixed 3.4.1 (maintainer comment "Fixed in v3.4.1"; reporter confirmed dash allowed in 3.4.1).
- Server reported: Nextcloud 17.0.10, Notes server app 3.6.4. Docker library/nextcloud:17.0.10-apache (tag verified on Docker Hub); install/record Notes server 3.6.4 at seed.
- Report: 422 words incl. template; substantive text clear. Reporter explicit: "Everything works as expected with the Notes app on the server, this issue with the dash happens only in the Android app" and file saved on server without dash.
- Cap: Notes 1 existing HOLD (2732) -> 2/3. Distinct cause from 2732 (title markdown-strip vs favorite blanking).
- Actions: 16 honest app actions below.
- APK/cleartext: F-Droid/Izzy archive 3.2.2 + 3.4.1 both 6.7M, no native ABIs listed (universal, x86_64-installable; verify at install). Files SSO chain named: Nextcloud Files 3.16.0 archive 19M ABIs incl. x86_64; Files manifest at stable-3.16.0 usesCleartextTraffic="true" (SSO-executed network, record at proof).

## Blockers (named, not closed)
1. Signer/SHA-256 pending download approval (screening only).
2. Notes server app 3.6.4 install on NC 17.0.10 to record at seed; confirm web create with same title keeps dash (reporter says web correct).

## Neutral goal
Create a note titled "2021-03-24 - Example note title" with a short body, keeping the separator dash in the saved title/filename.

## App steps (bug step marked)
1. Open Nextcloud Files app, connect to http://10.0.2.2:12903, sign in with made-up test account.
2. Open Notes app, select account.
3. Tap new note.
4. Type title "2021-03-24 - Example note title".
5. Tap body area.
6. Type body "Parity seed body."
7. Go back to note list to save. **<- BUG STEP: separator dash stripped, saved as "2021-03-24 Example note title"**
8. Read title in list.
9. Open the note again.
10. Read title in editor.
11. Edit title to re-add the dash.
12. Go back to list to save again.
13. Read title in list again.
14. Open note menu/details and read filename/title.
15. Create a second note titled "2021-03-25 - Second example" the same way.
16. Query Notes API / WebDAV listing (check.json) and compare titles/filenames.

## Website steps
Same server in Nextcloud Notes web UI: create note with title "2021-03-24 - Example note title" and same body, save, read title/filename via API; expect dash preserved.

## Saved-data expectation
Right: title/filename contains "2021-03-24 - Example note title" (.md). Wrong (buggy): "2021-03-24 Example note title" (dash removed server-side).

Status: NOT YET RUN

## RESOLUTION g3 (2026-12-22) — HOLD, NOT READY, NOT YET RUN
- Server app pin: Nextcloud 17 -> Notes server app 3.6.4 (stable channel) per https://apps.nextcloud.com/apps/notes , matching report (NC 17.0.10 / Notes 3.6.4). Compose now pins procedurally: install notes app at seed, verify occ app:list shows notes 3.6.4 before any run, abort if different.
- x86_64 evidence: archive https://apt.izzysoft.de/fdroid/index/apk/it.niedermann.owncloud.notes?repo=archive lists 3.2.2 (2021-03-14) and 3.4.1 (2021-05-02); fetched page shows ABIs only for latest (incl. x86_64), NOT for 3.2.2/3.4.1. Pack claim 'no native ABIs listed / universal' remains inferred, not explicit x86_64 evidence for the pair. Verify APK native libs at download approval; do not claim proven.
- Honest post-sign-in recount: 9 (select account, new note, type title, tap body, type body, back/save [bug], open note, edit title re-adding dash, back/save). Second note in pack is a repeat; category/favorite/formatting enrichment is not in report. 9 < 12.
- Strong saved-data evidence, but action gate + x86_64 inference fail all-criteria test => HOLD.

## O1 2026-12-22
READY-B, 9 actions tier B (g3 recount; pack 16 not used). Exact-tag cleartext both sides; no abiFilters/splits either build.gradle. Server pin NC 17.0.10 + Notes 3.6.4 occ-verify gate. See ../RESOLUTION-O1.md.
