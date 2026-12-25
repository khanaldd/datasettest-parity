# Validation — PROVEN

- Case: koharia-72
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51821772051
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"completed": true, "page": 6}}
- Verified steps (incl. login, honest stripped repeats): 11
- Note: PROVEN run 51821772051: buggy 0.3.0 mark-unread leaves Komga readProgress completed=true page=6 wrong 3/3; fixed 0.4.1 clears false/0 right 3/3; Komga website clears right; second route Select-all selection variant (History empty; reader/series menus have no Mark unread) also wrong completed/6. Verified 11 agent actions incl login: Add server, type server name, Add, type server address, type username, type password, Save, Get started, tap Parity Series, long-press Parity Book, Mark as unread (field tap+type = one typing action; onboarding Next/folder excluded). Signer match both APKs. Website early run 51813665410 also right.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"completed": true, "page": 6} | {"completed": true, "page": 6} |
| buggy-2 | {"completed": true, "page": 6} | {"completed": true, "page": 6} |
| buggy-3 | {"completed": true, "page": 6} | {"completed": true, "page": 6} |
| fixed-1 | {"completed": true, "page": 6} | {"completed": false, "page": 0} |
| fixed-2 | {"completed": true, "page": 6} | {"completed": false, "page": 0} |
| fixed-3 | {"completed": true, "page": 6} | {"completed": false, "page": 0} |
| second-route | {"completed": true, "page": 6} | {"completed": true, "page": 6} |
| website | {"completed": true, "page": 6} | {"completed": false, "page": 0} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
