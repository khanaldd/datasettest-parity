# jtx-1583 — READY-A (tier A actions, NOT PROVEN, NOT YET RUN)
- Issue: https://github.com/TechbeeAT/jtxBoard/issues/1583 (2024-10-11, 179w verbatim, jtx 2.09.01.ose F-Droid)
- Fix: maintainer comment 2025-01-24 "I just made the fix", milestone 2.10.1, closed by commit f8e7dd5179135070ca37acbed01821240811cc9e. First-fixed candidate 2.10.01.ose (exact F-Droid archive versionName UNVERIFIED).
- Wrong server data: duplicated child task saved/synced without RELATED-TO parent link; original child has it. CalDAV GET VTODO check.
- Cap: jtx ready jtx-1815 =1/3; with jtx-1366 this fills 3/3. New case, dedupe clean vs merged.
- BLOCKERS: (1) website equivalence UNVERIFIED - Nextcloud Tasks web duplicate-task feature / parent preservation not established (web subtasks via RELATED-TO exist, duplicate route unknown); if no web duplicate, REJECT not waive. (2) exact buggy/fixed .ose APK pair x86_64/signer/size UNVERIFIED (F-Droid archive candidate). (3) cleartext: jtx syncs via DAVx5 companion; pin DAVx5 version and verify its network_security_config cleartextTrafficPermitted=true at exact tag for http://10.0.2.2:12503 (prior pack verified 4.4.3.2-ose, re-verify pinned version). (4) NC/Tasks server pin compat with 2.09/2.10 era UNVERIFIED.
## Neutral goal
Create parent task "Parity umbrella" and child task linked to it with description, due date, priority and category, duplicate the child, then edit the copy's description and due date and save.
## Post-sign-in actions (30 nominal, no login/setup/sync/readback counted)
Parent: 1 tap add task; 2 type title; 3 type description; 4 tap due row; 5 tap fixed day; 6 confirm date; 7 tap priority selector; 8 select priority; 9 type category; 10 confirm category chip; 11 tap save.
Child: 12 tap add task; 13 type title; 14 type description; 15 tap due row; 16 tap fixed day; 17 confirm date; 18 tap link/parent selector; 19 select parent; 20 tap save.
Duplicate+edit copy (report: copies edited date+description): 21 open child; 22 open menu; 23 tap duplicate; 24 open copy; 25 tap edit; 26 replace description (typed); 27 tap due row; 28 tap fixed later day; 29 confirm date; 30 tap save. BUG STEP: duplicate at 23 drops parent link.
Floor: date auto-confirm / selector collapses still >=24. Recount on device at prove; do not pad.
## Website steps (gate)
Same parent+child in Nextcloud Tasks web, duplicate child, edit copy description+due, save; CalDAV GET copy VTODO RELATED-TO.
## Saved data
Right: copy VTODO RELATED-TO;RELTYPE=PARENT:<parent UID> plus edited DESCRIPTION/DUE. Wrong (buggy): RELATED-TO absent on copy.
Status: NOT YET RUN

Merge audit Z (2026-12-22): see AUDIT.md — verdict/recount/cap corrections there govern over pack claims where they differ. NOT YET RUN, screening only.
