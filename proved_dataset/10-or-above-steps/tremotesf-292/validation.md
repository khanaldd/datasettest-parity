# Validation — PROVEN

- Case: tremotesf-292
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51267232257
- Date (UTC): 2026-12-23T06:55:20.251817+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"down": 111, "up": 60, "enabled": true}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"down": 50, "up": 60, "enabled": true} | {"down": 222, "up": 60, "enabled": true} |
| buggy-2 | {"down": 50, "up": 60, "enabled": true} | {"down": 222, "up": 60, "enabled": true} |
| buggy-3 | {"down": 50, "up": 60, "enabled": true} | {"down": 222, "up": 60, "enabled": true} |
| fixed-1 | {"down": 50, "up": 60, "enabled": true} | {"down": 111, "up": 222, "enabled": true} |
| fixed-2 | {"down": 50, "up": 60, "enabled": true} | {"down": 111, "up": 222, "enabled": true} |
| fixed-3 | {"down": 50, "up": 60, "enabled": true} | {"down": 111, "up": 222, "enabled": true} |
| second-route | {"down": 50, "up": 60, "enabled": true} | {"down": 111, "up": 60, "enabled": true} |
| website | {"down": 50, "up": 60, "enabled": true} | {"down": 111, "up": 222, "enabled": true} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
