# Validation — PROVEN

- Case: koharia-100
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51766842887
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"book2_readProgress": "absent/page 0-1"}}
- Verified steps: 10 agent actions incl. login (ranked accounting: core journey + standard login, repeat scrolls/readbacks stripped).
- Journey: add Komga server (address/username/password), open Parity Series, Book 1, Read, set Long Strip + Apply, scroll through Book 1 into Book 2 (19 swipes). Buggy never saves Book 2 progress; fixed saves page 5 (right = at least page 4, website exactly 4). Scroll variance disclosed: earlier full 51757099032 fixed pages 5,5,3 at 17 swipes.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress": "absent/page 0-1"} |
| buggy-2 | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress": "absent/page 0-1"} |
| buggy-3 | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress": "absent/page 0-1"} |
| fixed-1 | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress_page": 4} |
| fixed-2 | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress_page": 4} |
| fixed-3 | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress_page": 4} |
| second-route | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress": "absent/page 0-1"} |
| website | {"book2_readProgress": "absent/page 0-1"} | {"book2_readProgress_page": 4} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
