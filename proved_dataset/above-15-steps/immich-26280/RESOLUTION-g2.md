# Resolution g2 — immich-26280: READY-TO-PROVE (not proven)

Verdict: **READY** (ready to attempt proof; no APK downloaded, no Docker/emulator run)

## Blockers resolved / gates
- **v3 app + v2 server compat: RESOLVED in principle.** Immich docs: "The mobile app is typically compatible with the current and prior major version... we recommend upgrading all mobile clients before upgrading the server" — https://docs.immich.app/install/upgrading/ . So fixed app v3.0.0 against server v2.7.5 is the supported upgrade order, not an unsupported mix. "Typically" is retained as a prove gate: if v3.0.0 refuses the v2.7.5 server at sign-in, drop the pack, do not upgrade the server mid-case (that would change the buggy route).
- **Fix in v3.0.0: VERIFIED.** v3.0.0 release notes list "fix(mobile): keep timezone when editing asset date time" PR #28978: https://immich.app/blog/v3.0.0-release and https://github.com/immich-app/immich/pull/28978 . Buggy v2.7.5 (last v2) cannot contain it; no v2 backport (docs: "We do not backport patches").
- **Cleartext at exact tags: PARTIALLY RESOLVED, prove gate.** Pack source checks: usesCleartextTraffic=true at v2.7.5 and at v3.4.0 (bracketing v3.0.0). Exact v3.0.0 manifest was not re-fetched in this pass (browser rate-limited); verify manifest/network config of the exact v3.0.0 APK at download, before any run. If cleartext is off at v3.0.0, verdict reverts to HOLD. APK assets (x86_64, sizes from prior HEAD in apk-*.txt): https://github.com/immich-app/immich/releases/download/v2.7.5/app-x86_64-release.apk and https://github.com/immich-app/immich/releases/download/v3.0.0/app-x86_64-release.apk . Signer/SHA-256 at download.
- **TZ seed: RESOLVED as specification.** Reporter: Messenger-saved (timezone-less) asset shifts; locally taken assets with timezone edit correctly; web edit of same asset succeeds: https://github.com/immich-app/immich/issues/26280 . Seed MUST be one JPEG, EXIF DateTimeOriginal 2026-03-14 19:49, NO OffsetTimeOriginal/timezone, in album "Harbour Trip"; record before-state exifInfo.timeZone/localDateTime via GET /api/assets/{id}. Do not seed a UTC-stamped or offset-stamped asset. Pin emulator timezone and record it; goal timezone UTC+06:00 is distinct from device/server zones.
- **Docker: exact tag retained.** ghcr.io/immich-app/immich-server:v2.7.5 (contemporary last-v2, not reported v2.5.6 — stated in bug.md), valkey/postgres digest-pinned in docker/compose.yml. ML omitted with IMMICH_MACHINE_LEARNING_URL=false is a prove gate (add immich-machine-learning:v2.7.5 only if server will not start/seed without it, and record the change).

## Criteria recount
- Verbatim report: yes, in bug-report.txt (secrets in reporter's compose dump redacted); substantive ~110 words (below 150 preference, but clear and specific; short-clear precedent in READY pool).
- App fix: PR #28978 in v3.0.0, above.
- Wrong saved data: buggy mobile edit stores UTC/shifted local time; fixed stores +06:00 at 2026-03-14 19:49 (check.json).
- Website correct: reporter explicitly confirmed web edit succeeds on same asset.
- Actions: **12 post-sign-in** (Albums, album, photo, info, edit date/time, date field, set date, time field, set time, timezone dropdown, choose +06:00, Update). Exactly 12; any picker confirm only adds.
- Deterministic: yes if tz-less seed + pinned zones; repeat fresh seed per route.
- APK pair: v2.7.5 -> v3.0.0 x86_64 assets above; cleartext gate above.
- Docker: v2.7.5 exact, above.
- Cap: Immich 1/3 in this pool; duplicate B/B2 copies count once.
