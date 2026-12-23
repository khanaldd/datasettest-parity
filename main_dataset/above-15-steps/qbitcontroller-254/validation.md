# Validation — PROVEN

- Case: qbitcontroller-254 (16 honest post-sign-in actions, above-15-steps)
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51415056531
- Date (UTC): 2026-12-23
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"layout": null, "present": true}}

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"layout": null, "present": false} | {"layout": null, "present": true} |
| buggy-2 | {"layout": null, "present": false} | {"layout": null, "present": true} |
| buggy-3 | {"layout": null, "present": false} | {"layout": null, "present": true} |
| fixed-1 | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |
| fixed-2 | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |
| fixed-3 | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |
| second-route | {"layout": null, "present": false} | {"layout": null, "present": true} |
| website | {"layout": null, "present": false} | {"layout": "NoSubfolder", "present": true} |

Buggy APK saves RSS rule with torrentContentLayout null (wrong); fixed APK and
qBittorrent WebUI save NoSubfolder (right); second route on buggy APK also wrong.
Evidence: verdict.json in this folder; screenshots in evidence/screenshots/;
full screenshots/UI dumps in the workflow artifact linked from the run.
