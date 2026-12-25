# Validation — PROVEN

- Case: tasks-1407
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51759910610
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"copied_subtasks_RELATED_TO": "absent"}}
- Verified steps: 22 full-agent actions incl. login/server setup (see case.json note; band above-15-steps).
- Pair: buggy 12.7.1 -> fixed 13.0.1.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "absent"} |
| buggy-2 | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "absent"} |
| buggy-3 | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "absent"} |
| fixed-1 | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "copied parent UID"} |
| fixed-2 | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "copied parent UID"} |
| fixed-3 | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "copied parent UID"} |
| second-route | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "absent"} |
| website | {"copied_subtasks_RELATED_TO": "missing"} | {"copied_subtasks_RELATED_TO": "copied parent UID"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in workflow artifact.
