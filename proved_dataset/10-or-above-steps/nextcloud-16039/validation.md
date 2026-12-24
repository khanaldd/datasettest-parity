# Validation — nextcloud-16039

Status: **PROVEN** (full run 51513366162, 2026-12-24).
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51513366162

## Verdict evidence (server share record, OCS shares API)
Seeded each arm: label "Harbour client copy", download limit 5, count 2,
remaining 3, hide_download false. Download-limit field never touched.
- Buggy Nextcloud Files 3.34.1: label "Harbour client copy v2",
  remaining 5 (limit re-sent, count reset), hide_download true, wrong 3/3.
- Fixed Nextcloud Files 3.35.0: label v2, remaining 3, hide_download true,
  right 3/3.
- Website: label v2, remaining 3, hide_download true, right.
- Second route (buggy, alt edit order): remaining 5 (bug also fires).

## Step verification
Claimed 14. Verified 18 honest post-sign-in actions as executed
(sign-in/setup/seeding/readback/scroll excluded; expiry picker needed
next-month + OK, share editor reached via Details + Sharing tab):
1. Tap folder Projects
2. Tap folder 2026
3. Tap folder Clients
4. Tap overflow menu of harbour-brief.pdf
5. Tap Details
6. Tap Sharing tab
7. Tap overflow menu of existing link share
8. Tap Settings (edit link)
9. Tap View only
10. Tap label field
11. Type "Harbour client copy v2"
12. Toggle Set expiration date on
13. Tap expiry date field
14. Tap next month
15. Pick day 15
16. Tap OK (date)
17. Toggle Hide download on
18. Tap Share and copy link (save)

Band: above-15-steps (verified 18, >=10 so also in 10-or-above-steps).
Steps not padded.
