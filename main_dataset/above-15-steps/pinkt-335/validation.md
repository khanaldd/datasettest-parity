# Validation — PROVEN

- Case: pinkt-335
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51341277842
- Date (UTC): 2026-12-23T13:49:21.834653+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"unread": true, "present": true}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"unread": null, "present": false} | {"unread": true, "present": true} |
| buggy-2 | {"unread": null, "present": false} | {"unread": true, "present": true} |
| buggy-3 | {"unread": null, "present": false} | {"unread": true, "present": true} |
| fixed-1 | {"unread": null, "present": false} | {"unread": false, "present": true} |
| fixed-2 | {"unread": null, "present": false} | {"unread": false, "present": true} |
| fixed-3 | {"unread": null, "present": false} | {"unread": false, "present": true} |
| second-route | {"unread": null, "present": false} | {"unread": true, "present": true} |
| website | {"unread": null, "present": false} | {"unread": false, "present": true} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.

## Step verification (2026-12-23, priority pack-count check)
- Pack steps: 15; verified honest steps: 10
- Band/folder: 15-or-below-steps/ (unchanged)
- Source: locked journey actually executed in proving run https://github.com/khanaldd/datasettest-parity/actions/runs/51341277842 (buggy-1 tap log; owncloud full goal from fixed-1 since buggy stops at bug step), harness prove script + bug.md. Post-sign-in only; sign-in/setup/seeding/readback/scroll/repeats/optional excluded; typed field = 1 action. No re-prove run.
- Enumeration:
  1. Tap add bookmark (FAB)
  2. Type URL https://example.com/parity-pinkt-335
  3. Type title "Parity Pinkt 335"
  4. Type description "Read later removal check"
  5. Type tag "parity" + Enter
  6. Type tag "readlater" + Enter
  7. Toggle Read later on
  8. Tap Save
  9. Long-press "Parity Pinkt 335" in list
  10. Tap "Remove from Read Later" (BUG STEP)
- Note: Pack 15 counted tap-field + type separately for URL/title/description/tags; a typed field (tag + Enter confirm) is one action. Exactly 10, not below 10.
