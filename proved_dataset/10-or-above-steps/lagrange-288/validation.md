# Validation — ROUTE-DEPENDENT

- Case: lagrange-288
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51471787056
- Date (UTC): 2026-12-24T01:17:52.178504+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"progress_bucket": ">50", "asset_track": 4}}
- Claimed honest steps: 14
- Verified honest steps (locked journey actually executed, post-sign-in; sign-in/setup/seeding/readback/scroll/repeats/optional excluded): 8
- ROUTE-DEPENDENT: natural playback route wrong on buggy 3/3; chapter-jump second route right on buggy. Website right in full run and standalone website run 51462710376 (unknown -> >50/track4). Seed reset is best-effort (before values carry over between arms); verdict from after values + fixed-1 transition <=30/track1 -> >50/track4.
## Verified journey enumeration
1. Tap Library/Books
2. Tap Parity Test Book
3. Tap Play
4. Tap Skip forward 30 seconds
5. Tap Skip forward 30 seconds (after crossing into track 2)
6. Tap Skip forward 30 seconds (after crossing into track 3)
7. Tap Skip forward 30 seconds (after crossing into track 4)
8. Tap Pause (progress sync point)
Locked main route is natural playback across track boundaries (chapter-jump route gave right on buggy in explore, so it is the second route). Verified 8 < 12: claimed tier A demoted to tier B (flagged, not counted tier A).

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"progress_bucket": "unknown", "asset_track": null} | {"progress_bucket": "<=30", "asset_track": 1} |
| buggy-2 | {"progress_bucket": "<=30", "asset_track": 1} | {"progress_bucket": "<=30", "asset_track": 1} |
| buggy-3 | {"progress_bucket": "<=30", "asset_track": 1} | {"progress_bucket": "<=30", "asset_track": 1} |
| fixed-1 | {"progress_bucket": "<=30", "asset_track": 1} | {"progress_bucket": ">50", "asset_track": 4} |
| fixed-2 | {"progress_bucket": ">50", "asset_track": 4} | {"progress_bucket": ">50", "asset_track": 4} |
| fixed-3 | {"progress_bucket": ">50", "asset_track": 4} | {"progress_bucket": ">50", "asset_track": 4} |
| second-route | {"progress_bucket": ">50", "asset_track": 4} | {"progress_bucket": ">50", "asset_track": 4} |
| website | {"progress_bucket": ">50", "asset_track": 4} | {"progress_bucket": ">50", "asset_track": 4} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
