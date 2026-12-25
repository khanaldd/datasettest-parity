# Validation — PROVEN

- Case: linkwarden-1621
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51724324443
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"A_count": 2, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"}}
- Verified steps: 27 agent actions incl. login on the buggy journey (8 login/server, 4 first Chrome share of B, 4 second share, 11 organise B); fixed journey 25 (no second share needed). Field tap+type counted as one typing action; 29 if counted separately. Above-15 either way.
- Route: log in, share A from Chrome (previously saved; task's original intent), Home, `am kill` (background process death, task kept), share B from Chrome — buggy creates duplicate A (A_count=2, B absent), second share creates proper B; organise B name/collection/tag/description. Fixed: first share saves B, A_count=1. Second route: system share sheet instead of Chrome menu, also A_count=2.
- Explore determinism: main route reproduced in explores 51716758056, 51719200222, 51721935421; fixed right in 51719233093; website right in 51718237240 and in full run.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 2, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |
| buggy-2 | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 2, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |
| buggy-3 | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 2, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |
| fixed-1 | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 1, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |
| fixed-2 | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 1, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |
| fixed-3 | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 1, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |
| second-route | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 2, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |
| website | {"A_count": 1, "B_count": 0, "B_name": null, "B_collection": null, "B_tags": null, "B_description": null} | {"A_count": 1, "B_count": 1, "B_name": "Parity Linkwarden 1621", "B_collection": "Reading Parity", "B_tags": ["Nature"], "B_description": "Share target check"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.

APK storage: before/after APKs are 127.35 MB each, over GitHub's 100 MB per-file limit, so apk/ holds 64 MiB parts (before.apk.part1/part2, after.apk.part1/part2) with reassembly + sha256 in apk/README.md (publish-apks-split workflow). Parts sum to exact APK sizes.
