# etar-1904 — PROVEN

Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51715324106

- Buggy (Etar 1.0.49, F-Droid archive ws.xsoh.etar_49.apk) 3/3 wrong:
  event "Dentist" with Aug 20, 2026 selected in the date picker saved to
  Nextcloud via DAVx5 4.4.3.2-ose with DTSTART_date 2026-08-19 (one day early).
- Fixed (Etar 1.0.50, ws.xsoh.etar_50.apk) 3/3 right: DTSTART_date 2026-08-20.
- Second route (buggy) wrong: DTSTART_date 2026-08-19.
- Website (Nextcloud 31.0.8 + Calendar, create "Dentist" 2026-08-20
  10:00-11:00 in Personal) right: DTSTART_date 2026-08-20.
- Emulator timezone pinned America/New_York (negative offset; bug is
  timezone-dependent per issue thread).

Oracle: CalDAV VEVENT DTSTART date read back from Nextcloud server.
Verified steps: floor 19 full agent actions excluding 4 month-navigation
taps in the picker (23 locked actions including them): DAVx5 onboarding
Next x4, entry tap, Generic-login Continue, type Base URL, type user name,
type password, tap Login, tap Finish, enable Personal collection, tap
Sync now (13); Etar new event, type title "Dentist", tap start date,
pick day 20, tap picker OK, tap save/DONE (6).
Screenshots in evidence/screenshots/ (buggy-1-before-save shows
Aug 20, 2026 selected; server saved 2026-08-19).
