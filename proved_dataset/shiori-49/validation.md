# Validation — PROVEN

- Case: shiori-49
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51343132155
- Date (UTC): 2026-12-23T14:02:40.845437+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"hasArchive": false, "present": true}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| buggy-2 | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| buggy-3 | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| fixed-1 | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |
| fixed-2 | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |
| fixed-3 | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |
| second-route | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| website | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
