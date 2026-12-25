# Validation — PROVEN

- Case: nextcloud-deck-204
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51754853943
- Verdict: PROVEN — buggy wrong 3/3, fixed right 3/3, website right, second route wrong
- Bug: moving a card to another stack resets due time. Server readback (Deck API, TZ=UTC): pre-move 09:30 Stack A -> buggy 12:00 Stack B (reporter saw 0:00 local); fixed 09:30 Stack B; website 09:30 Stack B; second route (B->A, buggy) 12:00 Stack A.
- Full-agent steps: 24 (1 agent action = 1 step, login included, seed/API excluded): tap Log in (Files), type server, tap test/next, tap Log in (grant page), type username, type password, tap Log in, tap Grant access, choose account row, tap Allow (Deck SSO), tap FAB, type card title, save create, tap card, tap due date, pick day 15, tap OK, tap due time, toggle time text input, type hour 09, type minute 30, tap OK, save card, drag card to other stack. OS permission-dialog dismissals not counted.
- Journey note: due set in edit, not on create (due-on-create separately broken in this era).
- APKs: buggy 0.0.12 (4235928 B, sha256 c7b97248a68bdcac6a65817985acd29ebee42bea533094a2af5108a64b18ecbc), fixed 0.0.15 (4322643 B, sha256 6dab7d7c5548f21c4d8f56dc1a575ca4069c75e37efe2be9c3a91127a8f42a55), companion Nextcloud Files 3.10.1 (16454013 B, sha256 e0d21be680a1d17f499ecc7624eb831932106fee3b98a175b54cbdf03519ec33). Server nextcloud:17.0.10-apache + Deck server app.
- Evidence: verdict.json in this folder; screenshots in evidence/screenshots/; full artifact on the run.
