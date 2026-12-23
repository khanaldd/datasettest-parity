# Validation — PROVEN

- Case: owncloud-4222
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51378911394
- Date (UTC): 2026-12-23T16:47:45.177653+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| buggy-2 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| buggy-3 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| fixed-1 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |
| fixed-2 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |
| fixed-3 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |
| second-route | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| website | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
