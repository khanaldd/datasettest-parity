# Validation — PROVEN

- Case: paperless-mobile-596
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51739620063
- Explore (buggy, server TZ UTC): https://github.com/khanaldd/datasettest-parity/actions/runs/51734560899 before created=2026-03-26 after created=2026-03-25
- Prior NOT_PROVEN full: https://github.com/khanaldd/datasettest-parity/actions/runs/51447762792 buggy 0/3 wrong — harness flaw: server PAPERLESS_TIME_ZONE=Australia/Perth masked buggy toUtc() serialization (PR #550). CONTINUE-8B rerun: server TZ UTC (default), emulator Australia/Perth + en-AU, ui_settings date_format iso-8601, doc seeded created=2026-03-26 edited to 03/26/2026 via calendar picker (second route: typed segments).
- Buggy v4.0.1 saves created=2026-03-25 (previous day), fixed v4.3.5 and website save 2026-03-26.
- Full-agent steps: 18 floor (login included: type server, Test connection, Continue, type username, type password, Login, Documents tab, tap document, Edit, type title, Correspondent, pick Harbour Cranes Ltd, Document type, pick Invoice, date-picker icon, tap day 26, OK, Save)
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"created": "2026-03-25"}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"created": "2026-03-26"} | {"created": "2026-03-25"} |
| buggy-2 | {"created": "2026-03-26"} | {"created": "2026-03-25"} |
| buggy-3 | {"created": "2026-03-26"} | {"created": "2026-03-25"} |
| fixed-1 | {"created": "2026-03-26"} | {"created": "2026-03-26"} |
| fixed-2 | {"created": "2026-03-26"} | {"created": "2026-03-26"} |
| fixed-3 | {"created": "2026-03-26"} | {"created": "2026-03-26"} |
| second-route | {"created": "2026-03-26"} | {"created": "2026-03-25"} |
| website | {"created": "2026-03-26"} | {"created": "2026-03-26"} |

Evidence: verdict.json + evidence/ in this folder; full screenshots/UI dumps in the workflow artifact linked from the run.
