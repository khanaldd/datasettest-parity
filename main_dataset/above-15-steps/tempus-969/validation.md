# Validation — PROVEN

- Case: tempus-969
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51368606682
- Date (UTC): 2026-12-23T16:07:01.734564+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"public": false, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"public": true, "tracks": ["Parity Track 1"]} | {"public": false, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |
| buggy-2 | {"public": true, "tracks": ["Parity Track 1"]} | {"public": false, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |
| buggy-3 | {"public": true, "tracks": ["Parity Track 1"]} | {"public": false, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |
| fixed-1 | {"public": true, "tracks": ["Parity Track 1"]} | {"public": true, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |
| fixed-2 | {"public": true, "tracks": ["Parity Track 1"]} | {"public": true, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |
| fixed-3 | {"public": true, "tracks": ["Parity Track 1"]} | {"public": true, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |
| second-route | {"public": true, "tracks": ["Parity Track 1"]} | {"public": false, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |
| website | {"public": true, "tracks": ["Parity Track 1"]} | {"public": true, "tracks": ["Parity Track 1", "Parity Track 2", "Parity Track 3"]} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
