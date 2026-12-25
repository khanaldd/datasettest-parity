# immich-26280 — validation

Status: **PROVEN** (buggy wrong 3/3, fixed right 3/3, website right, second route wrong)

Full locked run: https://github.com/khanaldd/datasettest-parity/actions/runs/51511923505

| arm | before | after |
|---|---|---|
| buggy-1 | UTC-shifted | UTC-shifted (raw UTC+0, local 13:49) |
| buggy-2 | UTC-shifted | UTC-shifted |
| buggy-3 | UTC-shifted | UTC-shifted |
| fixed-1 | UTC-shifted | +06:00, local 2026-03-14T19:49 |
| fixed-2 | UTC-shifted | +06:00, local 2026-03-14T19:49 |
| fixed-3 | UTC-shifted | +06:00, local 2026-03-14T19:49 |
| second-route (buggy) | UTC-shifted | UTC-shifted (raw UTC+0, local 13:49) |
| website | UTC-shifted | +06:00, local 2026-03-14T19:49 (raw UTC+6) |

Bug: changing timezone to Asia/Dhaka in mobile (v2.7.5) shifts the
stored time to UTC (local 13:49 instead of 19:49); fixed v3.0.0 and
website store +06:00 with local 19:49 retained.

## Step verification

Claimed: 12. Verified: **11** (15-or-below band; below tier-A floor
of 12 — tier demotion flagged).

Locked journey actually executed (post-sign-in, honest actions;
sign-in/setup/seeding/readback/scroll excluded):

1. Tap Albums tab
2. Tap Harbour Trip album
3. Tap photo thumbnail
4. Tap overflow menu
5. Tap Info menu item
6. Tap date/GMT button in info sheet
7. Tap Timezone field
8. Tap timezone search field
9. Type "Dhaka"
10. Choose "Asia/Dhaka (+06:00)" suggestion
11. Tap Update

Claimed count included separate date and time field edits; the
dialog already shows the correct date/time (14-03-2026 07:49 PM),
only the timezone changes, so those edits are not executed.
