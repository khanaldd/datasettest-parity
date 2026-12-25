# AUDIT wger-1197 — re-verification 2026-12-24 (parent-directed attempt)
Ranked blocker was "iPhone report, no fix/pair, cleartext gate" (H1 REJECT).
Re-checked from evidence, not assumed:
- Fix exists: timeline closed-by commit 814c1cb9159cddbfa98747671f496934d57848de
  "Properly handle localized inputs in the goal macros widget / Closes #1197"
  + de-locale widget test. H1 missed it (timeline fetch 403 then).
- Pair exists: 1.11.0 (reported, fix absent) -> 2.0.0 (first stable after,
  fix contained, compare ahead 400/behind 0), official app-release.apk both.
- Cleartext: config lacks cleartextTrafficPermitted at both tags; http ^1.6.0
  dart:io both tags; wger-990/1084 login over http://10.0.2.2 worked in CI.
  Still verified live in explore for this pair/server.
- Server: 2.6.0 stable digest-pinned + PowerSync (app 2.0 requirement);
  reporter server 2.6.0a2. Website oracle: kill-check first (mode=website).
- Shape/cap/label gates waived by parent direction for this attempt;
  technical gates (pair/cleartext/server/oracle/wrong-data) not waived.
NOT PROVEN until locked buggy x3 / fixed x3 / website / second-route verdict.
