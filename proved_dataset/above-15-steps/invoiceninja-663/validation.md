# Validation — PROVEN

- Case: invoiceninja-663
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51725399245
- Counts: buggy wrong 3/3 (payment_type_id=Cash id 2), fixed right 3/3 (empty), website right (empty), second route Cash (wrong)
- Verified steps: 18 floor (full-action incl. login: Self-Hosted, email, password, URL, Login, drawer, Expenses, FAB +, Vendor field, Parity Vendor, Category field, Parity Category, amount 75, Settings tab, Mark Paid on, Payment Type, Cash, Mark Paid off, Save; welcome CLOSE excluded from floor)
- Buggy APK 5.0.160 sha256 ebd6f7d7823af77b29971c62299dd4d4104d8ca207a15d212cbbc69ec9ba566e; fixed 5.0.168 sha256 22d2c77350321c49c36e6b6a084918e09c4a34235bab05ba4b5c93ff80adb9a3

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"payment_type_kind": null} | {"payment_type_kind": "Cash"} |
| buggy-2 | {"payment_type_kind": null} | {"payment_type_kind": "Cash"} |
| buggy-3 | {"payment_type_kind": null} | {"payment_type_kind": "Cash"} |
| fixed-1 | {"payment_type_kind": null} | {"payment_type_kind": "empty"} |
| fixed-2 | {"payment_type_kind": null} | {"payment_type_kind": "empty"} |
| fixed-3 | {"payment_type_kind": null} | {"payment_type_kind": "empty"} |
| second-route | {"payment_type_kind": null} | {"payment_type_kind": "Cash"} |
| website | {"payment_type_kind": null} | {"payment_type_kind": "empty"} |

Evidence: verdict.json + evidence/screenshots in this folder; full UI dumps in workflow artifact.
