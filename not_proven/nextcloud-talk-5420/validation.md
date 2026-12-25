# Validation — NOT_PROVEN

- Case: nextcloud-talk-5420
- Full run: https://github.com/khanaldd/datasettest-parity/actions/runs/51721760976
- Website arm (harness-fixed rerun): https://github.com/khanaldd/datasettest-parity/actions/runs/51736392644
- Date (UTC): 2026-12-25
- Counts: buggy_wrong 0/3, fixed_right 3/3, website_right True, second_route mention_present True

Buggy 25.0.1 kept the @bob mention in all 3 group-route arms and the
1-to-1 second route: server stored
`{mention-user1} please check the timetable` with
messageParameters mention-user1 id=bob. EditText trace each arm:
`@` -> ` bob ` -> backspace -> ` bob` -> ` bob please check the timetable`.
Fixed 25.1.0 and Talk web stored the same right data. The reported
mention-drop does not reproduce on the pinned buggy APK, so NOT_PROVEN.
Not counted as proved; no proved/main/10-or-above folders.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"mention_present": false} | {"mention_present": true} |
| buggy-2 | {"mention_present": false} | {"mention_present": true} |
| buggy-3 | {"mention_present": false} | {"mention_present": true} |
| fixed-1 | {"mention_present": false} | {"mention_present": true} |
| fixed-2 | {"mention_present": false} | {"mention_present": true} |
| fixed-3 | {"mention_present": false} | {"mention_present": true} |
| second-route | {"mention_present": false} | {"mention_present": true} |
| website | {"mention_present": false} | {"mention_present": true} |

Evidence: verdict.json and evidence/screenshots/ in this folder; full
screenshots/UI dumps in the workflow artifacts linked from the runs.
