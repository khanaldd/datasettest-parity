# Validation — paperless-mobile-596

Verdict: **NOT PROVEN** (bug did not reproduce on buggy APK under report conditions).

Full locked run: https://github.com/khanaldd/datasettest-parity/actions/runs/51447762792

Conditions replicated: Paperless Mobile 4.0.1 (buggy) / 4.3.5 (fixed),
Paperless-ngx server with `PAPERLESS_TIME_ZONE: Australia/Perth`, server UI
date format ISO8601, emulator timezone Australia/Perth, app locale en-AU
(verified `Locales for de.astubenbord.paperless_mobile for user 0 are [en-AU]`),
document already dated 2026-03-26, edit sets created date to 2026-03-26.
Wrong would be `{"created":"2026-03-25"}`; right is `{"created":"2026-03-26"}`.

| arm | before | after | result |
|---|---|---|---|
| buggy-1 | 2026-03-26 | 2026-03-26 | right (not wrong) |
| buggy-2 | 2026-03-26 | 2026-03-26 | right (not wrong) |
| buggy-3 | 2026-03-26 | 2026-03-26 | right (not wrong) |
| fixed-1 | 2026-03-26 | 2026-03-26 | right |
| fixed-2 | 2026-03-26 | 2026-03-26 | right |
| fixed-3 | 2026-03-26 | 2026-03-26 | right |
| second-route (buggy, typed date segments) | 2026-03-26 | 2026-03-26 | right |
| website | 2026-03-26 | 2026-03-26 | right |

Buggy wrong 0/3, fixed right 3/3, website right, second route right.
Earlier explores also saved right via typed segments (seed Mar 20, buggy 3/3
in run 51435880879) and calendar picker (51441707319, 51443686533, 51445827643).

## Step verification

Claimed honest steps: 14. Verified executed: **13** (band 15-or-below if it
had proven; published to not_proven). Claimed count included search-field
tap + typing, which the locked journey does not execute (document visible
in Documents list).

Locked primary journey enumeration (post-sign-in):
1. Tap Documents tab
2. Tap document row
3. Tap Edit
4. Tap title field
5. Type new title
6. Tap Correspondent
7. Choose Harbour Cranes Ltd
8. Tap Document Type
9. Choose Invoice
10. Tap calendar icon
11. Tap day 26
12. Tap OK
13. Tap Save changes

Second route (typed segments) is 12 actions. No padding; sign-in/setup/
seeding/readback excluded.
