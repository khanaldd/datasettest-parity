# waterfly-779 — PROVEN

Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51733728152

- Buggy (Waterfly III 1.2.0-beta.4, versionCode 6001) 3/3 wrong: default
  transaction time saved as UTC wall time with Europe/Oslo offset;
  raw split dates 2026-12-25T05:50/05:58/06:06+01:00,
  delta vs now -66.4/-65.9/-65.6 min (device TZ Europe/Oslo, CET).
- Fixed (Waterfly III 1.2.0, versionCode 6271) 3/3 right: raw
  07:13/07:21/07:28+01:00, delta -6.2/-5.7/-6.3 min (form-fill time).
- Second route (buggy, destination/category before source) wrong:
  raw 06:36+01:00, delta -66.0 min.
- Website (Firefly III 6.6.2, browser TZ Europe/Oslo, default
  date/time untouched) right: raw 07:42+01:00, delta -1.1 min.

Oracle: server split `date` instant vs now (right |delta|<=25 min,
wrong -150..-40 min). All arms: Parity Oslo shop 42.50, Parity
Checking -> Parity Store, category Parity Food, budget Parity
Monthly, note 'oslo tz', default date/time never touched.
Screenshots in evidence/screenshots/.

Full-agent steps (login included, one action each): tap HTTP 1,
tap URL field 2, type server URL 3, tap PAT field 4, type PAT 5,
tap Login 6, tap Add Transaction 7, tap title 8, type title 9,
tap amount 10, type 42.50 11, tap source 12, tap Parity Checking
13, tap destination 14, tap Parity Store 15, tap category 16,
tap Parity Food 17, tap budget 18, tap Parity Monthly 19,
tap notes 20, type 'oslo tz' 21, tap Save 22. Total 22.
