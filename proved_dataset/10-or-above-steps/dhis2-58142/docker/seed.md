# Seed — dhis2-58142 (PROVEN run 51773898856; see validation.md)

- Stack: `dhis2/core:2.40.3` (reporter-confirmed server era; tag in
  DHIS2 40.3.0 patch announcement) + `postgis/postgis:15-3.4`,
  `dhis.conf` mounted at `/opt/dhis2/dhis.conf` (DHIS2_HOME=/opt/dhis2,
  >=2.39 image layout), host `127.0.0.1:12942`, emulator
  `http://10.0.2.2:12942` (cleartext=true both APK tags, screening).
- Blank DB: DHIS2 creates `admin/district` + default category combo
  on first boot (minutes; seed waits 15 min on `/api/system/info`).
  No demo dump — a Sierra Leone dump would bury the case metadata.
- `seed.py` per arm (idempotent, fixed UIDs, CREATE_AND_UPDATE):
  org unit `Parity Org Unit`; ATTRIBUTE category
  `Implementing partner` (Parity Partner A/B) + non-default category
  combo on tracker program `Parity Tracker 58142`
  (WITH_REGISTRATION, OPEN); 4 mandatory TEI attributes
  (First/Last name, Age years, Village); stage `Parity Visit` with
  4 compulsory tracker DEs (Visit reason, Weight kg, Temperature,
  Visit notes); publicAccess `rwrw----` on shareable metadata.
- Verified fail-closed in seed: metadata import status, category
  option combos exist (maintenance `categoryOptionComboUpdate`,
  explicit COC import fallback), program→categoryCombo link, admin
  org-unit assignment (PUT user, JSON-Patch fallback, `/api/me`
  readback + auth recheck), per-arm reset (unique first name per
  arm; tracker DELETE import), before-state empty.
- Readback: `GET /api/tracker/events?program=...` filtered to the
  arm's TEI/enrollment; canonical `attribute_option_combo` =
  `Parity Partner A` (right) vs `null` (wrong: no event after sync
  rejection, or event with null AOC; detail distinguishes).
- Order: dispatch `mode=website` FIRST (kill-check: bundled web
  Capture in 2.40.3 must offer tracker AOC selection, Capture
  >=100.30 feature; selector absent or final != right = kill, no
  API substitution), then `explore`, then `full`
  (buggy x3, fixed x3, second-route AOC-after-DEs).
- APK pair sizes identical (78217055 B): sha256 must differ in the
  workflow download step or the pair is void; signer/x86_64 from
  badging. Package assumed `com.dhis2`, discovered at install.
