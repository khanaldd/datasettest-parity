# Validation — PROVEN

- Case: moememos-399
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51279531639
- Date (UTC): 2026-12-23T08:11:14.947058+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"total": 2, "unlinked": 1}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"total": 0, "unlinked": 0} | {"total": 2, "unlinked": 1} |
| buggy-2 | {"total": 0, "unlinked": 0} | {"total": 2, "unlinked": 1} |
| buggy-3 | {"total": 0, "unlinked": 0} | {"total": 2, "unlinked": 1} |
| fixed-1 | {"total": 0, "unlinked": 0} | {"total": 1, "unlinked": 0} |
| fixed-2 | {"total": 0, "unlinked": 0} | {"total": 1, "unlinked": 0} |
| fixed-3 | {"total": 0, "unlinked": 0} | {"total": 1, "unlinked": 0} |
| second-route | {"total": 0, "unlinked": 0} | {"total": 2, "unlinked": 1} |
| website | {"total": 0, "unlinked": 0} | {"total": 1, "unlinked": 0} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.

## Step verification (2026-12-23, priority pack-count check)
- Pack steps: 14; verified honest steps: 6 — BELOW 10 FLAG
- Band/folder: 15-or-below-steps/ (unchanged)
- Source: locked journey actually executed in proving run https://github.com/khanaldd/datasettest-parity/actions/runs/51279531639 (buggy-1 tap log; owncloud full goal from fixed-1 since buggy stops at bug step), harness prove script + bug.md. Post-sign-in only; sign-in/setup/seeding/readback/scroll/repeats/optional excluded; typed field = 1 action. No re-prove run.
- Enumeration:
  1. Tap Compose
  2. Type memo text
  3. Tap Add Image (attach)
  4. Pick seeded parity-image.png in picker
  5. Back (exits editor, Save Changes dialog)
  6. Tap Save in dialog (BUG STEP: duplicate upload on save)
- Note: BELOW 10 FLAG. Pack 14 included sign-in, sync/confirm, visibility set, second text line, picker confirm, open-memo/back verification; none of those executed in the locked run (visibility was already private by default, picker returned straight to editor, Post tap missed and Save dialog was tapped). Honest executed count 6.
