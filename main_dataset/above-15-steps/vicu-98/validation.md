# Validation — PROVEN

- Case: vicu-98
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51456807332
- Date (UTC): 2026-12-23T23:28:33.781596+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": null}}
- Claimed honest steps: 13
- Verified honest steps (locked journey actually executed, post-sign-in; sign-in/setup/seeding/readback/scroll/repeats/optional excluded): 16
- Tier A verified 16 steps (above-15 band).
## Verified journey enumeration
1. New task
2. Type title "Parity Vicu 98"
3. When
4. Tomorrow
5. Other time…
6. Clock hour 1
7. Clock minute 0
8. PM
9. OK
10. Add (first save; Show all details tap excluded as optional)
11. Reopen task row
12. Due chip
13. Pick a date…
14. Hand-type "Tomorrow, <Mon D>, 1:05 p.m."
15. Done
16. Save/Add
Second route: same locked route repeated on buggy APK; result wrong again (due_time null).

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": null} |
| buggy-2 | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": null} |
| buggy-3 | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": null} |
| fixed-1 | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": "13:05"} |
| fixed-2 | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": "13:05"} |
| fixed-3 | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": "13:05"} |
| second-route | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": null} |
| website | {"title": "Parity Vicu 98", "due_offset_days": null, "due_time": null} | {"title": "Parity Vicu 98", "due_offset_days": 1, "due_time": "13:05"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
