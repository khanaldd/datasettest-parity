# Validation — waterfly-795

Status: **NOT YET RUN**. Screening only: no APK downloaded, no Docker/emulator started, no PC access.

## To run later (coordinator/validator)
1. Verify official x86_64 assets exist for Waterfly v1.2.1 and v1.3.0 on GitHub releases; record SHA256 in apk-before.txt / apk-after.txt. Confirm usesCleartextTraffic in both APK manifests.
2. Compose pinned to fireflyiii/core:version-6.7.3 (audit); confirm tag still pulls, generate APP_KEY (32 chars) in environment only, start stack on 127.0.0.1:9402.
3. Seed per docker/seed.md; record exact API payloads that worked and app default-account setting path.
4. Run journey in bug.md three times (before APK, after APK, website), fresh form each time, anti-workaround rule enforced. Capture screenshots at budget-picker step.
5. Run check.json API assertion after each run; save raw JSON responses (redact token) alongside this file.
6. Pass = before-APK transaction saved with null budget, website + after-APK saved with "Parity Monthly Food", all other asserted fields equal.
7. If before-APK blocks saving, or budget field works with seeded config, mark case REJECTED with evidence and update LEDGER.md.

## Unknowns carried into validation
- Exact app default source account setting and login method (PAT vs OAuth) over plain http.
- Whether budget limit is required for budget to appear in app/website pickers.
- Exact Firefly API field names/payloads for budget limits and transaction search syntax.
- Whether APP_URL host checking interferes with 10.0.2.2 emulator access.
