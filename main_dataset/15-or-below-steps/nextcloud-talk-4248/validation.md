# Validation — nextcloud-talk-4248

Status: **PROVEN** (full run 51527720669, 2026-12-24).
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51527720669

## Verdict evidence (server reminder record)
Target custom reminder 2027-01-03 16:45 (app; website sets 16:48,
within 1h tolerance, bug pack time). Wrong-weekday value 2027-01-07 16:45.
- Buggy Talk 20.0.1: reminder timestamp 1799340300 = 2027-01-07 16:45,
  wrong weekday, wrong 3/3.
- Fixed Talk 20.0.4: 1798994700 = 2027-01-03 16:45, right 3/3.
- Website: 1798994880 = 2027-01-03 16:48, right.
- Second route (buggy): 2027-01-07 16:45 (bug also fires).

## Step verification
Claimed 15. Verified 15 honest post-sign-in actions as executed
(Dec->Jan target needs next-month; floor 14 when target month is current;
sign-in/setup/seeding/readback excluded):
1. Tap room
2. Tap message input
3. Type message
4. Tap send
5. Long-press message
6. Tap Remind me later
7. Tap Custom
8. Tap next month
9. Pick day 3
10. Tap OK (date)
11. Tap PM
12. Pick hour 4
13. Pick minute 45
14. Tap OK (time)
15. Tap Set

Band: 15-or-below-steps (verified 15, >=10 so also in 10-or-above-steps).
Steps not padded.
