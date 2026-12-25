# nextcloud-7925 — Sharing subfolder B by email shares parent folder A instead (READY, tier A)

Status: **READY-A — ready-to-prove, screening only, NOT PROVEN.** Nothing downloaded, run, posted, pushed, or written to Samarg's PC. Merged R1 2026-12-22.
Verdict reason: verbatim user report (263w), app fix PR #7992 merged 2021-02-24 explicitly "Fix https://github.com/nextcloud/android/issues/7925", wrong server share record (parent path), website correct per reporter, deterministic regression (worked 3.14.3, broken 3.15.0), official APK pair with x86_64 + cleartext verified at source tags, contemporary Docker pin exists. NC Files cap: 1 ready in merged (16039) + this = 2/3.

## Report
- Repo/issue: nextcloud/android #7925 "Shares wrong folder", https://github.com/nextcloud/android/issues/7925
- Reporter Jebop, 2021-02-03; app 3.15.0, server 20.0.6, Android 8.1. Verbatim in bug-report.txt (263 words).
- Reporter: worked on 3.14.3; "works as expected on the Nextcloud server version" (website oracle).
- Fix: PR #7992 "Fix wrong sharing behavior" merged 2021-02-24 (ecbf815f), also fixes #7987/#7998. Release 3.15.1 (2021-03-10) notes list "share fix" — first-fixed = 3.15.1.

## Wrong server data
Sharing subfolder B (inside A) by email creates the share for parent folder A: generated email links to A, subject says A shared. Readback: OCS Sharing API `GET /ocs/v2.php/apps/files_sharing/api/v1/shares` -> share `path`/`file_target`: buggy `/A`, fixed/website `/A/B`. Prove gate: confirm via API that the share record path (not only email text) is /A on buggy; if only email text is wrong and share path is /A/B, downgrade.

## Journey (honest post-sign-in recount, tier A = 12)
Sign-in excluded, no seed (folders built in-app, genuine):
1. Tap + (new)  2. Tap New folder  3. Type folder A name  4. Tap Create
5. Open folder A
6. Tap +  7. Tap New folder  8. Type folder B name  9. Tap Create
10. Tap share icon on B  11. Type recipient email  12. Tap the email share option that pops up
Then OCS API readback of share path. Count 12, tier A. Device recount gate: if share UI merges steps 10-12 into fewer taps on 3.15.0, recount honestly (floor 10 = tier B).

## APK pair (official, not downloaded)
- Buggy: com.nextcloud.client 3.15.0 (GitHub release stable-3.15.0, 2021-02-02, nextcloud-30150090.apk 19,001,255 B; F-Droid archive listing x86_64 among ABIs).
- Fixed: 3.15.1 (stable-3.15.1, 2021-03-10, nextcloud-30150190.apk 19,099,303 B; F-Droid archive x86_64).
- Cleartext http://10.0.2.2: VERIFIED at both source tags stable-3.15.0/stable-3.15.1 — AndroidManifest usesCleartextTraffic="true" + res/xml/network_security_config.xml base-config cleartextTrafficPermitted="true" (raw.githubusercontent.com, 2026-12-22).
- Signer continuity gate at download (same channel both arms; list + Samarg OK before download).

## Server
Docker nextcloud:20.0.6-apache (reporter's server; tag exists on Docker Hub, checked 2026-12-22) + contemporary DB (postgres:13 / mariadb:10.5 pin at seed). Loopback port 12502 (merged R1). Mail: share-by-email needs mail config or read share record via API instead of delivered mail; seed a second user/email identity, no real mail leaves.
