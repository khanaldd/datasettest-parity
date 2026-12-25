# tasks-719 — completing CalDAV task leaves PERCENT-COMPLETE 0 on server (READY-B, screening only, NOT PROVEN)
- Issue: https://github.com/tasks/tasks/issues/719 (2018-06-09, 155w verbatim user report, version 6.0.6 F-Droid, Nextcloud sync)
- Wrong server data: completing task in app sets STATUS:COMPLETED but PERCENT-COMPLETE stays 0/absent in server ICS; completing in Nextcloud web UI sets PERCENT-COMPLETE:100 (reporter's screenshot rows 1 vs 2). Duplicate #748 (118w, ownCloud) closed into this.
- Fix (app): maintainer comment links commit 3880639f93126e2e822411fdaabb57a4400cf619 (2018-11-01, "Clear caldav status and progress when incompleting"; behavior: complete -> STATUS:COMPLETED + PERCENT-COMPLETE:100). Reporter confirmed fixed. Tag ancestry checked: 6.2 behind fix, 6.3/6.3.1 ahead; F-Droid archive has no 6.3, first-fixed archive = 6.3.1 (2018-11-10).
- Pair: org.tasks 6.0.6 vc534 5.9M -> 6.3.1 vc547 6M, F-Droid archive (ftp.lysator.liu.se/pub/fdroid/archive/org.tasks_534.apk / _547.apk; metadata only, NOT downloaded). ABI/signer verify universal/x86_64 at download (prove gate).
- HOLD gate #1 cleartext: Tasks.org direct CalDAV to http://10.0.2.2:9622 on exact tags 6.0.6/6.3.1 UNVERIFIED. Era targetSdk<28 default-allow is inference, not evidence; modern Tasks.org refuses http (merged tasks-3247). Same unresolved gate as merged tasks-636 HOLD-B. Resolve by manifest/networkSecurityConfig inspection at download + login prove-gate; if refused, REJECT (no https waiver).
- Website same task: Nextcloud Tasks web complete seeded task -> PERCENT-COMPLETE:100 (era-evidenced in report). Server pin nextcloud:31.0.8-apache@sha256:92bc503e... + Tasks app tarball pinned at seed (0.17.0 NC31-33 works; verify modern web still sets 100 at seed).
- Seed: VTODO with PERCENT-COMPLETE:0, STATUS:NEEDS-ACTION so wrong value is explicit 0, not merely absent. Deterministic, no TZ dependence.
- Cap/dedupe: Tasks.org tracked merged = tasks-636 HOLD-B (3023/3247 REJECT) -> this 2/3. Not in merged MASTER/REJECTED. Distinct from 636 (PRIORITY rewrite).
- Honest actions ~5 tier B: open list, open seeded task, tap complete/check, confirm if prompted, trigger sync if manual.
## Neutral goal (no failure hint)
Mark the task "Parity percent task" as completed and sync.
## Saved data
Buggy: server VTODO STATUS:COMPLETED + PERCENT-COMPLETE:0. Correct: STATUS:COMPLETED + PERCENT-COMPLETE:100. CalDAV GET readback.
