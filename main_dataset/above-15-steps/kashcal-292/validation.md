# Validation — PROVEN

- Case: kashcal-292
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51435904119
- Date (UTC): 2026-12-23T22:17:08.313640+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"SUMMARY": "Room 1 (in cal2)"}}
- Claimed steps: 13-14
- Verified honest steps: 11 (band: 15-or-below-steps)

**TIER DEMOTION FLAG: verified steps <12 — below tier A floor.**

## Step verification (locked journey actually executed)
Claimed 13-14. Verified 11 from run 51435904119 harness + evidence dumps; claimed note open/type/edit-note steps are NOT in the locked harness and were not executed, so not counted. Title re-typed by harness counted once. Sign-in/setup, scroll, sync/refresh, readback excluded.
**TIER DEMOTION FLAG: verified 11 < 12 tier-A floor.**
1. Tap Create event
2. Type title "Room 1"
3. Tap Calendar selector (create)
4. Pick calendar parity292-cal1
5. Tap Save (create)
6. Open event "Room 1"
7. Tap Edit
8. Tap Calendar selector (move)
9. Pick calendar parity292-cal2
10. Retitle to "Room 2" (typed field)
11. Tap Save (BUG STEP: buggy drops retitle in move save)


| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"SUMMARY": null} | {"SUMMARY": "Room 1 (in cal2)"} |
| buggy-2 | {"SUMMARY": null} | {"SUMMARY": "Room 1 (in cal2)"} |
| buggy-3 | {"SUMMARY": null} | {"SUMMARY": "Room 1 (in cal2)"} |
| fixed-1 | {"SUMMARY": null} | {"SUMMARY": "Room 2 (in cal2)"} |
| fixed-2 | {"SUMMARY": null} | {"SUMMARY": "Room 2 (in cal2)"} |
| fixed-3 | {"SUMMARY": null} | {"SUMMARY": "Room 2 (in cal2)"} |
| second-route | {"SUMMARY": null} | {"SUMMARY": "Room 1 (in cal2)"} |
| website | {"SUMMARY": null} | {"SUMMARY": "Room 2 (in cal2)"} |

Evidence: verdict.json + evidence/screenshots/ in this folder; full artifact on run.
