# Validation — nextcloud-deck-1720

Status: **PROVEN** (full run 51478823057, 2026-12-24).
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51478823057

## Verdict evidence (server card description)
- Buggy Deck 1.24.3: checklist stayed "- [ ] Buy milk / - [ ] Buy eggs /
  - [ ] Buy bread" (view-mode ticks not persisted), wrong 3/3.
- Fixed Deck 1.24.5: "- [x] Buy milk / - [x] Buy eggs / - [ ] Buy bread",
  right 3/3.
- Website: "- [x] Buy milk / - [x] Buy eggs / - [ ] Buy bread", right.
- Second route (buggy, eggs-then-milk order): ticks not persisted.
- Companion: Nextcloud Files SSO APK included as apk/companion.apk in
  main_dataset/ and 10-or-above-steps/ copies for standalone use.

## Step verification
Claimed 15. Verified 11 honest post-sign-in actions (board auto-opened;
sign-in/setup/seeding/readback/scroll excluded) — **below tier-A floor 12,
demotion flagged**:
1. Tap card "Parity Card 1720"
2. Tap description preview toggle
3. Tick "Buy milk"
4. Tick "Buy eggs"
5. Tap Due date
6. Tap next month
7. Pick day 15
8. Tap OK (date)
9. Open labels
10. Tick label "parity"
11. Tap Save

Band: 15-or-below-steps (verified 11, >=10 so also in 10-or-above-steps).
Steps not padded.
