# Validation — PROVEN

- Case: wger-990
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51800894283
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"rir": 0}}
- Verified steps: 11 agent actions incl. login (ranked accounting: core journey + standard login, repeat scrolls/readbacks stripped).
- Journey (11 verified): tap Use custom server, type server, type username, type password, tap Log in, tap Go to detail page, tap Day 1, tap Start, tap next-arrow, tap past-log tile (copy previous), tap Save. Harness seed/relaunch/refresh retries are not agent steps and are not counted.
- Root-cause harness fixes: nginx proxy Host $http_host (pagination next URL dropped :12702, sync died before routine fetch); seed after login + relaunch.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"rir": null, "log_count": 1} | {"rir": 0} |
| buggy-2 | {"rir": null, "log_count": 1} | {"rir": 0} |
| buggy-3 | {"rir": null, "log_count": 1} | {"rir": 0} |
| fixed-1 | {"rir": null, "log_count": 1} | {"rir": null} |
| fixed-2 | {"rir": null, "log_count": 1} | {"rir": null} |
| fixed-3 | {"rir": null, "log_count": 1} | {"rir": null} |
| second-route | {"rir": null, "log_count": 1} | {"rir": 0} |
| website | {"rir": null, "log_count": 1} | {"rir": null} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
