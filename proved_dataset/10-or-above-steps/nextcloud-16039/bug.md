# nextcloud-16039 — editing a link share resets its remaining download limit
UPGRADED B2-1: conditional ready-to-prove (screening only, NOT PROVEN). API-field procedure + versions resolved below; prove gates apply.

- Issue: https://github.com/nextcloud/android/issues/16039 opened 2025-12-01. Steps: set link share download limit, download a few times, change something on the share (e.g. name); limit resets. Expected: limit unchanged unless modified; "Server works the same" (website correct, reporter-stated).
- Fix: PR #16059 "fix: update file download limit", merged 2025-12-09, merge 2ef418808b0f86b8fc37dd8ab091f036584cfae1, issue linked in PR body. Root cause (staging-B source check): buggy app pre-fills download-limit input with total `limit` and re-sends it on any share edit; server resets download count when a limit is set, so remaining jumps back to total. Fixed app pre-fills/sends `limit - count` (remainingDownloadLimit()).
- Versions RESOLVED as inferred pairing (report left app/server versions blank `/`, stated): buggy 3.34.1 (2025-11-13, last stable before report; source at stable-3.34.1 shows total-limit prefill) + fixed 3.35.0 (2026-01-19, first stable after fix merge; source at stable-3.35.0 contains remainingDownloadLimit). Server nextcloud:32.0.2-apache (contemporary; Docker Hub tag verified staging-B; download limit in share settings since NC30, files_downloadlimit capability required — verify enabled at seed).
- Report words: 165 total incl. template; substantive bug text ~55 words — FLAGGED below 150 preference on substance (verbatim in bug-report.txt; steps/expected/actual unambiguous, fix directly linked).
- Action count: 14 (medium; taps+typed fields after sign-in; seeded share starts allow-editing so view-only selection is a real change). UI labels to verify on device.
- Cleartext http://10.0.2.2: usesCleartextTraffic=true + networkSecurityConfig in manifest source-checked at stable-3.34.1 and stable-3.35.0 (staging-B). PASS.
- x86_64: universal official F-Droid APKs (30340190 / 30350090); verify x86_64 native libs + signer match at download, fresh-install each run if signers differ. SHA pending.
- Cap: Nextcloud Files app — existing dataset has Nextcloud Deck (separate app) only; staging-B nextcloud-17846 is REJECT-fit, not a keep. This is 1st Files keep; within max 3/app.
- Deterministic: seeded limit 5, count 2 (two public-link downloads at seed), remaining 3 before task; re-seed count between runs.
- NOT reproduced. Screening only: no download/emulator/Docker run.

## App steps (first screen after sign-in)
1. Open folder `Projects`
2. Open folder `2026`
3. Open folder `Clients`
4. Open overflow menu of `harbour-brief.pdf`
5. Tap Share
6. Tap edit on existing public link share
7. Tap label field
8. Clear it and type `Harbour client copy v2`
9. Enable expiration date
10. Tap expiry date field
11. Pick expiry 2027-01-15
12. Toggle "hide download" on
13. Select view-only permission
14. Tap save/next to apply  <-- BUG STEP: buggy app also re-sends download limit 5 (total), server resets count to 0, remaining becomes 5; fixed app sends 3 (remaining), remaining stays 3. Do not touch download-limit field.

## Website steps (same task, roughly same order)
Same folders/file, Sharing panel, edit same link share: label `Harbour client copy v2`, expiry 2027-01-15, hide download on, view-only, save, leaving download limit untouched. Web preserves remaining downloads (reporter: "Server works the same").

## Saved data / API field RESOLVED as seed-capture procedure
Endpoint: GET /ocs/v2.php/apps/files_sharing/api/v1/shares?path=/Projects/2026/Clients/harbour-brief.pdf&format=json with header OCS-APIRequest: true (basic auth, env creds). Share objects carry label/expiration/hide_download/permissions and the download-limit state in share attributes (files_downloadlimit; setting a limit resets count — Nextcloud docs).
PROVE GATE at seed, before any run: capture the seeded share object verbatim, identify the exact limit/count (or remaining) field names in attributes, and record them in validation.md. Assert remaining = limit - count. If the shares API does not expose limit/count on server 32.0.2, pack DROPS — do not prove via UI display only, do not guess field names.
- Seeded: limit 5, count 2, remaining 3, label `Harbour client copy`, allow-editing, no expiry, hide-download off.
- Buggy: label/expiry/hide-download/view-only as set, but remaining downloads 5.
- Fixed: same settings, remaining downloads 3 (raw limit/count may become 3/0).
- Website: same settings, remaining downloads 3 (raw limit/count may stay 5/2 — check remaining, not raw fields).

## Neutral goal (no failure hint)
In Nextcloud, open Projects / 2026 / Clients and edit the existing public share link for harbour-brief.pdf. Change its label to "Harbour client copy v2", set it to expire on 2027-01-15, hide the download option, and make it view-only. Leave every other setting as it is, then save.

## Risks at prove time
- files_downloadlimit capability must be enabled or app hides limit field and bug cannot trigger; verify at seed.
- Public-link downloads at seed must increment count exactly twice; verify remaining=3 via API before each run, re-seed between buggy/fixed/website.
- Expiry date picker may need a confirm tap (+1 action); record actual count, do not pad elsewhere.

## Resolution G6 (2026-12-22, screening only, NOT PROVEN)
- Verdict: **READY (ready-to-prove)**. Substantive words ~55 (165 incl template), actions 14, port 9412.
- Fix linkage re-verified: PR #16059 'fix: update file download limit' merged 2025-12-09T11:13Z, merge 2ef418808b0f86b8fc37dd8ab091f036584cfae1, issue closed same time. Report versions blank ('/') — pairing remains stated inference: buggy 3.34.1 (last stable before 2025-12-01 report) -> fixed 3.35.0 (first stable after merge, 2026-01-19).
- Cleartext exact refs: AndroidManifest.xml at stable-3.34.1 and stable-3.35.0 both usesCleartextTraffic=true + networkSecurityConfig (raw read 2026-12-22).
- APK pair: official F-Droid universal 30340190/30350090; archive listing shows Nextcloud ABIs incl x86_64 for this era (35.1.0 listing arm64/armeabi/x86/x86_64; 3.35.0 universal) — still inspect native libs+signer at approved download, fresh-install each run.
- Docker: nextcloud:32.0.2-apache exact tag verified Docker Hub 2026-12-22 (contemporary inferred, report blank). Cap: Nextcloud Files 1/3 (Deck separate app).
- Prove gates (deterministic): files_downloadlimit capability enabled on NC32 seed, shares API exposes limit/count field names (record exact), seeded limit5/count2/remaining3 re-seeded+verified before every run; buggy edit resets remaining to 5, fixed+web keep 3. If OCS field/seed cannot be made deterministic, downgrade HOLD.
