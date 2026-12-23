# paperless-mobile-120 — sharing a PDF with a dot in its name truncates the saved title
- Status: READY-B (tier B, ~10 actions). Screening only, NOT reproduced, NOT proven.
- Issue: https://github.com/astubenbord/paperless-mobile/issues/120 opened 2023-02-23, closed 2023-02-24; 175 words verbatim. App 2.0.6+23, Paperless-ngx 1.12.2 reported.
- Bug: sharing 'Kassenbon_2023-02-23_05.29.pdf' to Paperless Mobile pre-fills title '29' and filename '29.pdf' (filepath splitting on first dot); saving stores the truncated title on the server.
- Fix: PR #126 'fix: Fix filepath splitting' merged 2023-02-24, in release v2.0.8 (2023-02-24; v2.0.7 same day does NOT contain it — release notes read 2026-12-22). App-only fix.
- Pair: buggy v2.0.6 -> fixed v2.0.8, official GitHub assets app-x86_64-release.apk both (56,704,886 B / 57,016,859 B, metadata read, not downloaded).
- Cleartext: no usesCleartextTraffic/networkSecurityConfig in manifest at either tag; pubspec both tags dio ^5.0.0 + http, no cronet/native adapter => dart:io sockets, Android cleartext policy not enforced (same basis as merged paperless-303/596). http://10.0.2.2:12908 expected, confirm at prove.
- Server: paperlessngx/paperless-ngx:1.12.2 (reported; Docker Hub tag returned 200 on 2026-12-22) + postgres/redis pins at seed.
- Cap: Paperless 303 READY + 596 READY + this = 3/3.
- Visible-fault caveat: truncated title is visible in the upload form before saving; agent may self-correct — record at prove (cf. talk-5420 caveat). Share-intent route from Files app is required; in-app picker route may not trigger it (gate).

## App steps (post-sign-in; PDF seeded in device Downloads)
1. Open Files app, Downloads folder
2. Long-press 'Kassenbon_2023-02-23_05.29.pdf'
3. Tap Share
4. Choose Paperless Mobile  <-- BUG STEP: title pre-filled '29'
5. Tap correspondent field
6. Choose seeded correspondent
7. Tap document type field
8. Choose seeded type
9. Tap tag field and choose seeded tag
10. Tap Upload/Save

Action count: 10 honest post-sign-in (incl. share-sheet steps). Tier B.

## Website steps
Paperless-ngx web: upload same PDF file, set same correspondent/type/tag, save. Title derived from full filename.

## Saved data (API GET /api/documents/{id}/)
- Buggy: title = '29' (original filename 29.pdf)
- Fixed + website: title = 'Kassenbon_2023-02-23_05.29' (full filename stem)

## Neutral goal
"Upload the receipt PDF 'Kassenbon_2023-02-23_05.29.pdf' from Downloads to Paperless with the seeded correspondent, document type and tag."


## S1
READY-B per ../RESOLUTION-S1.md; prove gates remain as listed. NOT PROVEN.
