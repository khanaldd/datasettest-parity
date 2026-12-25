# Validation — PROVEN

- Case: vikunja-app-29
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51775022591
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"title": "Parity Vikunja 29", "description_has_text": true}}
- Verified steps: 30 agent actions incl. login: 1 type server URL, 2 tap Continue, 3 tap Connect (http dialog), 4 tap Continue to sign-in, 5 type username, 6 type password, 7 tap Login, 8 tap Not now (notifications), 9 tap Projects tab, 10 tap Parity Project, 11 tap New task, 12 type title, 13 tap Add, 14 open task row, 15 tap Edit, 16 tap Description, 17 tap editor, 18 tap Bulleted list, 19 type list item, 20 tap Save (description), 21 tap Save (task), 22 Back, 23 reopen task, 24 tap Description, 25 tap list text, 26 long-tap list text, 27 tap Select all, 28 tap on-screen keyboard delete, 29 tap Save (description), 30 tap Save (task). Excluded: Chrome first-run dismissal, crash-report No thanks, harness seed/API verification.
- Server check `GET /api/v1/tasks/{id}` description: mid (after create+save, all arms) `<ul><li><p>Parity list item </p></li></ul><p></p>`; buggy after select-all+delete+save text kept with extra `<p></p>` appended (description_has_text=true, wrong 3/3); fixed description empty (false, right 3/3); website `<p></p>` (right).
- Second route: buggy APK, Ctrl+A select-all instead of long-tap Select all, same keyboard delete — also wrong (text kept).
- APKs: buggy vikunja-app-1.0.0-beta.2-x86_64.apk 48,258,475 B; fixed vikunja-app-1.0.0-beta.3-x86_64.apk 48,852,395 B; package io.vikunja.app. apk/before.apk + apk/after.apk in main_dataset and 10-or-above-steps copies via publish-apks workflow.
- Server: vikunja/vikunja:2.9.1, port 13041, PUBLICURL http://10.0.2.2:13041/ (website harness maps 10.0.2.2 to runner localhost).
- Earlier full runs 51763678729/51765536004/51767340940: app arms already buggy 3/3 wrong + fixed 3/3 right in 51767340940; website arm failed on networkidle/PUBLICURL harness issues, fixed and standalone-right in 51774243705 before this locked full run.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": true} |
| buggy-2 | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": true} |
| buggy-3 | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": true} |
| fixed-1 | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": false} |
| fixed-2 | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": false} |
| fixed-3 | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": false} |
| second-route | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": true} |
| website | {"title": "Parity Vikunja 29", "description_has_text": false} | {"title": "Parity Vikunja 29", "description_has_text": false} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
