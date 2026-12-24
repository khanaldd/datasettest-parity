# jtx-1366 — READY-A (tier A actions, short report flagged, NOT PROVEN, NOT YET RUN)
- Issue: https://github.com/TechbeeAT/jtxBoard/issues/1366 (2024-04-24, 106w verbatim SHORT flagged, clear steps; duplicate discussion #1333 same reporter; reported 2.07.03-beta03.gplay)
- Fix: PR #1376 "[Bug] Time is added automatically to start date when updating due date", milestone 2.7.7, closed 2024-05-01, referenced commit 747f258771a0.
- Wrong server data: all-day start date DTSTART;VALUE=DATE gains 00:00 time (datetime) after due-date edit+save. CalDAV GET VTODO check.
- Cap: jtx ready jtx-1815 =1/3; with jtx-1583 fills 3/3.
- BLOCKERS: (1) reported beta/gplay build - official .ose buggy pair (2.07.03.ose candidate) existence/repro UNVERIFIED; first-fixed 2.07.07.ose candidate exact archive name UNVERIFIED, x86_64/signer/size owed. (2) DAVx5 companion pin + exact-tag cleartext for http://10.0.2.2:12504 owed. (3) website: NC Tasks web edit due on all-day task preserving date-only DTSTART plausible but UNVERIFIED at pinned Tasks version. (4) determinism: fixed seed dates, no TZ dependence expected; prove 3/3.
## Neutral goal
Create a task with description, priority, category and all-day start and due dates with no times, save, then change only the due date to a fixed later day and save.
## Post-sign-in actions (21 nominal)
Create: 1 tap add; 2 type title; 3 type description; 4 tap start row; 5 tap fixed day; 6 confirm; 7 tap due row; 8 tap fixed day; 9 confirm; 10 tap priority; 11 select priority; 12 type category; 13 confirm chip; 14 tap save.
Edit: 15 open task; 16 tap edit; 17 tap due row; 18 tap fixed later day; 19 confirm; 20 tap save; 21 (only if UI requires) confirm no-time/all-day toggle remains off - not counted toward floor.
Floor 20 without step 21. BUG STEP: save at 20 rewrites DTSTART with 00:00.
## Website steps (gate)
Same task in NC Tasks web, edit due date only, save; CalDAV GET DTSTART form.
## Saved data
Right: DTSTART;VALUE=DATE:<fixed day>, DUE updated date-only. Wrong: DTSTART datetime at 00:00.
Status: NOT YET RUN

Merge audit Z (2026-12-22): see AUDIT.md — verdict/recount/cap corrections there govern over pack claims where they differ. NOT YET RUN, screening only.
