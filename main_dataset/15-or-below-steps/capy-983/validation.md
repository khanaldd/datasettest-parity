# Validation — PROVEN

- Case: capy-983
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51444142418
- Date (UTC): 2026-12-23T22:20:55.189011+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"unread": ["Parity B", "Parity C"]}}
- Claimed honest steps: 12
- Verified honest steps (locked journey actually executed, post-sign-in; sign-in/setup/seeding/readback/scroll/repeats/optional excluded): 10
- Tier: claimed A, verified 10 steps -> DEMOTED to tier B (flagged, not counted tier A).
## Verified journey enumeration
1. Open navigation drawer
2. Tap Parity category
3. Tap article Parity A
4. Swipe left to B
5. Swipe left to C
6. Swipe right back to B (re-view)
7. Swipe left to C (re-view)
8. Swipe left to D
9. Back to feed list
10. Pull-down refresh/sync
NAV MISS recorded in log: no Parity Feed row and no Unread filter in drawer; claimed feed+Unread navigation did not occur. Verified 10 < 12: tier A claim demoted to tier B.
Second route: same locked route repeated on buggy APK (script second flag does not change route); result wrong again.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": ["Parity B", "Parity C"]} |
| buggy-2 | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": ["Parity B", "Parity C"]} |
| buggy-3 | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": ["Parity B", "Parity C"]} |
| fixed-1 | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": []} |
| fixed-2 | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": []} |
| fixed-3 | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": []} |
| second-route | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": ["Parity B", "Parity C"]} |
| website | {"unread": ["Parity A", "Parity B", "Parity C", "Parity D"]} | {"unread": []} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
