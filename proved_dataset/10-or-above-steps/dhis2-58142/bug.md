# dhis2-58142 — PROVEN (run 51773898856, verified 28 steps)

PROVEN: buggy AOC null/absent 3/3, fixed Parity Partner A 3/3, website right, second-route null/absent. See validation.md. Original screening notes below (historical, superseded where they say NOT PROVEN).

# dhis2-58142 — attribute option combination not stored, sync fails (HARNESS BUILT, NOT PROVEN)
- Report: https://community.dhis2.org/t/58142 (2024-04-15, ACoetzer1988, verbatim in bug-report.txt). Buggy Capture 2.9.1 (2.9.0 ok), persists on server 2.40.3; fixed 2.9.1.1 (ANDROAPP-6160 "Attribute option combo is not saved in events", SDK 1.9.1) + 3.0; reporter confirms fix.
- Wrong data: AOC (Implementing partner) not saved with the event; sync rejected with 'Valid attribute option combo must be specified since program does not have the default category combo' — server receives no event (or null AOC). Pack HOLD-A gate (missing-record vs wrong-value) is parent's call; harness canonicalizes both manifestations as wrong with detail distinguishing.
- Pair (official GitHub APKs, NOT downloaded): buggy 2.9.1 dhis2-v2.9.1.apk 78217055B -> fixed 2.9.1.1 dhis2-v2.9.1.1.apk 78217055B (identical size — sha256 MUST differ at download). Cleartext usesCleartextTraffic=true at both tags (screening).
- Server: dhis2/core:2.40.3 + postgis, blank DB, fixed-UID metadata seed (docker/seed.py, docker/seed.md). Port 127.0.0.1:12942.
- Website: web Capture same task, KILL-CHECK FIRST (mode=website): tracker AOC support needs Capture >=100.30; bundled version in 2.40.3 unverified offline. Selector absent or final != right kills; no API-oracle substitution.
- Check: GET /api/tracker/events attributeOptionCombo + event presence (check.json).
- Actions ~20 full incl. login (pack estimate; verified from locked run): server URL, username, password, Log in, program, search name, search, register, org unit, confirm, date accept, last name, age, village, partner selector, Partner A, save enrollment, add event, 4 DEs, Complete, sync. Second route: AOC after DEs.
- NOT reproduced/proven. Harness only; parent handles push/dispatch.
## Neutral goal
Register/enroll and complete the seeded tracker event with the specified attribute option combination, save and sync.
## Saved data
Buggy: AOC missing locally, sync rejected, no server event. Correct (fixed+website): event with specified AOC.
