# Validation — PROVEN

- Case: shiori-49
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51343132155
- Date (UTC): 2026-12-23T14:02:40.845437+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"hasArchive": false, "present": true}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| buggy-2 | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| buggy-3 | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| fixed-1 | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |
| fixed-2 | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |
| fixed-3 | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |
| second-route | {"hasArchive": null, "present": false} | {"hasArchive": false, "present": true} |
| website | {"hasArchive": null, "present": false} | {"hasArchive": true, "present": true} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.

## Step verification (2026-12-23, priority pack-count check)
- Pack steps: 11; verified honest steps: 10
- Band/folder: 15-or-below-steps/ (unchanged)
- Source: locked journey actually executed in proving run https://github.com/khanaldd/datasettest-parity/actions/runs/51343132155 (buggy-1 tap log; owncloud full goal from fixed-1 since buggy stops at bug step), harness prove script + bug.md. Post-sign-in only; sign-in/setup/seeding/readback/scroll/repeats/optional excluded; typed field = 1 action. No re-prove run.
- Enumeration:
  1. Tap Add manually icon
  2. Tap "Add manually" in chooser
  3. Type URL https://example.com/
  4. Toggle Create Ebook on
  5. Toggle Make bookmark publicly available on
  6. Type tag "parity"
  7. Tap Add (tag)
  8. Type tag "reading"
  9. Tap Add (tag)
  10. Tap Save (BUG STEP: archive serialized as createArchive)
- Note: Pack floor 11 counted tap-URL-field and tap-tag-field separately from typing; a typed field is one action, and the executed chooser tap adds one back. Create-archive default was seeded in app settings during setup (excluded; fixed-arm editor checkbox arrived pre-checked, no tap). Exactly 10, not below 10.
