# Validation — PROVEN

- Case: owncloud-4222
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51378911394
- Date (UTC): 2026-12-23T16:47:45.177653+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| buggy-2 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| buggy-3 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| fixed-1 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |
| fixed-2 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |
| fixed-3 | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |
| second-route | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} |
| website | {"copy_present": false, "copy_path": "Archive 4222/parity-notes-copy"} | {"copy_present": true, "copy_path": "Archive 4222/parity-notes-copy"} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.

## Step verification (2026-12-23, priority pack-count check)
- Pack steps: 14; verified honest steps: 18
- Band/folder: above-15-steps/ (moved from 15-or-below-steps/)
- Source: locked journey actually executed in proving run https://github.com/khanaldd/datasettest-parity/actions/runs/51378911394 (buggy-1 tap log; owncloud full goal from fixed-1 since buggy stops at bug step), harness prove script + bug.md. Post-sign-in only; sign-in/setup/seeding/readback/scroll/repeats/optional excluded; typed field = 1 action. No re-prove run.
- Enumeration:
  1. Tap folder "Parity Files 4222"
  2. Long-press file "parity-notes"
  3. Tap overflow (More)
  4. Tap Copy
  5. Tap destination folder "Parity Files 4222" (same folder)
  6. Tap Copy here (BUG STEP: buggy copy rejected)
  7. Tap KEEP BOTH on conflict dialog
  8. Long-press copy "parity-notes (1)"
  9. Tap overflow (More)
  10. Tap Rename
  11. Type new name "parity-notes-copy"
  12. Tap OK
  13. Long-press "parity-notes-copy"
  14. Tap overflow (More)
  15. Tap Move
  16. Tap destination parent "Parity Files 4222"
  17. Tap subfolder "Archive 4222"
  18. Tap Move here
- Note: Full goal journey from fixed-1 arm (buggy arm stops at the copy bug step, as designed). Pack 14 omitted the rename/move overflow taps, the KEEP BOTH conflict tap, and the move destination-parent tap, all executed in the locked run. Harness refresh/open-copy/back sync workaround excluded. BAND CHANGE: 18 > 15, moved 15-or-below-steps/ -> above-15-steps/.
