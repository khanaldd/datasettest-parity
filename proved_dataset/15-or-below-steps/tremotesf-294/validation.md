# Validation — PROVEN

- Case: tremotesf-294
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51316967447
- Date (UTC): 2026-12-23T11:30:27.735851+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"status": 3}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 3} |
| buggy-2 | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 3} |
| buggy-3 | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 3} |
| fixed-1 | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 4} |
| fixed-2 | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 4} |
| fixed-3 | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 4} |
| second-route | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 3} |
| website | {"parity-active_status": 4, "parity-queued_status": 0} | {"status": 4} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
