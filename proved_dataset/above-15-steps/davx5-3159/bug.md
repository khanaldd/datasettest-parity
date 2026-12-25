# davx5-3159 — HOLD-B (A-floor unproven) — NOT PROVEN, screening only

Verdict: HOLD-B. No ruling assumed. Blockers/gates below; all other gates evidenced.
App under test: DAVx5 (direct CalDAV protocol client), cap 1/3 (no prior DAVx5 case; prior packs used it only as pinned companion).
Companion editor: Etar or Fossify Calendar (reporter verified both, same result). GATE: companion-cap counting — Etar tracked 3/3 and Fossify Calendar tracked in merged pool; if parent counts companion against cap, this pack is cap-blocked. Companion APK version/signer/x86_64 UNKNOWN-labelled, pin at seed.
Bug: event 2026-12-19 18:00-19:00 America/Costa_Rica (UTC-6) created in companion, DAVx5 4.5.22-ose PUTs DTSTART;TZID=America/Costa_Rica:20261219T190000 / DTEND ...T200000 (+1h, UTC-5 serialization). Fixed 4.5.23-ose maintainer-confirmed on issue.
Wrong server data: CalDAV .ics DTSTART/DTEND wall time 19:00/20:00 vs entered 18:00/19:00, API-visible via CalDAV GET / Nextcloud Calendar. Website same task: create same event in Nextcloud Calendar web UI, stores 18:00/19:00 America/Costa_Rica.
Deterministic: device+calendar TZ pinned America/Costa_Rica, fixed date/time, no timing/race. GATE: prove date — report date 2026-12-19 may be past at prove time; past-event creation in companion + sync must be confirmed, else same month/day future year (VTIMEZONE logic is post-1992-transition, date-independent in report).
Actions (post-sign-in, companion editor; DAVx5 account setup/sign-in and sync trigger NOT counted): 1 tap create, 2 tap title field, 3 type title, 4 tap start date, 5 select day, 6 confirm date picker, 7 tap start time, 8 set 18:00, 9 confirm, 10 tap end time, 11 set 19:00, 12 confirm, 13 save. Floor 10 if pickers collapse confirms; tier B labelled, A only if device recount >=12 genuine. No optional fields counted.
Cleartext: exact tags v4.5.22-ose and v4.5.23-ose core/src/main/res/xml/network_security_config.xml base-config cleartextTrafficPermitted=true, manifest android:networkSecurityConfig=@xml/network_security_config (fetched raw at both tags 2026-12-22). Plain http://10.0.2.2:11200.
APK pair: official GitHub release assets, single universal APK each (see apk-before/after.txt); x86_64 native-lib absence + signer UNKNOWN-labelled prove gates.
Server: Nextcloud 32.0.10-apache (pin precedent kashcal-292) + Calendar app version UNKNOWN-labelled pin at seed via tarball+occ; made-up test account only.
Cap incl existing dataset: DAVx5 1/3. Dedupe: no davx5 case in merged MASTER-INDEX (224 cases checked).
