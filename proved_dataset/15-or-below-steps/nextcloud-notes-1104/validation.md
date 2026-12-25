# Validation — PROVEN

- Case: nextcloud-notes-1104
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51763154390
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"title": "2021-03-24 Example note title"}}
- Verified full-agent steps (login included): **12** (ranked claim 11-14)
- Pair: Notes Android 3.2.2 (buggy) -> 3.4.1 (fixed); server Nextcloud 17.0.10 + Notes server 3.6.4; Nextcloud Files 3.10.1 companion SSO.
- Seed (harness, not agent steps): made-up account; no notes before task (second route: correct-title note seeded via API).

## Verified journey enumeration (12)
1. Type server URL in Files companion
2. Tap Connect
3. Type username
4. Type password
5. Tap Log in
6. Tap CHOOSE ACCOUNT in Notes
7. Tap parity account
8. Tap Allow
9. Tap New note
10. Type first line "2021-03-24 - Example note title"
11. Type body
12. Back to list to save (bug step: buggy strips the dash from title)

Second route: open existing correct-title note (API-seeded), edit body, back to save — buggy strips dash (wrong).
Website: Notes web UI new note same first line — title preserved with dash (right).

| run | after (server title) |
|---|---|
| buggy-1/2/3 | 2021-03-24 Example note title |
| fixed-1/2/3 | 2021-03-24 - Example note title |
| second-route | 2021-03-24 Example note title |
| website | 2021-03-24 - Example note title |

Evidence: verdict.json + evidence/screenshots in this folder; full screenshots/UI dumps in workflow artifact evidence-nextcloud-notes-1104-full-51763154390.
