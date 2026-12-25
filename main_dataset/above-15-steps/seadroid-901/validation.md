# Validation — PROVEN

- Case: seadroid-901
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51726168449
- Website kill-check first: https://github.com/khanaldd/datasettest-parity/actions/runs/51718733257 (same token on reopen)
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"same_token": false, "links": 1}}
- Verified steps: 16 full-agent incl. login (see bug.md enumeration); post-login 10.
- Check: GET /api/v2.1/share-links/ token hash after 1st vs 2nd share; buggy token changes (old link deleted), fixed/website unchanged, exactly 1 link.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"links": 0, "first_token_hash": "a7ca825eee07"} | {"same_token": false, "links": 1} |
| buggy-2 | {"links": 0, "first_token_hash": "48788a0be77e"} | {"same_token": false, "links": 1} |
| buggy-3 | {"links": 0, "first_token_hash": "14658d50118e"} | {"same_token": false, "links": 1} |
| fixed-1 | {"links": 0, "first_token_hash": "48441caa4653"} | {"same_token": true, "links": 1} |
| fixed-2 | {"links": 0, "first_token_hash": "cb8bc92029ab"} | {"same_token": true, "links": 1} |
| fixed-3 | {"links": 0, "first_token_hash": "a41ad2d774ae"} | {"same_token": true, "links": 1} |
| second-route | {"links": 0, "first_token_hash": "8a3370f39235"} | {"same_token": false, "links": 1} |
| website | {"links": 0, "first_token_hash": "359ce7f33be0"} | {"same_token": true, "links": 1} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in workflow artifact.
