# Validation — PROVEN

- Case: nextcloud-talk-5420
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51762453320
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"mention_present": false}}
- Verified steps: 21 agent actions incl. login (type server, Test server connection, Log in, type username, type password, Log in, Grant access, New conversation, Create a new conversation, type name, Add participants, pick bob, Done, Create conversation, tap message input, type @, pick mention, backspace, space, type body, send).
- Buggy 22.0.2 stored plain 'bob please check the timetable' with messageParameters [] 3/3; fixed 22.0.3 and website stored '{mention-user1} please check the timetable' with mention-id bob; second route (1-to-1 with bob) also plain/wrong.
- Pair correction: pack pair 25.0.1->25.1.0 was wrong (both already contain SPAN_EXCLUSIVE_EXCLUSIVE; full run 51721760976 buggy kept mention 3/3). Fix PR #5446 backported to 22.0.3; 22.0.2 is last buggy (SPAN_INCLUSIVE_INCLUSIVE), 22.0.3 first fixed. Cleartext true at both tags. Server Nextcloud 32.0.0 + spreed.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"mention_present": false} | {"mention_present": false} |
| buggy-2 | {"mention_present": false} | {"mention_present": false} |
| buggy-3 | {"mention_present": false} | {"mention_present": false} |
| fixed-1 | {"mention_present": false} | {"mention_present": true} |
| fixed-2 | {"mention_present": false} | {"mention_present": true} |
| fixed-3 | {"mention_present": false} | {"mention_present": true} |
| second-route | {"mention_present": false} | {"mention_present": false} |
| website | {"mention_present": false} | {"mention_present": true} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
