# Validation — nextcloud-deck-1887

Status: **PROVEN** (full run 51463238580, 2026-12-23).
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51463238580

## Verdict evidence (server card color, seeded FF5733)
- Buggy Deck 1.24.8 (vc1024008): color FF5733 → null, wrong 3/3.
- Fixed Deck 1.25.3 (vc1025003): color FF5733 kept, right 3/3.
- Website (Nextcloud Deck web): color FF5733 kept, right.
- Second route (buggy, description-only edit): color FF5733 → null (bug also fires).
- Companion: Nextcloud Files 3.34.1 APK required for Deck SSO sign-in; included as
  apk/companion.apk in main_dataset/ and 10-or-above-steps/ copies for standalone use.

## Step verification
Claimed 14. Verified 12 honest post-sign-in actions (board auto-opened after
sign-in; no board tap executed; sign-in/setup/seeding/readback excluded):
1. Tap card "Parity colour card"
2. Tap title field
3. Type new title
4. Tap description
5. Type new description
6. Tap Due date
7. Tap next month
8. Pick day 15
9. Tap OK (date)
10. Open labels
11. Tick label "Parity"
12. Tap Save

Band: 15-or-below-steps (verified 12, tier A floor met, >=10 so also in
10-or-above-steps). Steps not padded.
