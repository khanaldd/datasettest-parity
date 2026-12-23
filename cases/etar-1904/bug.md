# etar-1904 — HOLD (not proven)
> Status update (AU5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.

- Issue: https://github.com/Etar-Group/Etar-Calendar/issues/1904 (opened 2025-07-18, closed 2025-07-23)
- App: Etar Calendar (ws.xsoh.etar), F-Droid. Buggy 1.0.49 (reported; regression vs 1.0.48) -> fixed 1.0.50 (2025-07-23).
- Fix evidence: PR #1909 "fix datePicker returns incorrect date" cross-referenced 2025-07-19; users confirmed fix APK; 1.0.50 released day issue closed.
- Report length: 140 words (below 150 preference, clear; screenshots in original).
- Server: Nextcloud Calendar via CalDAV. Exact contemporary Nextcloud tag UNVERIFIED (compose pins 31.0.8-apache as draft, verify).
- Cap/scope: calendar, PM-adjacent; prior ledger notes existing etar cases (2019/2197) — cap count to confirm before proving.
- Actions: 15 honest app actions below (medium), plus DAVx5 account setup (second app).

## Blockers
1. Two-app chain: Etar has no sync; DAVx5 must sync CalDAV to Nextcloud. Cleartext http://10.0.2.2 depends on DAVx5 config, unverified.
2. Wrong date is visible in editor field before save — an agent may notice/correct; parity value weaker.
3. Timezone conditions disputed in comments (some could not reproduce); pin emulator TZ (e.g. America/New_York) and verify determinism.
4. F-Droid archive APK URLs/signer/x86_64 unverified (no GitHub release assets).

## Neutral goal
Create a calendar event titled "Dentist" on a chosen future date at 10:00-11:00 in the synced calendar.

## App steps (bug step marked)
1. (Setup, second app) Configure DAVx5 CalDAV account http://10.0.2.2:12804, sync calendar.
2. Open Etar, confirm synced calendar visible.
3. Tap new event (+).
4. Type title "Dentist".
5. Tap calendar selector, choose synced calendar.
6. Tap start date field.
7. Select chosen future date in picker. **<- BUG STEP: buggy app sets start date to day before selected**
8. Confirm picker.
9. Set start time 10:00.
10. Set end time 11:00.
11. Add location "Clinic".
12. Tap save.
13. Navigate to chosen date in calendar view.
14. Open event, read date.
15. Force DAVx5 sync, then query CalDAV/API (check.json).

## Website steps
Nextcloud Calendar web UI: create "Dentist" on same date 10:00-11:00 in same calendar, save, reopen, read date.

## Saved-data expectation
Right: DTSTART on chosen date 10:00. Wrong (buggy): DTSTART one day earlier.

Status: NOT YET RUN

## Resolution g2 (2026-12-22)
See RESOLUTION-g2.md for verdict and evidence. Screening only; NOT PROVEN, nothing downloaded/run.
## RESOLUTION-H2 (2026-12-22) — see ../RESOLUTION-H2.md
Verdict: HOLD stands, narrowed. DAVx5 cleartext resolved by pinning DAVx5 4.4.3.2-ose (jtx-1815 verified base-config cleartext=true, GitHub asset 16.3MB). Still blocking: Etar 49/50 archive pair evidence, NC tag + Calendar app pin, recount 10-12 borderline (A4C 9-10 vs g2 12). Screening only, NOT PROVEN, nothing downloaded/run.

## AT1 (2026-12-22) — READY-B floor10/ceiling12
Archive HEAD 200 _49/_50 both 7,694,329B; PR1909->v1.0.50 first-fixed; DAVx5 4.4.3.2-ose NSC cleartext exact; NC31.0.8-apache Hub digest pinned + Calendar5.5.24 seed pin; cap existing2019+2197+1904=3/3 FULL. See ../LEDGER-AT1.md. NOT PROVEN.
