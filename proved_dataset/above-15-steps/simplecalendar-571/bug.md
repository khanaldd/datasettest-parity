# simplecalendar-571 — PROVEN
- Report: https://github.com/SimpleMobileTools/Simple-Calendar/issues/571 (2018-08-01), Simple Calendar 4.1.2, reproducible consistently. Verbatim in bug-report.txt.
- Wrong server data: create Event A in Green (CalDAV) calendar, Event B in Red calendar, open Edit on A (shows Green), save unchanged -> A is saved into Red calendar on server. Right = A stays in Green. Readback: CalDAV GET Event A in Green vs Red collections.
- Pair gate DECIDED from fix commits: 7a618de2 "fix #571, make sure caldav synced events are saved in proper calendar" (2018-09-07, in 4.2.0) changes saveEvent source from `CALDAV-${config.lastUsedCaldavCalendarId}` to `CALDAV-$mEventCalendarId` (event's own calendar) — that fully fixes the server-data move. 6a783df2 (2018-10-24, in 5.1.0) only also fixes local eventType derivation from lastUsed, so 5.0.1 already stays Green on server. Pair is therefore last-buggy 4.1.3 (5886694B) -> first-fixed 4.2.0 (5929033B), GitHub release assets, NOT 5.0.1->5.1.0.
- Website: Nextcloud Calendar web (NC 31.0.8) create A Green, B Red, edit A save unchanged, stays Green. Kill-check passed (51715951985). Locked full run 51730293759.
- Companion DAVx5 4.4.3.2-ose cleartext http://10.0.2.2:10301. Seed Green/Red calendars.
- Cap gate: authorized this batch (Samarg top-down proving); technical gates must work.
## Journey (agent actions, full count incl. login/navigation/scroll; harness seeding/API excluded)
DAVx5 login + app CalDAV enable are setup in harness; counted journey enumerated in validation.md from locked run.
Create A: tap New Event, type "Event A", scroll to calendar, tap calendar, select Green, tap Save. Create B likewise Red. Edit A: tap Search, type "Event A", tap result, (Edit if detail), scroll to calendar (shows Green), scroll back, tap Save unchanged.
## Neutral goal
Create "Event A" in the Green calendar and "Event B" in the Red calendar; then open Event A for editing, check its calendar shows Green, and save it without changes.
