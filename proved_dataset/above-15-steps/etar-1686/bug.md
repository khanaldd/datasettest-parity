# etar-1686 — HOLD (tier-A claimed NOT established; floor 11, NOT PROVEN)

- Issue: https://github.com/Etar-Group/Etar-Calendar/issues/1686 (2024-06-22, closed 2024-06-27)
- Verbatim: bug-report.txt, 151 words. Reporter Etar 1.0.46 F-Droid.
- Fix: PR #1689 "include current calendar in selection when moving recurrence"
  merged 2024-06-27 a4394c6d65d51eb7b8cb4558a28b95b811ee9da1, body "fixes #1686".
  First-fixed release TBD (next release after 1.0.46, verify; do not assume).
- Bug: editing a yearly-recurring all-day event created in an OFFLINE calendar
  shows/selects an ONLINE calendar; saving moves/publishes it to the server
  calendar (wrong calendar_id / unexpected server event). Visible selector
  pre-save caveat.
- Cap: Etar tracked etar-1904 HOLD + this = 2/3 (existing-dataset etar cases
  noted in etar-1904 pack to confirm at merge).

## Honest action count (post-sign-in, floor 11 <12)
1 tap new event, 2 type title, 3 tap all-day, 4 tap recurrence,
5 select yearly, 6 save, 7 tap event, 8 tap edit, 9 tap "change all events",
10 (calendar selector already wrong — no tap), 11 save.
Date-picker taps only if a non-default date is required — report does not
require one, so not counted. Floor 11; tier A NOT established.

## Gates / blockers
- Pair x86_64: F-Droid archive 1.0.46 -> first-fixed TBD, signer/ABI unverified.
- Cleartext: Etar local; DAVx5 companion 4.4.3.2-ose cleartext resolved in
  merged H2 (pin that). Two-app chain.
- Docker: Nextcloud + Calendar era Jun-2024 pin TBD (compose draft port 9740,
  tag unverified). Offline calendar + one DAVx5-synced online calendar seed.
- Website oracle WEAK: NC Calendar web has no offline calendar; same task =
  edit yearly all-day event, calendar preserved. Equivalence ruling needed.
- Determinism: reported deterministic for yearly recurring; non-recurring OK.

## Expectation
Right: event stays offline, no server calendar object.
Wrong (buggy, after edit+save): event object in online/server calendar.
Check: CalDAV REPORT/GET calendar collection for title/UID (check.json).
Status: NOT YET RUN, screening only, nothing downloaded/run.

Merge audit Z (2026-12-22): see AUDIT.md — verdict/recount/cap corrections there govern over pack claims where they differ. NOT YET RUN, screening only.

## AT1 — REJECT
Pair46->47 evidenced (7,463,268B->7,512,763B, PR1689->v1.0.47) but cap would be 4th (2019+2197+1904=3/3) and NC web has no offline calendar (oracle collapse). No waivers granted. See ../LEDGER-AT1.md.
