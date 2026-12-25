# tasks-1672 — HOLD-A (tier A actions, NOT PROVEN, NOT YET RUN)
- Issue: https://github.com/tasks/tasks/issues/1672 (2021-11-07, 249w verbatim with server VTODO evidence, Tasks.org 11.12 F-Droid, DAVx5 4.0-ose, radicale 3.0.6-3)
- Fix: maintainer comment 2026-06-26 "Fixed in commit 22a8f3a87e0abae6f343e10c3b982d54a725a599", closed same day. First-fixed release containing commit UNVERIFIED (post-2026-06-26 tag owed; buggy candidate must be a late pre-fix release still reproducing, not necessarily 11.12 - pair selection gate).
- Wrong server data: after tag rename, existing task VTODO CATEGORIES stays old tag name on server until task itself modified; new task gets new name. Report shows both VTODOs.
- Cap: Tasks.org ready tasks-719 =1/3; with tasks-3011 fills 3/3.
- BLOCKERS: (1) website equivalence: NC Tasks web has per-task tags, global tag rename across tasks not established - if web cannot rename tag globally, same-task oracle fails, REJECT not waive. (2) first-fixed APK + buggy pre-fix pair x86_64/signer UNVERIFIED. (3) DAVx5 companion pin + exact-tag cleartext http://10.0.2.2:9702 owed (Tasks.org direct CalDAV http refusal risk noted in tasks-719 pack; report route is DAVx5). (4) server: report radicale, website arm needs Nextcloud+Tasks - prove bug on NC CalDAV too, pin versions.
## Neutral goal
Create tag "Test tag", create "Test task" with description, due date, priority and that tag, rename the tag to "Test tag 2", then create "Another task" with description and the renamed tag.
## Post-sign-in actions (24 nominal, sync/readback excluded)
Tag: 1 open tags; 2 tap add tag; 3 type Test tag; 4 save tag.
Task1: 5 tap add task; 6 type title; 7 type description; 8 tap due row; 9 tap fixed day; 10 confirm; 11 tap priority; 12 select priority; 13 select tag; 14 save task.
Rename: 15 open tags; 16 open tag menu; 17 tap rename; 18 replace name typed; 19 save rename. BUG STEP: existing task category not updated on server.
Task2: 20 tap add task; 21 type title; 22 type description; 23 select renamed tag; 24 save task.
## Website steps (gate)
NC Tasks web: create both tasks with tag, rename tag globally if supported; CalDAV GET both VTODO CATEGORIES.
## Saved data
Right: both VTODO CATEGORIES:Test tag 2. Wrong: Test task CATEGORIES:Test tag, Another task CATEGORIES:Test tag 2.
Status: NOT YET RUN

Merge audit Z (2026-12-22): see AUDIT.md — verdict/recount/cap corrections there govern over pack claims where they differ. NOT YET RUN, screening only.
