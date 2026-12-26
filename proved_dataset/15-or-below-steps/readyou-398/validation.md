# Validation — PROVEN

- Case: readyou-398
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51924911413
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"entries": "Parity A/B/C unread"}}
- Corroborating locked full runs, same verdict: 51924918909, 51924926750 (both PROVEN buggy wrong 3/3, fixed right 3/3, website right, second-route wrong).
- Verified full-agent steps (login included): **12**
- Pair: ReadYou 0.9.7 (buggy) -> 0.9.8 (fixed, PR #399); server Miniflux 2.0.44 via Fever API.
- Seed (harness, not agent steps): Parity category + feed-fixture feed with Parity A/B/C reset unread before every arm; Fever integration enabled in DB; server state read back via Miniflux API.

## Verified journey enumeration (12)
1. Tap Agree (Welcome terms)
2. Tap Settings
3. Tap Accounts
4. Tap Add accounts
5. Tap Fever
6. Type server URL http://10.0.2.2:12507/fever/
7. Type username
8. Type password
9. Tap Add (login)
10. Tap Parity category
11. Tap Mark All as Read
12. Tap Mark All as Read in time-range sheet (bug step: buggy sends Fever before=Long.MAX_VALUE milliseconds, Miniflux drops it, A/B/C stay unread on server though app shows read)

Second route: All category instead of Parity category at step 10, then Mark All as Read + sheet — buggy still leaves A/B/C unread (wrong).
Website: Miniflux web UI, Parity feed, Mark all as read + confirm — A/B/C read (right).

| run | after (Miniflux API entry status) |
|---|---|
| buggy-1/2/3 | Parity A/B/C unread |
| fixed-1/2/3 | Parity A/B/C read |
| second-route | Parity A/B/C unread |
| website | Parity A/B/C read |

Harness note: ~15 prior full attempts plus 7 more (best 51863594643 buggy 3/3 wrong, fixed 3/3 right, second-route arm died) were killed by ReadYou launch/onboarding ANR and the Welcome-Agree loop. Launch robustness fix (Agree tap-once + poll instead of checkbox-toggle retaps, pre-granted permissions, ANR Wait polling, account-persist verification, Welcome recovery, sync-refresh loop, exact category tap) landed in aa6af29; three parallel full runs then completed PROVEN. Partial arms were never counted.

Evidence: verdict.json + evidence/screenshots in this folder; full screenshots/UI dumps in workflow artifact evidence-readyou-398-full-51924911413.
