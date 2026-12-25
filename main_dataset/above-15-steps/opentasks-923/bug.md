# opentasks-923 — completed/ending time shifted by TZ offset, synced wrong to server (READY-B candidate, screening only, NOT PROVEN)
- Issue: https://github.com/dmfs/opentasks/issues/923 (2020-02-24, 114w verbatim user report, app 1.2.4 F-Droid, Germany GMT+01/+02)
- Wrong server data: task ending/completed time set 20:00 in editor is stored/synced as 22:00 (+2h CEST; +1h CET in first report). Reporter screenshot 05-server confirms server value wrong; maintainer reproduced 2020-03-31.
- Fix (app): commit d31a19184a 2020-03-31 "Make completion date honor the time zone, fixes #923 (#928)". First release after fix: 1.3.0 (2021-02-10 tag / archive 2021-02-21); 1.2.4 is last before. Compare 1.2.4...1.3.0 ahead 16 commits.
- Pair: org.dmfs.tasks 1.2.4 vc80100 3M -> 1.3.0 vc80800 3M, F-Droid archive (ftp.lysator.liu.se/pub/fdroid/archive/org.dmfs.tasks_80100.apk / _80800.apk; metadata only, NOT downloaded). ABI: no nativecode seen in archive listing — verify universal/x86_64 + same signer at download (prove gate).
- Companion sync: OpenTasks is editor/provider only; DAVx5 (at.bitfire.davdroid) syncs VTODO to Nextcloud CalDAV. Same companion both arms; pin DAVx5 4.4.3.2-ose (cleartext base-config resolved in merged etar/jtx screening) or re-verify exact tag. OpenTasks itself makes no network connection, so cleartext gate sits on companion: http://10.0.2.2:9621 account setup prove-gate.
- Website same task: Nextcloud Tasks web — completion-date editing only added in Tasks 0.17.0 (2025-10-22, "Allow editing completion date #2686"; info.xml NC31-33). Server pin nextcloud:31.0.8-apache@sha256:92bc503e... + Tasks 0.17.0 tarball pinned at seed. Web: set same task completed 20:00 Europe/Berlin -> server COMPLETED correct UTC. Verify web editor exposes time (not date only) at seed; if date-only, HOLD/reject.
- Determinism: pin device+server TZ Europe/Berlin, use a fixed date in CEST (offset +2) so wrong = +2h exactly; record date. Force DAVx5 sync, wait, CalDAV GET readback. No repeat padding.
- Cap/dedupe: OpenTasks tracked in merged = 839/975 both REJECT, so 0 ready/hold; this is 1/3. DAVx5-related: jtx-1815 READY uses DAVx5 companion — careful, parent ruling if companion counts. Not in merged MASTER (146) / REJECTED searched. Distinct cause from opentasks-839 (CATEGORIES) and 224 (display-only, rejected in ledger).
- Honest actions ~11 tier B (floor 10, ceiling 13 if date+time pickers separate; recount on device, do not pad to A): below.
## App steps (post-sign-in; account/DAVx5 setup excluded)
1. Tap add task in synced list
2. Type title "Parity completed task"
3. Tap start/beginning field
4. Set start date (fixed CEST date)
5. Set start time 19:00 / confirm picker
6. Save task
7. Open task, tap edit
8. Tap ending/completed field
9. Set completed time 20:00 same date / confirm
10. Save
11. Trigger DAVx5 sync (count only if manual sync required)
## Website steps
Nextcloud Tasks web: open/create same-named task, set start 19:00 and completion date/time 20:00 same fixed date, save.
## Saved data
Buggy: server VTODO COMPLETED = 22:00 Berlin (=20:00Z in CEST). Correct: COMPLETED = 20:00 Berlin (=18:00Z). Check via CalDAV GET .ics.
## Neutral goal (no failure hint)
Create the task "Parity completed task" starting 19:00 and completed 20:00 on the date in the task instructions, then sync.
