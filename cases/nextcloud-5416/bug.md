# nextcloud-5416 — Creating file "Grüße" saves it on server as "gr??e" (READY, tier B)

Status: **READY-B — ready-to-prove, screening only, NOT PROVEN.** Nothing downloaded/run/posted/pushed/PC. Merged R1 2026-12-22.
Verdict reason: verbatim user report (122w), app fix PR #5614 "Use UTF8 PostMethod everywhere" merged 2020-03-10 explicitly "Fix #5416" (request-encoding code), wrong saved server filename (ü/ß -> ?), website creates correct name, deterministic encoding bug, official APK pair x86_64 + cleartext verified at tags, contemporary Docker pin exists. NC Files cap: 16039 ready + 7925 (this slice) + this = 3/3 if both promoted — cap ruling for parent.
Caveat: error dialog "Error creating file from template" is visible, but file is nonetheless created on server with corrupted name and cannot be opened/deleted — wrong saved data, not a clean block.

## Report
- nextcloud/android #5416, https://github.com/nextcloud/android/issues/5416, reporter jakejoh 2020-02-06, app 3.10.1, server 18.0. Verbatim bug-report.txt (122w incl server log lines).
- Server log in report: requested uri .../gr%3F%3Fen.xlsx, script path 'gr??en.xlsx'; "normalizing failed for files/grüße.md".
- Fix PR #5614 merged 2020-03-10 (e891411a). First release after: 3.11.0 (2020-03-26) — first-fixed inferred chronological, gate: confirm PR in 3.11.0 (milestone/changelog) at prove prep; if not, next 3.11.1.

## Wrong server data
File created via app template flow with name Grüße.md/.xlsx is stored on server as gr??e.* (non-ASCII bytes replaced by ?). Readback: WebDAV PROPFIND / OCS files listing name: buggy gr??e.md, fixed/website grüße.md (exact case per input).

## Journey (honest post-sign-in recount, tier B)
1. Tap +  2. Tap New file / create from template  3. Type Grüße (name field)  4. Choose template/type (.md) if prompted  5. Tap Create
Then PROPFIND readback. Count 5-6 depending on template picker; tier B labelled, no padding. Longer variant (create folder Grüße, then file inside) only if genuine UI route — do not pad to 12.

## APK pair (official, not downloaded)
- Buggy: com.nextcloud.client 3.10.1 (stable-3.10.1, 2020-02-05, nextcloud-30100190.apk 16,454,013 B; F-Droid archive x86_64).
- Fixed: 3.11.0 (stable-3.11.0, 2020-03-26, nextcloud-30110090.apk 16,568,045 B; F-Droid archive x86_64).
- Cleartext: VERIFIED both tags — usesCleartextTraffic="true" + network_security_config base-config cleartextTrafficPermitted="true" (raw source, 2026-12-22).
- Signer continuity gate at download.

## Server
Docker nextcloud:18.0.4-apache (contemporary 18.0.x; tag exists Docker Hub) + postgres:12/mariadb:10.4 pin at seed. Port 12905 merged R1. Template creation needs richdocuments/text app? Gate: confirm .md template create route exists on stock NC18 without extra apps; fallback create plain file named Grüße.txt if same PostMethod path.
