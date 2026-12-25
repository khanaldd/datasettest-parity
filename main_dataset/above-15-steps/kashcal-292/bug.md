# kashcal-292 — READY-A — NOT YET RUN
- Issue: https://github.com/KashCal/KashCal/issues/292 (2026-07-08, closed 2026-07-11; reporter confirmed fix 2026-07-19)
- App: KashCal (org.onekash.kashcal), direct CalDAV (no DAVx5). Buggy v2026.07.06 (reported v2026.07.05; 07.06 is last pre-fix release) -> fixed v2026.07.11. Fix commit d2776e3f1f10c746590b0d3a90c687032087768c "moving an event to another calendar no longer drops title/note edits made in the same save. Closes #292" (PushStrategy/EventWriter + CalendarMoveWithEditIntegrationTest). Maintainer: WebDAV MOVE within same server succeeded, subsequent update step did not.
- Wrong server data: event lands in calendar 2 on Nextcloud but SUMMARY/DESCRIPTION remain "Room 1"/old note instead of edited "Room 2". Right: calendar 2 + Room 2 title/note.
- Cleartext exact tags: network_security_config.xml base-config cleartextTrafficPermitted="true" at BOTH v2026.07.06 and v2026.07.11 (raw fetch 2026-12-22, evidence/).
- APK pair official GitHub releases: KashCal-2026.07.06-release.apk 10775780B -> KashCal-2026.07.11-release.apk 10829465B. No abiFilters/splits in build.gradle.kts at either tag; F-Droid listing shows x86_64 among ABIs. Prove gate: verify x86_64 native libs + signer SHA-256 (README cert B0:47:...) in APKs after download approval.
- Docker: library/nextcloud:32.0.10-apache (tag verified on Docker Hub 2026-12-22), port 12505. Prove gates: pin Calendar server app version at seed; confirm NC Calendar web edit dialog allows calendar change + title/description in one save (website equivalence); seed two calendars cal1/cal2.
- Cap: KashCal 0 in merged pool172 -> 1/3.
- Actions honest post-sign-in core 13 (sync/verify excluded): 1 new event, 2 title Room 1, 3 open note field, 4 type note, 5 calendar selector, 6 choose cal1, 7 save, 8 open event, 9 edit, 10 calendar selector, 11 choose cal2, 12 retitle Room 2, 13 edit note, then save (14th). Tier A (>=12), not 20+.
- Website: Nextcloud Calendar web, same seeded event: edit, change calendar to cal2, retitle Room 2, edit description, save; expect cal2+Room 2.
- Check: CalDAV GET event from cal2 collection; SUMMARY/DESCRIPTION fields (check.json).
Status: NOT-YET-RUN. Screening only; nothing downloaded/run.
