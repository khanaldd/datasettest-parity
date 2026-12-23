# Validation — PROVEN

- Case: transdroid-618
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51375615422
- Date (UTC): 2026-12-23T16:35:19.928371+00:00
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"name": "fedcba9876543210fedcba9876543210fedcba98"}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"name": null} | {"name": "ParityMagnetName618"} |
| buggy-2 | {"name": null} | {"name": "ParityMagnetName618"} |
| buggy-3 | {"name": null} | {"name": "ParityMagnetName618"} |
| fixed-1 | {"name": null} | {"name": "Parity Magnet Name 618"} |
| fixed-2 | {"name": null} | {"name": "Parity Magnet Name 618"} |
| fixed-3 | {"name": null} | {"name": "Parity Magnet Name 618"} |
| second-route | {"name": null} | {"name": "fedcba9876543210fedcba9876543210fedcba98"} |
| website | {"name": null} | {"name": "Parity Magnet Name 618"} |

Evidence: verdict.json in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
