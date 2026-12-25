# Validation — nextcloud-7925

Status: **PROVEN** (full run 51467504485, 2026-12-24).
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51467504485

## Verdict evidence (server share record path)
- Buggy Nextcloud Files 3.15.0: share.path /ParityA7925 (parent folder), wrong 3/3.
- Fixed Nextcloud Files 3.15.1: share.path /ParityA7925/ParityB7925, right 3/3.
- Website: share.path /ParityA7925/ParityB7925, right.
- Second route (buggy): share.path /ParityA7925 (bug also fires).

## Step verification
Claimed 12 (floor 10). Verified 15 honest post-sign-in actions
(sign-in/setup/seeding/readback excluded; final Done dismiss excluded):
1. Tap + (new)
2. Tap New folder
3. Type ParityA7925
4. Tap Create
5. Open ParityA7925
6. Tap + (new)
7. Tap New folder
8. Type ParityB7925
9. Tap Create
10. Back to ParityA7925 list (B auto-opened)
11. Long-press ParityB7925
12. Tap Share
13. Tap share-with field
14. Type recipient email
15. Tap email suggestion (creates share)

Band: 15-or-below-steps (verified 15, >=10 so also in 10-or-above-steps).
Steps not padded.
