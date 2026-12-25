# Validation - NOT_PROVEN

- Case: nextcloud-deck-354
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51788260748
- Date (UTC): 2026-12-25T13:58:02.610286+00:00
- Verified steps (incl login, one agent action = one step): 27
- Counts: {"buggy_wrong": "3/3", "fixed_right": "0/3", "website_right": true, "second_route_after": {"duedate_time": null}}
- Note: NOT_PROVEN run 51788260748: buggy Deck Android 0.5.2 duedate_time=null 3/3, next APK 0.6.0 also null 0/3 right, website (Deck web detail update path) right 09:30, second route (Stack B, time before date) null. Website kill-check passed 51785280862. Root cause is server-side: nextcloud/deck#1430 fixed by PR #1648 in Deck server 1.0.0; no app fix exists, so on pre-fix Deck server 0.8.3/NC17 both APKs lose duedate on card creation. Steps incl login ~27 (Files SSO login/grant, Deck choose account/OK/Allow, FAB, title, due date next-month/day/OK, due time 09:30/OK, Save).

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"duedate_time": null} | {"duedate_time": null} |
| buggy-2 | {"duedate_time": null} | {"duedate_time": null} |
| buggy-3 | {"duedate_time": null} | {"duedate_time": null} |
| fixed-1 | {"duedate_time": null} | {"duedate_time": null} |
| fixed-2 | {"duedate_time": null} | {"duedate_time": null} |
| fixed-3 | {"duedate_time": null} | {"duedate_time": null} |
| second-route | {"duedate_time": null} | {"duedate_time": null} |
| website | {"duedate_time": null} | {"duedate_time": "09:30"} |

Evidence: verdict.json + evidence/ screenshots in this folder; full UI dumps in workflow artifact.
