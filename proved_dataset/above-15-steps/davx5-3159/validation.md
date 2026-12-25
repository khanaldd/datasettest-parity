# Validation — PROVEN

- Case: davx5-3159
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51775893989
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"DTSTART_wall": "2027-01-19T19:00", "DTEND_wall": "2027-01-20T08:00"}}
- Verified steps: 31 agent actions incl. login.
PROVEN run 51775893989: buggy DAVx5 4.5.22-ose wrong 3/3 (entered 2027-01-19 18:00-19:00 America/Costa_Rica in Etar, server .ics DTSTART/DTEND wall 19:00/20:00), fixed 4.5.23-ose right 3/3 (18:00/19:00), NC Calendar website right, second route (end time set before start, buggy) wrong start 19:00. Website kill-check passed earlier 51770346888.
- Steps enumeration (31): DAVx5 Next x5, Add account, Continue, tap+type server URL, tap+type username, tap+type password, Login, Finish, enable Personal collection, Synchronize now (17); Etar New event, tap+type title, tap start date, next month, pick day 19, OK, tap start time, keyboard-input toggle, tap+type 1800, OK, Save/Done, DAVx5 Synchronize now (14). Excluded harness seed/API readback.
- Server NC 31.0.8-apache + Calendar, port 13159, cleartext http://10.0.2.2:13159/remote.php/dav. Companion editor Etar 1.0.50 (reporter verified Etar/Fossify same result). Report date 2026-12-19 past at prove time, moved to 2027-01-19 (UTC-6 year-round).
- APKs buggy 17,946,162 B, fixed 18,248,610 B, companion Etar 7,694,329 B; apk/ in main_dataset + 10-or-above-steps via publish-apks workflow.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T19:00", "DTEND_wall": "2027-01-19T20:00"} |
| buggy-2 | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T19:00", "DTEND_wall": "2027-01-19T20:00"} |
| buggy-3 | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T19:00", "DTEND_wall": "2027-01-19T20:00"} |
| fixed-1 | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T18:00", "DTEND_wall": "2027-01-19T19:00"} |
| fixed-2 | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T18:00", "DTEND_wall": "2027-01-19T19:00"} |
| fixed-3 | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T18:00", "DTEND_wall": "2027-01-19T19:00"} |
| second-route | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T19:00", "DTEND_wall": "2027-01-20T08:00"} |
| website | {"DTSTART_wall": null, "DTEND_wall": null} | {"DTSTART_wall": "2027-01-19T18:00", "DTEND_wall": "2027-01-19T19:00"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
