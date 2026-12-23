# Seed — simplecalendar-2103 (ready-to-prove, NOT YET RUN, NOT PROVEN)

- Host http://127.0.0.1:10300; emulator http://10.0.2.2:10300. Port 10300
  checked free across prove cases 2026-12-23 (prove ports start at 12000).
- Made-up account only: admin/user `parity` (compose auto-install,
  password = harness common.py made-up default; env override PARITY_PASS
  would break compose match — do not override for this case).
- Seed/reset per harness `seed()` before every arm (buggy x3, fixed x3,
  second-route, website), in this order:
  1. `nc_client` (wait status.php, web-installer fallback) as `parity`.
  2. Calendar app pin **5.5.24** enforced fail-closed:
     `enable_app(calendar)` (appstore latest-compatible first), then
     `occ app:list` version check via docker exec (nc_common.occ
     precedent: deck/notes/talk). If version != 5.5.24, pinned tarball
     fallback inside container as www-data: download
     `$CALENDAR_TARBALL_URL` (default
     https://github.com/nextcloud-releases/calendar/releases/download/v5.5.24/calendar.tar.gz
     — **URL unverified offline, no download was made building this pack**;
     override env if the asset path differs), extract to
     `custom_apps/`, `occ app:enable calendar`, re-check `occ app:list`.
     Still != 5.5.24 => seed raises; do not run arms on an unpinned
     Calendar. Version recorded to `evidence/calendar-version.json`.
     Note: `occ app:install` has no version argument, hence tarball route.
  3. Trusted domains 127.0.0.1 + 10.0.2.2 (compose + occ re-assert),
     user timezone UTC (`occ user:setting parity core timezone UTC`,
     best-effort logged).
  4. MKCALENDAR `personal` (display `Personal`, VEVENT only; 405 exists
     = ok), delete every event whose ICS contains the case title
     (reset between runs; fresh app+DAVx5 install per arm too).
- Timezone pin: **UTC everywhere** — emulator
  (`persist.sys.timezone` + `settings put global time_zone` + alarm
  service call, etar-1904 pattern; 24h clock), NC user timezone,
  Playwright `timezone_id="UTC"`. Event times 14:00/16:00/17:00 are UTC
  wall times; CalDAV readback parses wall time (TZID/Z/floating) so the
  canonical occurrence string is timezone-label independent.
- Deterministic dates: target Monday = first Monday >= 14 days after run
  date (computed in harness, weekday asserted); Tue/Wed/Thu derived.
  Canonical verdict state is weekday-relative, so case.json right/wrong
  hold on any run date.
- DAVx5 companion 4.4.3.2-ose via COMPANION_APK, account
  http://10.0.2.2:10300/remote.php/dav, collection `Personal` enabled,
  bounded sync polling after each journey step.
- **Kill-check order: dispatch mode=website FIRST.** Website script
  fails loudly (nonzero, `KILL-CHECK FAILED` log,
  `evidence/kill-check.json`) if the occurrence-scope buttons are
  absent at Calendar 5.5.24 or final CalDAV state != right. On kill:
  stop, no APK arms, no API-oracle substitution (screening ledger §1).
