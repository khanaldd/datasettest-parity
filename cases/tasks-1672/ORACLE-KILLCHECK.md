# tasks-1672 — ORACLE-IMPOSSIBLE / NOT PROVEN (website kill-check, 2026-12-25 UTC)

Verdict label: **NOT PROVEN — oracle-impossible (REJECT gate)**. Nothing
pushed to proved_dataset/ or main_dataset/. App arm never ran: the
website oracle gate failed first, per instructions. No API-oracle
substitute used; per-task tag editing on the website is a different
task/workaround, not a global tag rename.

## APK pair (resolved, CI size-verified, never installed)
- Fix commit 22a8f3a87e0abae6f343e10c3b982d54a725a599, authored
  2026-06-12; maintainer comment on issue 1672 2026-06-26.
- Compare API: fix...15.7.2 = behind 5 (no fix); fix...15.7.3 =
  ahead 36, behind 0 (contains fix). So last-buggy stable 15.7.2,
  first-fixed stable 15.7.3.
- Buggy: tasks-fdroid-15.7.2.apk, 27,146,895 bytes,
  sha256 fffc268b823851911aad1a4160e9b7a613606b2e1d396c8aef37800423533034,
  org.tasks vc150704 (CI aapt badging, run 51715898336).
- Fixed: tasks-fdroid-15.7.3.apk, 27,197,951 bytes,
  sha256 b4082c1c2b073c93f06aac49c3e11a56753fe3a2f318890451bdab6edd3612a1,
  org.tasks vc150708.
- Official source: github.com/tasks/tasks releases. Sizes matched
  case.json exactly in CI download step both runs.

## Source evidence (nextcloud/tasks, latest release v0.18.1 2026-06-29)
- Code search `renameTag`: 0 hits. `rename tag`: only CHANGELOG.md
  and src/store/calendars.js, where rename is `renameCalendar`
  (line 476) — calendars/lists, not tags.
- Tags exist only per task: src/components/AppSidebar/TagsItem.vue is
  a taggable NcSelect emitting addTag/setTags for the open task;
  src/models/task.js getTags()/set tags() read/write that one
  VTODO's CATEGORIES property. There is no global tag entity.
- CHANGELOG through 0.18.1: no tag-rename feature.

## CI website kill-check (NC 31.0.4 + Tasks app 0.18.1)
Runs (mode=website): 51715898336 (commit ea3a51a), 51716688725
(commit 7262aab, extra surfaces). Both completed success;
verdict.json NOT_PROVEN, website_right=false, buggy 0/0, fixed 0/0.
Seeded server state: "Test task" CATEGORIES:Test tag in list
parity1672. Enumerated surfaces (screenshots + oracle-evidence.json
in not_proven/tasks-1672/evidence/):
- Navigation: All/Current/parity1672/Add List…/Trash bin/Tasks
  settings. No Tags section or tag management.
- Task detail: tag is a per-task chip ("Test tag ×") with dropdown
  in the sidebar. Right-click on tag: no menu.
- Filter funnel: "Filter by tags / Reset filter" only.
- Task row menu: Add subtask / Duplicate task / Delete task.
- Detail overflow: Pin / Edit summary / Export / Duplicate task /
  Delete.
- List menu: Edit / Copy private link / Export / Delete (calendar).
- Tasks settings: default list + smart-collection visibility only.
- Rename controls anywhere in DOM: 0 (rename_affordances [],
  oracle_global_rename_found false).
- Server readback after: test_task_categories still "Test tag",
  another_task_categories null. The website cannot perform the
  rename step, so it cannot produce right data for this journey.

## Conclusion
Same-task website oracle is impossible at the latest NC Tasks
(0.18.1): global tag rename does not exist. Case stays REJECT /
not proven regardless of app behaviour. Revisit only if NC Tasks
ships global tag rename. Verified step count: none (no locked
journey ran; pack nominal 24 / audit core ~17 not verified).
