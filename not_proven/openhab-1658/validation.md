# Validation — NOT_PROVEN

- Case: openhab-1658
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51320350728
- Date (UTC): 2026-12-23T17:50:15.362895+00:00
- Counts: {"buggy_wrong": "0/3", "fixed_right": "3/3", "website_right": false, "second_route_after": {"hue": 120, "saturation": 100}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"hue": 120, "saturation": 100} | {"hue": 120, "saturation": 100} |
| buggy-2 | {"hue": 120, "saturation": 100} | {"hue": 120, "saturation": 100} |
| buggy-3 | {"hue": 120, "saturation": 100} | {"hue": 120, "saturation": 100} |
| fixed-1 | {"hue": 120, "saturation": 100} | {"hue": 120, "saturation": 100} |
| fixed-2 | {"hue": 120, "saturation": 100} | {"hue": 120, "saturation": 100} |
| fixed-3 | {"hue": 120, "saturation": 100} | {"hue": 120, "saturation": 100} |
| second-route | {"hue": 120, "saturation": 100} | {"hue": 120, "saturation": 100} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
