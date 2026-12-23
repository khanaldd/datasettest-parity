# Validation — PROVEN

- Case: paperless-mobile-120
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51369677153
- Date (UTC): 2026-12-23T16:11:07.648556+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"title": "29"}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"title": null} | {"title": "29"} |
| buggy-2 | {"title": null} | {"title": "29"} |
| buggy-3 | {"title": null} | {"title": "29"} |
| fixed-1 | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |
| fixed-2 | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |
| fixed-3 | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |
| second-route | {"title": null} | {"title": "29"} |
| website | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
