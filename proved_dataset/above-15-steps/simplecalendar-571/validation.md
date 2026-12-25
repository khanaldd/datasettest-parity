# simplecalendar-571 — PROVEN

Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51730293759
Website kill-check: https://github.com/khanaldd/datasettest-parity/actions/runs/51715951985 (stays Green)
Explore: buggy https://github.com/khanaldd/datasettest-parity/actions/runs/51723339096 (moves Red),
fixed https://github.com/khanaldd/datasettest-parity/actions/runs/51725720951 (stays Green),
second-route list https://github.com/khanaldd/datasettest-parity/actions/runs/51728114381 (moves Red).

- Buggy (Simple Calendar 4.1.3) 3/3 wrong: create Event A in Green CalDAV
  calendar, Event B in Red, edit A (editor shows Green), save unchanged ->
  Event A moves to Red on the Nextcloud server.
- Fixed (4.2.0, contains 7a618de2) 3/3 right: Event A stays in Green.
- Website (Nextcloud 31.0.8 Calendar) right: Event A stays in Green.
- Second route (buggy, open Event A from Simple event list instead of
  search) wrong: Event A moves to Red (log: SECOND-ROUTE opened via list).
- Counts: {"buggy_wrong": "3/3", "fixed_right": "3/3", "website_right": true, "second_route_after": {"event_a_calendar": "Red"}}
- Pair gate: 7a618de2 in 4.2.0 changes saveEvent source from
  CALDAV-lastUsedCaldavCalendarId to CALDAV-mEventCalendarId, fully fixing
  the server-data move; 5.0.1 already stays Green on server, so the pair
  is 4.1.3 -> 4.2.0, not 5.0.1 -> 5.1.0. Companion DAVx5 4.4.3.2-ose,
  Nextcloud 31.0.8, port 10301. Cap gate authorized this batch by Samarg
  top-down proving; technical gates verified in CI.

Oracle: CalDAV GET of Event A in Green vs Red Nextcloud collections.
Verified steps: 36 full agent actions (etar-1904 counting style):
DAVx5 onboarding Next x4, Add account, Continue, type Base URL, type user
name, type password, tap Login, tap Finish, enable Green collection,
enable Red collection, tap Synchronize now (14); Simple Calendar overflow,
Settings, scroll, CalDAV sync, toggle Green, toggle Red, OK, back (8);
create A: New Event, type "Event A", tap calendar, select Green, Save (5);
create B likewise with Red (5); edit A: Search, type "Event A", tap result,
Save unchanged (4). Post-setup journey alone is 14 actions; harness
seeding/API readback/sync polls excluded.
Screenshots in evidence/screenshots/ (buggy-1-edit-a-opened shows Edit
Event with calendar Green; server then holds Event A in Red).

| run | before | after |
|---|---|---|
| buggy-1 | {"event_a_calendar": null} | {"event_a_calendar": "Red"} |
| buggy-2 | {"event_a_calendar": null} | {"event_a_calendar": "Red"} |
| buggy-3 | {"event_a_calendar": null} | {"event_a_calendar": "Red"} |
| fixed-1 | {"event_a_calendar": null} | {"event_a_calendar": "Green"} |
| fixed-2 | {"event_a_calendar": null} | {"event_a_calendar": "Green"} |
| fixed-3 | {"event_a_calendar": null} | {"event_a_calendar": "Green"} |
| second-route | {"event_a_calendar": null} | {"event_a_calendar": "Red"} |
| website | {"event_a_calendar": null} | {"event_a_calendar": "Green"} |
