# Validation — NOT_PROVEN

- Case: lissen-296
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51741288097
- Counts: {"buggy_wrong": "3/3", "fixed_right": "0/3", "website_right": true, "second_route_after": {"latest_episode_isFinished": false}}
- Verified steps (incl. login, honest stripped repeats): 7-9
- Note: NOT_PROVEN run 51741288097: buggy latest_episode_isFinished=false 3/3, fixed also false 0/3 right, second-route false, website right true (51738303274 + full). App has no mark-finished menu; play-to-end route does not distinguish buggy/fixed. Not counted proven.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": false} |
| buggy-2 | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": false} |
| buggy-3 | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": false} |
| fixed-1 | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": false} |
| fixed-2 | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": false} |
| fixed-3 | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": false} |
| second-route | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": false} |
| website | {"latest_episode_isFinished": false} | {"latest_episode_isFinished": true} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
