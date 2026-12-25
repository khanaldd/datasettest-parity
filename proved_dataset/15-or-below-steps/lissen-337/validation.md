# Validation — ROUTE-DEPENDENT

- Case: lissen-337
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51736144458
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"finished": true, "at_start": false}}
- Verified steps (incl. login, honest stripped repeats): 8-10
- Note: ROUTE-DEPENDENT run 51736144458: buggy wrong 3/3 (finished=false at_start) via Play+Next-track x11 to final track end; fixed right 3/3; website right (51734961644 + full); second route direct Chapter 12 tap right, so route-dependent not proven. Raw journey incl login/setup + 11 next taps; honest stripped-repeat count 8-10.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"finished": false, "at_start": true} | {"finished": false, "at_start": true} |
| buggy-2 | {"finished": false, "at_start": true} | {"finished": false, "at_start": true} |
| buggy-3 | {"finished": false, "at_start": true} | {"finished": false, "at_start": true} |
| fixed-1 | {"finished": false, "at_start": true} | {"finished": true, "at_start": false} |
| fixed-2 | {"finished": false, "at_start": true} | {"finished": true, "at_start": false} |
| fixed-3 | {"finished": false, "at_start": true} | {"finished": true, "at_start": false} |
| second-route | {"finished": false, "at_start": true} | {"finished": true, "at_start": false} |
| website | {"finished": false, "at_start": true} | {"finished": true, "at_start": false} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
