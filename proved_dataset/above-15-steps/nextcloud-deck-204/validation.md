# Validation — PROVEN

- Case: nextcloud-deck-204
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51754853943
- Verified full steps: 22 (one agent action incl. login; harness seed/API excluded)
  1. Type server address in Nextcloud Files companion
  2. Tap Test server connection / advance
  3. Type username
  4. Type password
  5. Tap Log in
  6. Tap Choose account in Deck
  7. Pick companion account
  8. Open Parity Deck 204 board
  9. Tap FAB (add card)
  10. Type card title
  11. Tap Save (create)
  12. Open card
  13. Tap Due date
  14. Pick day 15
  15. Tap OK (date)
  16. Tap Due time
  17. Switch time picker to text input
  18. Type hour 09
  19. Type minute 30
  20. Tap OK (time)
  21. Tap Save (card)
  22. Drag card to right edge into Stack B
- Buggy (Deck 0.0.12) wrong 3/3: {"duedate_time":"12:00","stack":"Stack B"} (due 09:30 reset to 12:00 on move)
- Fixed (Deck 0.0.15) right 3/3: {"duedate_time":"09:30","stack":"Stack B"}
- Website right: {"duedate_time":"09:30","stack":"Stack B"}
- Second route (create in Stack B, drag to Stack A): {"duedate_time":"12:00","stack":"Stack A"} — wrong, not route-dependent
- APKs: apk/before.apk (4235928 B, sha256 c7b97248a68bdcac6a65817985acd29ebee42bea533094a2af5108a64b18ecbc), apk/after.apk (4322643 B, sha256 6dab7d7c5548f21c4d8f56dc1a575ca4069c75e37efe2be9c3a91127a8f42a55), apk/companion.apk Nextcloud Files 3.10.1 SSO companion (16454013 B, sha256 e0d21be680a1d17f499ecc7624eb831932106fee3b98a175b54cbdf03519ec33)
- Evidence: verdict.json; screenshots in evidence/screenshots/; full artifact on the run.
