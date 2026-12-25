# tasks-1407 — Tasks.org copy+move parent task loses subtask RELATED-TO on CalDAV server (READY-B floor, screening only, NOT PROVEN)
- Issue: https://github.com/tasks/tasks/issues/1407 opened 2021-03-11, 101w verbatim. Copy parent with 2 subtasks, move copy to List 2 -> 3 single tasks, parent relation lost. Commenters confirm CalDAV Nextcloud (2021-05..2022-04), loss appears after sync.
- Fix (app): PR #1964 "Don't forget parent when copying tasks. Fixes #1407" merged 2022-08-17; PR body: RemoteParent never set for CaldavTask copies, synced without hierarchy, local hierarchy lost next sync. First fixed release 12.7.1 (2022-10-20; 12.7 2022-07-02 is last before).
- Pair F-Droid archive: org.tasks 12.7 vc120700 26.1M -> 12.7.1 vc120701 26.1M; archive listing ABIs arm64-v8a, armeabi-v7a, x86, x86_64 both. Verify signer/SHA at approved download.
- Cleartext exact: res/xml/network_security_config.xml base-config cleartextTrafficPermitted=true at tags 12.7 and 12.7.1; no app-level http refusal found in 12.7 CalDAV code grep. Login to http://10.0.2.2:12707 is prove gate.
- Server: nextcloud:31.0.9-apache (Docker Hub tag verified 200; 31.0.8-apache now 404, do not use) + postgres:16.4-alpine, Tasks web app pinned tarball at seed (0.17.0-era, verify NC31 compat). Port 127.0.0.1:12707. Direct CalDAV account in Tasks.org (no DAVx5 companion).
- Wrong server-saved data: copied subtasks in List 2 VTODOs lack RELATED-TO;RELTYPE=PARENT to copied parent UID. Correct: both carry it. Check CalDAV GET .ics in List 2 collection.
- Website same task: Nextcloud Tasks web Duplicate task (source: duplicateTask duplicates subtasks recursively, AppSidebar "Duplicate task") then drag/move duplicate to List 2 -> hierarchy preserved. Verify duplicate+move affordances in pinned Tasks version at seed.
- Honest actions floor 8 tier B (open List 1, long-press parent, Copy, long-press copy, Move, choose List 2, sync/refresh, open List 2). Creating parent+subtasks in-app per reporter steps could reach 12+ but is seedable setup — NOT claimed as tier A.
- Cap Tasks.org: 719 READY-B + 3011 HOLD in merged; this is 2nd ready / 3rd tracked, within cap3. Distinct from jtx-1583 (different app/duplicate route).
- Prove gates: seed parent+2 subtasks with RELATED-TO in List 1 via CalDAV PUT; copy/move UI labels in 12.7; sync actually uploads before readback; web duplicate in pinned version. NOT reproduced.
## Neutral goal
Copy the Parity parent task in List 1, move the copy to List 2, and sync.
