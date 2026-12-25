# Validation — PROVEN

- Case: paperless-mobile-120
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51369677153
- Date (UTC): 2026-12-23T16:11:07.648556+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"title": "29"}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"title": null} | {"title": "29"} |
| buggy-2 | {"title": null} | {"title": "29"} |
| buggy-3 | {"title": null} | {"title": "29"} |
| fixed-1 | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |
| fixed-2 | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |
| fixed-3 | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |
| second-route | {"title": null} | {"title": "29"} |
| website | {"title": null} | {"title": "Kassenbon_2023-02-23_05.29"} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.

## Step verification (2026-12-23, priority pack-count check)
- Pack steps: 10; verified honest steps: 8 — BELOW 10 FLAG
- Band/folder: 15-or-below-steps/ (unchanged)
- Source: locked journey actually executed in proving run https://github.com/khanaldd/datasettest-parity/actions/runs/51369677153 (buggy-1 tap log; owncloud full goal from fixed-1 since buggy stops at bug step), harness prove script + bug.md. Post-sign-in only; sign-in/setup/seeding/readback/scroll/repeats/optional excluded; typed field = 1 action. No re-prove run.
- Enumeration:
  1. Choose Paperless Mobile in share sheet
  2. Tap Just once
  3. Tap Scanner tab (share landed on Documents, no upload form)
  4. Tap "Upload a document from this device"
  5. Tap Show roots in file picker
  6. Tap Downloads
  7. Pick Kassenbon_2023-02-23_05.29.pdf (BUG STEP: title pre-filled "29")
  8. Tap Upload
- Note: BELOW 10 FLAG. Pack 10 counted Files/long-press/Share entry plus correspondent + document type + tag selection; the locked run entered via share intent (adb) and the correspondent/document-type/tag pickers all MISSED in the log (picker miss), so those fields were not set and are not counted. Honest executed count 8 including the scanner/roots/Downloads recovery navigation.
