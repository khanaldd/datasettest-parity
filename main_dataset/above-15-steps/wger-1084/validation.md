# wger-1084 validation

Status: PROVEN
Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51736335961
Date: 2026-12-25

Bug: copying a previous training log in gym mode keeps the earlier log's date, so the new entry is saved under the earlier date instead of today (wger flutter #1084; fix 1d2bcc62 sets date=clock.now() in setLog).

Check: adjusted entries (9 reps / 42 kg) read back via GET /api/v2/workoutlog/. Right = dated today, wrong = dated the earlier seeded date (today-3).

| Arm | Result |
|---|---|
| buggy 1.10.0 x3 | wrong 3/3 (earlier seeded date, adjusted today_count 0 / earlier_count 2) |
| fixed 1.10.1 x3 | right 3/3 (today, adjusted today_count 2) |
| website | right (today, adjusted today_count 2) |
| second route (buggy, 1 exercise) | wrong (earlier seeded date, earlier_count 1) |

Verified full-action count: 25 (26 when the couldn't-connect OK dialog appears).
Setup: tap Use custom server, tap server field, type server URL, tap username, type username, tap password, type password, tap Log in (8).
Task: tap Go to detail page, tap Day 1, tap Start, tap next-arrow to log page, tap previous-log tile (copy) ex1, tap reps, type 9, tap weight, type 42, tap Save, tap next-arrow to ex2, tap previous-log tile ex2, tap reps, type 9, tap weight, type 42, tap Save (17).
Band: above-15-steps (also in 10-or-above-steps).

Evidence screenshots in evidence/screenshots/ (selected from run artifact evidence-wger-1084-full-51736335961; raw logs not republished).
