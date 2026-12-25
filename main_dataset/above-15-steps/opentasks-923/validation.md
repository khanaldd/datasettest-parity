# opentasks-923 — PROVEN

- Issue: https://github.com/dmfs/opentasks/issues/923 — completed time shifted by time-zone offset.
- Fix: d31a19184a "Make completion date honor the time zone, fixes #923 (#928)".
- Pair: org.dmfs.tasks 1.2.4 vc78500 (buggy) -> 1.3.0 vc80100 (fixed), F-Droid archive; companion DAVx5 4.4.3.2-ose both arms (OpenTasks is editor, DAVx5 syncs VTODO to Nextcloud CalDAV).
- Server: Nextcloud 31.0.8-apache, port 12606, calendar parity923 (VTODO, calendar-color set — null color crashes ViewTaskFragment ColorFieldAdapter).
- Conditions: device TZ Europe/Berlin, task TZ GMT+01:00 (Brussels), date 2026-07-15 (CEST), start 19:00, completed 20:00.
- Oracle: CalDAV VTODO COMPLETED. Wrong: 20:00Z (22:00 Berlin). Right: 18:00Z (20:00 Berlin).
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51778778862 (full)
- Verdict: PROVEN — buggy wrong 3/3, fixed right 3/3, website right, second route (quick-add) wrong 20:00Z.
- Full-agent steps: 21-26 floor (DAVx5 login/setup + sync, list, FAB, title, list pick, start/completed date+time pickers, save, sync; login included, repeats/scrolls stripped).
- Note: earlier pack pair vc80100/vc80800 was 1.3.0/1.3.1 (both fixed) and gave right values; corrected pair above.
