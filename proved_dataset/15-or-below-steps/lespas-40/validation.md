# Validation — PROVEN

- Case: lespas-40
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51771562928
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"photo_A_present": true, "photo_B_present": false}}
- Verified steps: 12 agent actions incl. login (ranked accounting: core journey + standard login, repeat scrolls/readbacks stripped).
- Journey: log in, long-press ParityTrip (photo A) -> Hide, new visible ParityTrip (photo B, harness-seeded), More options -> Unhide, select hidden ParityTrip, UNHIDE. Buggy row enabled and overwrites visible album (B lost); fixed row disabled. Website: show hidden files, right-click .ParityTrip -> Rename to ParityTrip, conflict preserves both.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"photo_A_present": true, "photo_B_present": false} | {"photo_A_present": true, "photo_B_present": false} |
| buggy-2 | {"photo_A_present": true, "photo_B_present": false} | {"photo_A_present": true, "photo_B_present": false} |
| buggy-3 | {"photo_A_present": true, "photo_B_present": false} | {"photo_A_present": true, "photo_B_present": false} |
| fixed-1 | {"photo_A_present": true, "photo_B_present": false} | {"photo_A_present": true, "photo_B_present": true} |
| fixed-2 | {"photo_A_present": true, "photo_B_present": false} | {"photo_A_present": true, "photo_B_present": true} |
| fixed-3 | {"photo_A_present": true, "photo_B_present": false} | {"photo_A_present": true, "photo_B_present": true} |
| second-route | {"photo_A_present": true, "photo_B_present": false} | {"photo_A_present": true, "photo_B_present": false} |
| website | {"photo_A_present": true, "photo_B_present": true} | {"photo_A_present": true, "photo_B_present": true} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
