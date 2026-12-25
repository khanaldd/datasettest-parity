# Validation — PROVEN

- Case: jtx-1815
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51463596037
- Date (UTC): 2026-12-24T00:48:53.765085+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"CREATED": "reset to move/sync time"}}
- Claimed steps: 15
- Verified honest steps: 15 (band: 15-or-below-steps)

## Step verification (locked journey actually executed)
Claimed 15. Verified 15 from run 51463596037 harness + evidence (same locked journey as 51442883309 app arms). Sign-in/setup, sync, readback excluded; reopen tap before move-edit was a no-op (detail already open) and is not counted.
1. Open seed task
2. Tap Edit
3. Type title "Parity moved task 1815"
4. Type description
5. Open Due date picker
6. Tap day 15
7. Tap OK
8. Open Priority
9. Select High priority
10. Type category "parity" + Enter
11. Tap Save (edits)
12. Tap Edit (move)
13. Open collection dropdown
14. Pick parity-dst collection
15. Tap Save (move; bug step)


| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"CREATED": null} | {"CREATED": "reset to move/sync time"} |
| buggy-2 | {"CREATED": null} | {"CREATED": "reset to move/sync time"} |
| buggy-3 | {"CREATED": null} | {"CREATED": "reset to move/sync time"} |
| fixed-1 | {"CREATED": null} | {"CREATED": "2020-01-01T00:00:00Z"} |
| fixed-2 | {"CREATED": null} | {"CREATED": "2020-01-01T00:00:00Z"} |
| fixed-3 | {"CREATED": null} | {"CREATED": "2020-01-01T00:00:00Z"} |
| second-route | {"CREATED": null} | {"CREATED": "reset to move/sync time"} |
| website | {"CREATED": null} | {"CREATED": "2020-01-01T00:00:00Z"} |

Evidence: verdict.json + evidence/screenshots/ in this folder; full artifact on run.
