# Validation — NOT_PROVEN

- Case: vicu-99
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51475489422
- Date (UTC): 2026-12-24T01:27:51.152921+00:00
- Counts: {"buggy_wrong": "0/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true}}
- Claimed honest steps: 14
- Verified honest steps (locked journey actually executed, post-sign-in; sign-in/setup/seeding/readback/scroll/repeats/optional excluded): 14
- NOT PROVEN: buggy APK saved RIGHT data 3/3 (reminder_at_due true), fixed right 3/3, website right, second route right. Bug not reproduced on calendar-grid (51468129488), typed-edit (51472363626), or same-session routes.
## Verified journey enumeration
1. Tap New task
2. Type title "Parity Vicu 99"
3. Tap When
4. Tap Tomorrow
5. Tap 9:00 AM
6. Tap Remind
7. Tap At due time
8. Tap Save task
9. Reopen task row
10. Tap due chip
11. Tap Pick a date...
12. Tap Date and time field and hand-type new date/time (+2 days, 10:30 AM)
13. Tap Done
14. Tap Save
Buggy APK gave RIGHT value (reminder_at_due true) on calendar-grid, typed-edit, and same-session routes; bug not reproduced.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |
| buggy-2 | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |
| buggy-3 | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |
| fixed-1 | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |
| fixed-2 | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |
| fixed-3 | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |
| second-route | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |
| website | {"title": "Parity Vicu 99", "due_offset_days": null, "due_time": null, "reminder_at_due": false} | {"title": "Parity Vicu 99", "due_offset_days": 2, "due_time": "10:30", "reminder_at_due": true} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
