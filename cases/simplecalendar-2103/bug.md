# simplecalendar-2103 — READY-A ready-to-prove (NOT PROVEN, NOT YET RUN)

- Report: https://github.com/SimpleMobileTools/Simple-Calendar/issues/2103
  (2023-06-06, 251w verbatim in bug-report.txt), Simple Calendar Pro
  6.21.9 F-Droid, CalDAV-synced calendar.
- Screening: `~/workspace/parity-better-staging-A/LEDGER.md` verdict
  **CLOSES-WITH-KILL-CHECK** (2026-12-23). Samarg delegated better
  datasets; parent handles promotion counts/push/dispatch. Distinct-app
  cap framing: Simple 976+571+2103 = 3/3 exactly.
- Wrong server data: Mon–Fri 14:00 series "pick up kids from school";
  Tue occurrence → 17:00 selected-only; Wed occurrence deleted
  selected-only; then series start 14:00→16:00 all/future **anchored at
  the first (Mon) occurrence** recreates 16:00 occurrences on Tue and
  Wed on the CalDAV server (EXDATE/exception forgotten or unshifted).
  Right: master Mon 16:00 RRULE BYDAY=MO,TU,WE,TH,FR, EXDATE Wed 16:00,
  exception RECURRENCE-ID Tue 16:00 / DTSTART Tue 17:00, no Tue/Wed
  16:00 occurrence. Readback: CalDAV GET, expanded Mon–Fri occurrences
  (check.json / case.json right+wrong, weekday-relative).
- App fix: PR #2093 merge b476e71e (2023-06-08) incl. 24713a83 "Fixed
  recurring event repetition exception issue"; maintainer close comment
  2023-06-19. Buggy 6.21.9 (reported, last before fix), first fixed
  6.22.0 (2023-06-29).
- Website oracle: Nextcloud Calendar web, same sequence, series edit
  anchored at Mon occurrence with **"Update this and all future"**
  (no "all events" button in NC web; master-anchored this-and-all-future
  is the equivalent — anchoring at Thu splits the series and leaves Mon
  14:00, which is NOT the right-data). Scope buttons at Calendar 5.5.24
  source-verified in screening ("Update this occurrence" / "Update this
  and all future" / "Delete this occurrence").
- **Hard website-first kill-check:** dispatch mode=website before any
  APK arm. Kill (stop, no buggy/fixed, no API-oracle substitution) if a
  scope button is absent, Tue/Wed 16:00 recreated, EXDATE/RECURRENCE-ID
  left unshifted at 14:00, or series splits to a new UID leaving Mon
  14:00. Website script enforces: nonzero exit + `KILL-CHECK FAILED` +
  `evidence/kill-check.json`.
- Server: nextcloud:31.0.8-apache, port 10300 (free in prove cases),
  Calendar app **5.5.24 pin enforced at seed** (docker/seed.md).
  Companion DAVx5 4.4.3.2-ose via COMPANION_APK (cleartext=true at exact
  tag, screening-verified) to http://10.0.2.2:10300. TZ UTC pinned
  app+server+web. Dates: first Monday >= 14 days out, derived in harness.
- Second route (buggy): same journey, final series edit from the **Thu**
  occurrence with **"Update all occurrences"** scope. If the app offers
  no all-occurrences scope there, harness falls back to Thu
  this-and-all-future and logs `SECOND-ROUTE FALLBACK` loudly — that
  outcome (Mon stays 14:00) is a legitimate route difference, not bug
  evidence; parent must judge before counting route-dependence.
- Prove-time gates still open: APK pair + DAVx5 SHA-256/signer/x86_64
  at download (in-runner), NC image digest record, Calendar tarball URL
  if appstore does not serve exactly 5.5.24, app UI labels (explore run
  dumps every screen).

## Post-sign-in actions (floor 20 / ceil 24, tier A; NOT a >20 floor)
Excl. login/setup/seed/sync/readback; time-picker sub-taps = 1 field action.
1 tap new event; 2 type title; 3 set start date (Mon); 4 set start 14:00;
5 tap repeat; 6 select weekly/custom; 7–11 tap Mon Tue Wed Thu Fri
(Mon may be preselected, floor −1); 12 confirm repeat; 13 save;
14 tap Tue occurrence; 15 tap edit; 16 set 17:00; 17 save;
18 scope selected-only+confirm; 19 tap Wed occurrence; 20 tap delete;
21 scope selected-only+confirm; 22 tap Mon occurrence+edit;
23 set 16:00; 24 save + scope all/future+confirm.
BUG STEP = final series edit (restores Tue/Wed 16:00).

## Neutral goal
Create a Mon–Fri 14:00 recurring event "pick up kids from school";
change next Tuesday to 17:00 for that date only; delete next Wednesday
for that date only; then change the series start to 16:00 for all
occurrences.
