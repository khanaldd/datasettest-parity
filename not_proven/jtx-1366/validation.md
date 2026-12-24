# Validation — NOT_PROVEN

- Case: jtx-1366
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51471146370
- Date (UTC): 2026-12-24T01:40:42.782343+00:00
- Counts: {"buggy_wrong": "0/3", "fixed_right": "3/3", "website_right": false, "second_route_after": {"DTSTART_kind": "date-only", "DUE_kind": "date-only"}}
- Claimed steps: 21
- Verified honest steps: 12 (band: not_proven)

## Step verification (locked journey actually executed)
Claimed 21 nominal. Verified 12 from run 51471146370 harness + evidence. Sign-in/setup, seeding, sync, readback, scroll excluded. Priority open/pick produced no evidence and is not counted; start/due picker creation steps from the claimed journey were not in the locked route (see below).
Bug did NOT reproduce in either shape tried: (a) run 51455995303 picker-created start/due stored as datetime T000000 in BOTH buggy and fixed arms; (b) run 51471146370 all-day seeded DTSTART;VALUE=DATE + DUE;VALUE=DATE, buggy stayed date-only 3/3 after due edit+save, fixed date-only 3/3, second route date-only. Website arm harness-failed (open-task click) — not verdict-driving, buggy-wrong 0/3 decisive: NOT PROVEN at these pins/shapes.
1. Open seed task
2. Tap Edit
3. Type title
4. Type description
5. Type category "parity" + Enter
6. Tap Save
7. Reopen task
8. Tap Edit
9. Open Due date picker
10. Tap day 20
11. Tap OK
12. Tap Save (bug step)


| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"DTSTART_kind": null, "DUE_kind": null} | {"DTSTART_kind": "date-only", "DUE_kind": "date-only"} |
| buggy-2 | {"DTSTART_kind": null, "DUE_kind": null} | {"DTSTART_kind": "date-only", "DUE_kind": "date-only"} |
| buggy-3 | {"DTSTART_kind": null, "DUE_kind": null} | {"DTSTART_kind": "date-only", "DUE_kind": "date-only"} |
| fixed-1 | {"DTSTART_kind": null, "DUE_kind": null} | {"DTSTART_kind": "date-only", "DUE_kind": "date-only"} |
| fixed-2 | {"DTSTART_kind": null, "DUE_kind": null} | {"DTSTART_kind": "date-only", "DUE_kind": "date-only"} |
| fixed-3 | {"DTSTART_kind": null, "DUE_kind": null} | {"DTSTART_kind": "date-only", "DUE_kind": "date-only"} |
| second-route | {"DTSTART_kind": null, "DUE_kind": null} | {"DTSTART_kind": "date-only", "DUE_kind": "date-only"} |

Evidence: verdict.json + evidence/screenshots/ in this folder; full artifact on run.
