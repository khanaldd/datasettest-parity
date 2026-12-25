# Validation — NOT_PROVEN

- Case: kore-362
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51737883743
- Counts: {"buggy_wrong": "0/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"playlist": []}}
- Verified steps (incl. login, honest stripped repeats): 9-11
- Note: NOT_PROVEN under pack definition run 51737883743: buggy playlist [] empty 3/3 (Add to playlist route) and second-route Play also [], fixed [Parity Song E] 3/3, website [Parity Song E] right. Pack wrong was random/other songs != [selected]; empty is deterministic wrong-vs-right but not the pack wrong value, so not counted proven without a ruling. Website early 51736191245 right.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"playlist": []} | {"playlist": []} |
| buggy-2 | {"playlist": []} | {"playlist": []} |
| buggy-3 | {"playlist": []} | {"playlist": []} |
| fixed-1 | {"playlist": []} | {"playlist": ["Parity Song E"]} |
| fixed-2 | {"playlist": []} | {"playlist": ["Parity Song E"]} |
| fixed-3 | {"playlist": []} | {"playlist": ["Parity Song E"]} |
| second-route | {"playlist": []} | {"playlist": []} |
| website | {"playlist": []} | {"playlist": ["Parity Song E"]} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
