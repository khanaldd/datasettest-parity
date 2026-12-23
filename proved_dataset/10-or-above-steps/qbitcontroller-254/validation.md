# Validation — PROVEN

- Case: qbitcontroller-254 (16 honest post-sign-in actions, above-15-steps)
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51415056531
- Date (UTC): 2026-12-23
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"layout": null, "present": true}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"layout": null, "present": false} | {"layout": null, "present": true} |
| buggy-2 | {"layout": null, "present": false} | {"layout": null, "present": true} |
| buggy-3 | {"layout": null, "present": false} | {"layout": null, "present": true} |
| fixed-1 | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |
| fixed-2 | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |
| fixed-3 | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |
| second-route | {"layout": null, "present": false} | {"layout": null, "present": true} |
| website | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |

Buggy APK saves RSS rule with torrentContentLayout null (wrong); fixed APK and
qBittorrent WebUI save NoSubfolder (right); second route on buggy APK also wrong.
Evidence: verdict.json in this folder; screenshots in evidence/screenshots/;
full screenshots/UI dumps in the workflow artifact linked from the run.

## Step verification (2026-12-23, priority pack-count check)
- Pack steps: 16; verified honest steps: 14
- Band/folder: 15-or-below-steps/ (moved from above-15-steps/)
- Source: locked journey actually executed in proving run https://github.com/khanaldd/datasettest-parity/actions/runs/51415056531 (buggy-1 tap log; owncloud full goal from fixed-1 since buggy stops at bug step), harness prove script + bug.md. Post-sign-in only; sign-in/setup/seeding/readback/scroll/repeats/optional excluded; typed field = 1 action. No re-prove run.
- Enumeration:
  1. Tap RSS tab
  2. Tap RSS Downloader (rules) icon
  3. Tap Create Rule (+)
  4. Type rule name "parity-rule"
  5. Tap OK (create)
  6. Tap Enabled on
  7. Type Must contain "parity-release"
  8. Type Must not contain "sample"
  9. Tap Category dropdown
  10. Tap "parity-cat"
  11. Tap Torrent Content Layout dropdown
  12. Tap "Don't create subfolder" (BUG STEP)
  13. Tap seeded feed ParityFeed checkbox
  14. Tap Save Rule
- Note: Pack 16 counted tap-field + type separately for Must contain / Must not contain; a typed field is one action. Scroll to layout/feed excluded. BAND CHANGE: 14 <= 15, moved above-15-steps/ -> 15-or-below-steps/.
