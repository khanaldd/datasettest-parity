# Validation — PROVEN

- Case: kashcal-363
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51435929805
- Date (UTC): 2026-12-23T22:15:38.501163+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"CATEGORIES": "absent on duplicate"}}
- Claimed steps: 14
- Verified honest steps: 12 (band: 15-or-below-steps)

## Step verification (locked journey actually executed)
Claimed 14 (floor 12). Verified 12 from run 51435929805 buggy-1 tap log + evidence dumps; date-open/date-pick taps in harness did NOT execute (no date-picker dumps, try_tap labels missed) so original/copy date changes are NOT counted. Title re-typed by harness (title2) counted once. Sign-in/setup, scroll, sync/refresh, readback excluded.
1. Tap Create event
2. Type title "Parity tagged 363"
3. Type location "Harbour office"
4. Tap New tag
5. Type tag "paritytag" + Enter
6. Tap Calendar selector
7. Pick calendar parity363
8. Tap Save (original)
9. Open event "Parity tagged 363"
10. Tap More options
11. Tap Duplicate (BUG STEP: copy saved without CATEGORIES on buggy)
12. Tap Save (copy)


| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"CATEGORIES": null} | {"CATEGORIES": "absent on duplicate"} |
| buggy-2 | {"CATEGORIES": null} | {"CATEGORIES": "absent on duplicate"} |
| buggy-3 | {"CATEGORIES": null} | {"CATEGORIES": "absent on duplicate"} |
| fixed-1 | {"CATEGORIES": null} | {"CATEGORIES": "original tag on duplicate"} |
| fixed-2 | {"CATEGORIES": null} | {"CATEGORIES": "original tag on duplicate"} |
| fixed-3 | {"CATEGORIES": null} | {"CATEGORIES": "original tag on duplicate"} |
| second-route | {"CATEGORIES": null} | {"CATEGORIES": "absent on duplicate"} |
| website | {"CATEGORIES": null} | {"CATEGORIES": "original tag on duplicate"} |

Evidence: verdict.json + evidence/screenshots/ in this folder; full artifact on run.
