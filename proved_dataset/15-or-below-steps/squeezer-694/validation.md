# Validation — PROVEN

- Case: squeezer-694
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51330356415
- Date (UTC): 2026-12-23T12:41:23.409285+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"alarm_time_s": 540}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"alarm_time_s": null} | {"alarm_time_s": 540} |
| buggy-2 | {"alarm_time_s": null} | {"alarm_time_s": 540} |
| buggy-3 | {"alarm_time_s": null} | {"alarm_time_s": 540} |
| fixed-1 | {"alarm_time_s": null} | {"alarm_time_s": 32400} |
| fixed-2 | {"alarm_time_s": null} | {"alarm_time_s": 32400} |
| fixed-3 | {"alarm_time_s": null} | {"alarm_time_s": 32400} |
| second-route | {"alarm_time_s": null} | {"alarm_time_s": 540} |
| website | {"alarm_time_s": null} | {"alarm_time_s": 32400} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
