# tasks-3011 — HOLD-A (tier A actions, short report flagged, NOT PROVEN, NOT YET RUN)
- Issue: https://github.com/tasks/tasks/issues/3011 (2024-08-06, 93w verbatim SHORT flagged, clear contrast; Tasks.org 13.11.1, DAVx5 4.4.1.1-ose, Nextcloud 25.0.3)
- Fix: maintainer comment 2026-06-26 "Fixed in commit 3b4702b1b0fd52dc8efbb1a073218a5d26f8af85". First-fixed release UNVERIFIED; buggy pre-fix candidate TBD.
- Wrong server data: new tag added to task without description does not propagate to Nextcloud (CATEGORIES missing server-side); with description it does. Commenters confirm DAVx5 route, direct CalDAV works (2026 comment) - route must stay DAVx5 as reported.
- Cap: Tasks.org ready tasks-719 =1/3; with tasks-1672 fills 3/3.
- BLOCKERS: (1) determinism: one commenter could not describe replication consistently; prove 3/3 with fixed steps or REJECT. (2) first-fixed/buggy pair x86_64/signer UNVERIFIED. (3) DAVx5 pin + exact-tag cleartext http://10.0.2.2:9703 owed. (4) website NC Tasks add new tag to task without description saving CATEGORIES - plausible, UNVERIFIED at pin. (5) sync-delay confound (Tasks.org upload delay noted in #2895 comments): poll server end-state, fixed wait procedure at prove.
## Neutral goal
Create "Parity tag task one" with due date, priority and new tag "paritytag" and no description, then create "Parity tag task two" with a description and new tag "paritytagtwo".
## Post-sign-in actions (17 nominal, sync/readback excluded)
Task1: 1 tap add; 2 type title; 3 tap due row; 4 tap fixed day; 5 confirm; 6 tap priority; 7 select priority; 8 tap tag field; 9 type paritytag; 10 confirm tag; 11 save. BUG STEP: save/sync drops CATEGORIES.
Task2: 12 tap add; 13 type title; 14 type description; 15 tap tag field; 16 type paritytagtwo + confirm; 17 save.
Floor >=15 if tag confirm collapses. Recount on device.
## Website steps (gate)
NC Tasks web create same two tasks/tags; CalDAV GET CATEGORIES both.
## Saved data
Right: task1 CATEGORIES:paritytag, task2 CATEGORIES:paritytagtwo. Wrong: task1 CATEGORIES absent, task2 present.
Status: NOT YET RUN

Merge audit Z (2026-12-22): see AUDIT.md — verdict/recount/cap corrections there govern over pack claims where they differ. NOT YET RUN, screening only.
