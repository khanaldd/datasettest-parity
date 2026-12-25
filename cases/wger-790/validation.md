# Validation — PROVEN

- Case: wger-790
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51735681587
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"session_times": "00:00/00:00"}}
- Verified full-agent steps (login included): **27** (ranked claim 25-27)
- Server: era wger built from git tag 2.3 in compose (no pinned era Docker image exists; server 2.4 requires app >=1.10.0 and blocks 1.8.1). Production env so React collectstatic runs.
- Seed (harness, not agent steps): routine today, Day 1, 2 exercises x 2 sets (8 x 40 kg config), today's workout session time_start=null time_end=null.

## Verified journey enumeration (27)
1. Tap Use custom server
2. Type server URL http://10.0.2.2:12940
3. Type username
4. Type password
5. Tap Log in
6. Tap Go to detail page (routine)
7. Tap Day 1
8. Tap Start (gym mode)
9. Tap next arrow (exercise 1 detail -> log form)
10. Type reps 8 (set 1)
11. Type weight 40
12. Tap Save set 1
13. Tap next arrow (Pause -> set 2 log form)
14. Type reps 8 (set 2)
15. Type weight 42.5
16. Tap Save set 2
17. Tap next arrow (Pause -> exercise 2 detail)
18. Tap next arrow (-> log form)
19. Type reps 8 (set 3)
20. Type weight 40
21. Tap Save set 3
22. Tap next arrow (Pause -> set 4 log form)
23. Type reps 8 (set 4)
24. Type weight 42.5
25. Tap Save set 4
26. Tap next arrow (Pause -> Workout session page; buggy shows 00:00/00:00, fixed shows actual start/end)
27. Tap Save session

Second route: leave gym mode at session page, re-enter routine/Day 1/Start, walk to session page, Save — buggy still 00:00/00:00.
Website: routine -> Day 1 add-logs icon -> SessionForm Start/End TimePickers set 09:00/10:00 -> Submit; stored 08:00/09:00 (server TZ shift), actual.

| run | before (API) | after (API) | raw time_start/time_end |
|---|---|---|---|
| buggy-1 | null/null | 00:00/00:00 | 00:00:00 / 00:00:00 |
| buggy-2 | null/null | 00:00/00:00 | 00:00:00 / 00:00:00 |
| buggy-3 | null/null | 00:00/00:00 | 00:00:00 / 00:00:00 |
| fixed-1 | null/null | actual | 06:33:00 / 06:39:00 |
| fixed-2 | null/null | actual | 06:41:00 / 06:46:00 |
| fixed-3 | null/null | actual | 06:48:00 / 06:53:00 |
| second-route | null/null | 00:00/00:00 | 00:00:00 / 00:00:00 |
| website | null/null | actual | 08:00:00 / 09:00:00 |

Evidence: verdict.json + evidence/screenshots in this folder; full screenshots/UI dumps in workflow artifact evidence-wger-790-full-51735681587.
