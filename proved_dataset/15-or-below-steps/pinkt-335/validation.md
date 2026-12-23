# Validation — PROVEN

- Case: pinkt-335
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51341277842
- Date (UTC): 2026-12-23T13:49:21.834653+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"unread": true, "present": true}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"unread": null, "present": false} | {"unread": true, "present": true} |
| buggy-2 | {"unread": null, "present": false} | {"unread": true, "present": true} |
| buggy-3 | {"unread": null, "present": false} | {"unread": true, "present": true} |
| fixed-1 | {"unread": null, "present": false} | {"unread": false, "present": true} |
| fixed-2 | {"unread": null, "present": false} | {"unread": false, "present": true} |
| fixed-3 | {"unread": null, "present": false} | {"unread": false, "present": true} |
| second-route | {"unread": null, "present": false} | {"unread": true, "present": true} |
| website | {"unread": null, "present": false} | {"unread": false, "present": true} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
