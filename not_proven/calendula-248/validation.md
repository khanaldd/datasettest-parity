# Validation - NOT_PROVEN

- Case: calendula-248
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51785573951
- Date (UTC): 2026-12-25T14:44:48.853993+00:00
- Verified steps (incl login, one agent action = one step): 37
- Counts: {"buggy_wrong": "3/3", "fixed_right": "0/3", "website_right": true, "second_route_after": {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"}}
- Note: NOT_PROVEN full run 51785573951: buggy Calendula 2.19.3 wrong 3/3 (deleted Jan 11 occurrence reappears at 11:00 after series re-time), fixed 2.19.4 also wrong 0/3 right (same resurrection), website NC Calendar right (Jan 11 absent, rest 11:00), second route (edit from Jan 18) wrong. Website kill-check passed 51770091668. Follow-up explore-fixed variants also wrong: TZID=Etc/UTC seed 51795036861, no intermediate DAVx5 sync 51797395300, Europe/Berlin TZID+device tz 51799686942 (server EXDATE;TZID=Europe/Berlin:20270111T100000 not moved to 11:00). So 2.19.4 fix does not carry EXDATE in this DAVx5/provider synced path. Steps incl login 37 (DAVx5 setup/login/sync 17, Calendula onboarding 6, delete occurrence+sync 5, series re-time+save scope+sync 9).

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |
| buggy-2 | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |
| buggy-3 | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |
| fixed-1 | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |
| fixed-2 | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |
| fixed-3 | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |
| second-route | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-11 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |
| website | {"occurrences": "2027-01-04 10:00,2027-01-11 10:00,2027-01-18 10:00,2027-01-25 10:00,2027-02-01 10:00,2027-02-08 10:00"} | {"occurrences": "2027-01-04 11:00,2027-01-18 11:00,2027-01-25 11:00,2027-02-01 11:00,2027-02-08 11:00"} |

Evidence: verdict.json + evidence/ screenshots in this folder; full UI dumps in workflow artifact.
