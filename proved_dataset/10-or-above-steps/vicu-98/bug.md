# vicu-98 — READY-TO-PROVE — NOT YET RUN

- Issue: https://github.com/rendyhd/Vicu-Mobile/issues/98 (opened 2026-11-07)
- App: Vicu-Mobile. Buggy 2.7.0 → fixed 2.8.0 ("Typing a time by hand in the date/time field no longer clears the date and time" per 2.8.0 notes).
- Report length: ~42 words — SHORT, flagged. Wave-1 ledger noted this as weak; packed now only as HOLD with blockers, deliberately not silently duplicating that rejection.
- Cap: Vicu 2/3 with vicu-99.
- Actions: 13 honest app actions below.

## Blockers (named, not closed)
1. Saved-vs-field: must prove cleared time is what gets SAVED to server (due_date null/midnight), not only field display.
2. Manual text entry determinism: exact typed format/locale must be pinned (en-US, "1:05 p.m.").
3. Website equivalence: web due-date edit accepting typed time UNVERIFIED.
4. Official APK assets/x86_64/cleartext, exact Vikunja Docker tag: UNVERIFIED (as vicu-99).

## Neutral goal
Create a task due tomorrow at 1:05 p.m. by typing the time into the date/time text field, and save it.

## App steps (bug step marked)
1. Open app, connect to local server, sign in (made-up account).
2. Open/create a project list.
3. Tap new task.
4. Type task title.
5. Open date/time field.
6. Set date tomorrow in picker.
7. Set time 1:00 p.m. in picker, confirm.
8. Reopen date/time field / date picker.
9. Tap the date/time text field.
10. Clear and type the time by hand as 1:05 p.m. **← BUG STEP: pressing done clears the time entirely**
11. Press done.
12. Save task.
13. Reopen task; query API due_date (check.json).

## Website steps
Create same task in Vikunja web UI, type/select due tomorrow 13:05, save, read back.

## Saved-data expectation
Right: due_date = tomorrow 13:05 local. Wrong (buggy): due_date has no time (null, midnight, or date-only) after save.

Status: NOT YET RUN

## A2 holds resolution (2026-12-22) — READY-TO-PROVE, NOT YET RUN
- Fix source: commit 'fixes for issues 97, 98 and 99' in v2.8.0; WhenLogic.dayWordPhrase + meridiem 'p.m.' parsing, with unit test 'issue 98 - editing the time of today's or tomorrow's text keeps the time' (Tomorrow, Oct 9, 1:05 p.m. → 13:05). Pre-fix parser dropped the time → date-only value; saving persists that cleared due_date. Exact route: set tomorrow 1:00 PM, reopen sheet, edit full text to 'Tomorrow, <Mon D>, 1:05 p.m.', Done, Save.
- Pair/APK/cleartext/server identical to vicu-99 ready evidence: 2.7.0 25.3MB→2.8.0 25.5MB single APK, x86_64 native ABI, cleartext base-config true both tags, vikunja/vikunja:2.8.0.
- Website: Vikunja web set due tomorrow 13:05 (picker/typed), save — same task/values, no typed-format dependence in web arm.
- Pin emulator locale en-US, TZ recorded. Actions 13 medium, report ~42w flagged. Cap Vicu 3/3 with vicu-99 + existing.
