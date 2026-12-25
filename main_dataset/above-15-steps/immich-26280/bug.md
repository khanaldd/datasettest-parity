# immich-26280 — changing timezone in mobile shifts time, stores UTC
> Status update (AV5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.

- Report: https://github.com/immich-app/immich/issues/26280 (hasmar04, 2026-02-17)
- Report words: 989 total body (audit B16: reporter's db/redis password values in the compose dump redacted in bug-report.txt — verbatim except those secrets), but inflated by a long TrueNAS compose dump; substantive bug text ~110 words. Flagged: below 150-word preference on substance.
- Reported: server/mobile v2.5.6, Samsung S25 Android 16. Web edit works, mobile shifts time.
- Fix: PR #28978 "fix(mobile): keep timezone when editing asset date time", merged 2026-06-11, merge 9cb94343d1f751df5d76b5d6270a42ee0edfe720, fixes #23491 and #26280. Root cause: picker offset run through DateTime.parse -> UTC, server derived timeZone=UTC. First fixed release v3.0.0 (2026-07-01/02).
- Pairing: buggy app v2.7.5 (last v2, 2026-04-13) + fixed app v3.0.0, both against server v2.7.5. Immich docs: mobile app compatible with current and prior major, so v3 app + v2 server is the supported upgrade order. Server v2.7.5 is contemporary-with-fix, not the reported v2.5.6 — stated.
- Actions: 12 (medium). Deterministic.
- Cleartext: manifest usesCleartextTraffic=true at v2.7.5 and v3.4.0 (checked raw); re-verify v3.0.0 tag. B23: seed asset must be timezone-less (see seed.md); API fields exifInfo.timeZone + localDateTime confirmed in current Immich API usage, exact v2.7.5 response still recorded at prove time.

## App steps (from first screen after sign-in)
1. Tap Albums
2. Open album `Harbour Trip`
3. Open the seeded photo
4. Tap the info/details button
5. Tap edit date/time  <-- BUG STEP on save: buggy app converts chosen offset to UTC
6. Tap the date field
7. Type/set 2026-03-14
8. Tap the time field
9. Type/set 19:49
10. Open the timezone dropdown
11. Choose UTC+06:00
12. Tap Update

## Website steps
Open same album/photo, info panel, edit date/time, set same date, time and +06:00 timezone, save. Web stores offset correctly (per report and fix PR).

## Saved data (API: GET /api/assets/{id}, exifInfo)
- Buggy: timeZone=UTC (or +00:00), localDateTime shifted by 6 hours.
- Fixed: timeZone +06:00, local time 2026-03-14 19:49.
- Website: same as fixed. Exact field names to confirm against v2.7.5 API at proof time.

## Neutral goal
"In Immich, open the Harbour Trip album and the photo of the harbour at dusk. Set its date and time to 14 March 2026 at 19:49 in timezone UTC+06:00, then save."

## Resolution g2 (2026-12-22)
See RESOLUTION-g2.md for verdict and evidence. Screening only; NOT PROVEN, nothing downloaded/run.
