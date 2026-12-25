# Validation — PROVEN

- Case: piwigo-139
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51789903035
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"tags": "only 1 of 3"}}
- Verified steps: 19 agent actions incl. login (buggy journey): 1 protocol toggle to http, 2 type server, 3 type username, 4 type password, 5 tap Login, 6 tap Parity Album, 7 tap FAB, 8 tap Upload Photos, 9 pick photo, 10 type Title, 11 type Description, 12 tap Select a Tag, 13-15 select parity-tag-1/2/3, 16 tap Confirm, 17 tap privacy dropdown, 18 select Everybody, 19 tap Upload. No Wi-Fi dialog appeared in the full run. Field tap+type counted as one typing action; seeding/API diag/readback excluded. Above-15 band.
- Pair: buggy v1.2.1 (26241476B) sends tag_ids as 3 repeated multipart fields, PHP keeps last, only parity-tag-3 saved; fixed v2.0.1-beta (25717018B, first fixed, fix f607a80 `tag_ids.join(',')`, reporter confirmed) saves all 3. Later stable v2.1.0 also saved 0 in this setup and was not used.
- Server: Piwigo 13.3.0 (linuxserver/piwigo digest-pinned) + MariaDB 10.6.12, port 12915; API31 emulator (beta crashes on API33/34, NoSuchMethodError addWindowLayoutInfoListener). Harness logging proxy 12917->12915 (password redacted in logs); direct 10.0.2.2 connection intermittently lost name/tags in both arms. 4th unused tag seeded so picker chips stay unmerged; check counts tags 1-3 only.
- Second route: reverse tag selection order + top-right upload icon, buggy still only 1 of 3.
- Website: web upload + batch manager, all 3 tags.

| run | before (API) | after (API) |
|---|---|---|
| buggy-1 | {"tags": "none"} | {"tags": "only 1 of 3"} |
| buggy-2 | {"tags": "none"} | {"tags": "only 1 of 3"} |
| buggy-3 | {"tags": "none"} | {"tags": "only 1 of 3"} |
| fixed-1 | {"tags": "none"} | {"tags": "all 3"} |
| fixed-2 | {"tags": "none"} | {"tags": "all 3"} |
| fixed-3 | {"tags": "none"} | {"tags": "all 3"} |
| second-route | {"tags": "none"} | {"tags": "only 1 of 3"} |
| website | {"tags": "none"} | {"tags": "all 3"} |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in the workflow artifact linked from the run.
