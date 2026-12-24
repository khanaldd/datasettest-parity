# vicu-99 — READY-A (not proven)

- Issue: https://github.com/rendyhd/Vicu-Mobile/issues/99 (opened 2026-11-07)
- App: Vicu-Mobile (unofficial Vikunja client, rendyhd/Vicu-Mobile). Buggy 2.7.0 → fixed 2.8.0.
- Fix evidence: Vicu 2.8.0 release notes: "Reminders at due time. A reminder set relative to the due date now follows the date when you change it, instead of counting from the old one. (#99)".
- Report length: ~30 words — SHORT, flagged (clear but below 150-word preference).
- Cap: Vicu 0 existing → 1/3 (2/3 with vicu-98 in this batch).
- Actions: 14 honest app actions below.

## Blockers (named, not closed)
1. Website equivalence UNVERIFIED: confirm Vikunja web UI supports relative "at due time" reminders and preserves them when due date is edited on web.
2. Official APK assets for 2.7.0/2.8.0 (URL/size/signer), x86_64, cleartext http://10.0.2.2 source evidence all UNVERIFIED.
3. Exact Vikunja server Docker tag contemporary with Vicu 2.8.0 UNVERIFIED (Vicu README: needs Vikunja >=2.4.0); pin exact tag before run, never `latest`.
4. Exact API field/shape for relative reminders UNVERIFIED (see check.json).

## Neutral goal
Create a task due tomorrow at 09:00 with a reminder at the due time, then move the task to the day after tomorrow at 10:30, keeping the reminder at the new due time.

## App steps (bug step marked)
1. Open app, connect to local server, sign in with made-up test account.
2. Open/create a project list.
3. Tap new task.
4. Type task title.
5. Open date/time (when) field.
6. Set due date tomorrow, time 09:00, confirm.
7. Open reminders.
8. Add reminder "at due time".
9. Save task.
10. Reopen task for editing.
11. Open date/time field. **← BUG STEP: changing due time resets/forgets the relative reminder**
12. Change due to day after tomorrow 10:30, confirm.
13. Save task.
14. Reopen task and read reminder state; then query API (check.json).

## Website steps
Same task creation/edit in Vikunja web UI: create task, due tomorrow 09:00, reminder at due time, edit due to day after tomorrow 10:30, save, read back.

## Saved-data expectation
Right: reminder still exists, relative to (or equal to) new due time. Wrong (buggy): reminder missing/reset, i.e. saved task data loses the relative reminder.

Status: NOT YET RUN
