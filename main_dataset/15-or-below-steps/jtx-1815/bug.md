# jtx-1815 — READY-TO-PROVE — NOT YET RUN

- Issue: https://github.com/TechbeeAT/jtxBoard/issues/1815 (opened 2025-04-21, closed 2025-04-23, milestone 2.11.3 in issue search; maintainer comment: "the created date is now preserved")
- App: jtx Board (TechbeeAT/jtxBoard), F-Droid .ose. Buggy 2.11.01-ose → first fixed 2.11.3 (milestone; verify exact .ose APK pair).
- Report length: ~110 words — below 150 preference, flagged; mechanism clear.
- Cap: jtx Board 1/3 (jtx-2205) → 2/3, different cause (move vs priority default).
- Actions: 15 honest app actions below. Seed task with a fixed old CREATED date via web/API so the check is deterministic (not "now" vs "now").

## Blockers (named, not closed)
1. Second-app chain: DAVx5 required; version/cleartext/x86_64 APK UNVERIFIED.
2. Website equivalence UNVERIFIED: confirm Nextcloud Tasks web move-to-another-list preserves VTODO CREATED; if web has no move, seed equivalent and state the asymmetry.
3. Official jtx APK pair 2.11.01-ose/2.11.3 (URL/size/signer), x86_64, cleartext UNVERIFIED.
4. Docker: exact Nextcloud + Tasks app tags UNVERIFIED; pin before run. Two task-list collections must be seeded.

## Neutral goal
Move a task (seeded with an old creation date) from one task list to another and keep its original creation date and all other fields.

## App steps (bug step marked)
1. Open DAVx5, add CalDAV account for local Nextcloud server with made-up test account.
2. Enable both task list collections in DAVx5.
3. Trigger DAVx5 sync.
4. Open jtx Board, open source collection.
5. Open seeded task, read title/description/due/category.
6. Open task edit/menu.
7. Choose move/change collection.
8. Select target collection. **← BUG STEP: recreated with new creation date**
9. Confirm move.
10. Trigger DAVx5 sync.
11. Open target collection.
12. Open moved task and read fields.
13. Edit description only and save.
14. Trigger DAVx5 sync again.
15. Query CalDAV VTODO in target list (check.json).

## Website steps
Same seeded task in Nextcloud Tasks web UI: move to other list (or closest equivalent), read VTODO CREATED via CalDAV.

## Saved-data expectation
Right: CREATED equals seeded old date. Wrong (buggy): CREATED reset to move time.

Status: NOT YET RUN

## A2 holds resolution (2026-12-22) — READY-TO-PROVE, NOT YET RUN
- Fix: d99fbfbd6be7 'preserve creation date when moving entries to another collection (#1819)', in v2.11.3; pair 2.11.01.ose→2.11.03.ose (F-Droid archive, x86_64 both; 2.11.01 11.1M).
- Extra app: DAVx5 required. Pin DAVx5 4.4.3.2-ose or contemporary 4.4.x-ose at proof and record exact; its network_security_config base-config cleartextTrafficPermitted=true (verified at v4.4.3.2-ose), GitHub asset davx5-ose-4.4.3.2-ose-release.apk 16.3MB. jtx itself needs no cleartext (local provider; DAVx5 syncs).
- Website: Nextcloud Tasks v0.16.1 moveTask uses CalDAV dav.move (object preserved, CREATED unchanged) — source-verified; web drag/sidebar move to other calendar.
- Server: library/nextcloud:31.0.4-apache (contemporary Apr-May 2025, Docker Hub verified) + Tasks app 0.16.1 tarball; seed two VTODO collections + task with old CREATED via CalDAV PUT.
- Actions 15 medium, report ~110w flagged. Cap jtx 1/3 after jtx-2205 rejection (different cause from any retained).


## G4 resolution (2026-12-22) — READY-TO-PROVE (conditional), NOT YET RUN
Blocker was honest recount 9 <12. Genuine 12+ path found, tied to the report's own claim
("creating an identical task in the new collection with all content, but with a new creation
date"): update the seeded task's content fields, then move it. Every edited field is checked
in the saved VTODO; no login/setup/DAVx5-sync/verification/repeat steps counted.
Neutral goal: "Update the seeded task: rename it, rewrite its description, change its due
date, priority and category, then move it to the target collection keeping its original
creation date."
Post-sign-in actions (nominal 14, floor 12 if UI collapses):
1. Tap source collection. 2. Tap seeded task. 3. Tap Edit.
4. Title field: replace with fixed new title (typed field).
5. Description field: type fixed new description (typed field).
6. Tap due-date row. 7. Tap fixed day in picker (seed due 2027-01-10, pick 2027-01-15,
   same displayed month, no month navigation). 8. Confirm date (OK).
9. Tap priority selector. 10. Select fixed high priority.
11. Categories field: type "parity" and confirm chip (typed field).
12. Tap Save (edits). 13. Open task menu / move-change-collection.
14. Select target collection. 15. Confirm move if a dialog appears (not counted in nominal).
Collapse floor: date auto-confirm (-1) and/or collection selector inside Edit screen
(12 tap collection, 13 select target, 14 Save) still >=12. Prove gate: recount on device;
if the real 2.11.01-ose UI collapses below 12, return to HOLD, do not pad.
Website same task: Nextcloud Tasks web edits title/description/due/priority/tags and
drag-moves task to other calendar (README feature list); CREATED preserved (A2 source check).
Determinism: seed VTODO via CalDAV PUT with fixed old CREATED (e.g. 2020-01-01T00:00:00Z),
fixed UID/title/description/due; check CREATED + SUMMARY/DESCRIPTION/DUE/PRIORITY/CATEGORIES
in target list. Sync via DAVx5 after edits and after move is procedure, not counted actions;
poll server until object appears (end-state, no timing guess). Edit step must preserve
CREATED in both arms (prove gate; fix d99fbfbd is move-only).
Other criteria unchanged from A2 resolution above: pair 2.11.01.ose->2.11.03.ose F-Droid
archive x86_64, DAVx5 4.4.3.2-ose cleartext base-config true (pin+record at proof),
nextcloud:31.0.4-apache + Tasks 0.16.1, report 98w (<150 preference, flagged, mechanism
clear), cap jtx 1/3 (2205/blank-collection rejected). NOT YET RUN.
