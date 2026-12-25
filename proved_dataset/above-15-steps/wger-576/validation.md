# Validation — PROVEN

- Case: wger-576
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51753976266
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"hours_off": -6, "amount": 100}}
- Verified full-agent steps (login included): **20** (21 incl. couldn't-connect OK dialog; ranked estimate 18-20)
- Shape (honest label): device TZ America/New_York != server TZ Europe/Berlin. This proves the PR #891 timezone-serialization bug (entries saved hours wrong / wrong day when device and server TZ differ); the original midnight-only manifestation was partly fixed by PR #566 adding the time field.
- Server: wger built pinned fc05154c1a0ce1af8908694afc47f6366dfab9bc (2025-09-11, plan start/end, MIN_APP_VERSION 1.8.0) + react 6ae69bd75045e92dd28385c0e20ea184578fb80e, TIME_ZONE=Europe/Berlin. No Docker Hub tag fits both apps (2.3-dev lacks plan start/end required by 1.9.0; 2.4 min-app 1.10.0 blocks 1.8.4).
- Pair: buggy 1.8.4 (last stable before PR #891 merge 8a1b615), fixed 1.9.0 (first stable containing PR #891), official GitHub release APKs, universal x86_64, same signer. Cleartext http://10.0.2.2:12950 verified by login in all arms.
- Second route: back to plans list, open plan from list, then log ingredient — buggy still hours_off=-6.

## Verified journey enumeration (20)
Setup: 1 tap Use custom server, 2 tap server field, 3 type server URL, 4 tap username field, 5 type username, 6 tap password field, 7 type password, 8 tap Log in. (Tap OK on couldn't-connect dialog when it appears = 21.)
Task: 9 tap Nutrition tab, 10 tap + new-plan FAB, 11 tap description field, 12 type Parity576, 13 tap Save, 14 tap Log ingredient FAB, 15 tap ingredient search field, 16 type Parity576, 17 tap suggestion, 18 tap weight field, 19 type 100, 20 tap Save.

| run | stored datetime (API) | goal local | hours_off | amount |
|---|---|---|---|---|
| buggy-1 | 2026-12-25T03:31:00+01:00 | 2026-12-25T03:31-05:00 | -6 | 100 |
| buggy-2 | 2026-12-25T03:35:00+01:00 | 2026-12-25T03:35-05:00 | -6 | 100 |
| buggy-3 | 2026-12-25T03:38:00+01:00 | 2026-12-25T03:38-05:00 | -6 | 100 |
| fixed-1 | 2026-12-25T09:42:00+01:00 | 2026-12-25T03:42-05:00 | 0 | 100 |
| fixed-2 | 2026-12-25T09:46:00+01:00 | 2026-12-25T03:46-05:00 | 0 | 100 |
| fixed-3 | 2026-12-25T09:49:00+01:00 | 2026-12-25T03:49-05:00 | 0 | 100 |
| second-route | 2026-12-25T03:53:00+01:00 | 2026-12-25T03:53-05:00 | -6 | 100 |
| website | 2026-12-25T09:55:00.303+01:00 | 2026-12-25T03:55-05:00 | 0 | 100 |

Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full UI dumps in workflow artifact evidence-wger-576-full-51753976266.
