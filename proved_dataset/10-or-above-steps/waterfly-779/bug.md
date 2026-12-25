# waterfly-779 — READY-B, NOT YET RUN
- Issue: https://github.com/dreautall/waterfly-iii/issues/779 (2026-05, app 1.2.0-beta.4+607, Firefly III v6.6.2, Europe/Oslo UTC+2). Report body ~97 words (short) + diagnostic comments.
- App: Waterfly III (`com.dreautall.waterflyiii`). Fix: maintainer commit "fix TZ handling with new database" closing the issue; no PR number found in screening. Cap: 413+795 counted, 265 freed its slot (A2), so this would be 3/3.
- Journey: 13 honest actions; bug is the *default* date/time, so the form must be saved without editing date/time.
## Bug
With device TZ Europe/Oslo, new-transaction form defaults to UTC (2h behind local in summer); saving as-is stores the wrong timestamp server-side. Website defaults to server/local time correctly.
## App steps (bug step marked)
1. Set emulator TZ Europe/Oslo, fixed clock. 2. Sign in to http://10.0.2.2:12913 with seeded PAT. 3. Tap add transaction. 4. Type description "Parity Oslo shop". 5. Enter amount 42.50. 6. Pick source Parity Checking. 7. Pick destination Parity Store. 8. Pick category Parity Food. 9. Pick budget Parity Monthly. 10. Add tag parity-779. 11. Add note "oslo tz". 12. **BUG STEP: save without touching default date/time.** 13. Open saved transaction in list.
## Website steps
Firefly web, same fields, accept default date/time, save; timestamp equals local/server time.
## Saved data
- Right: split `date` = local time at save (Europe/Oslo offset). Wrong: `date` = UTC wall time, 2h earlier (summer) / 1h (winter).
## Neutral goal
"Record a 42.50 withdrawal 'Parity Oslo shop' from Parity Checking to Parity Store, category Parity Food, budget Parity Monthly, tag parity-779, note 'oslo tz', at the current time."
## Status / blockers
NOT YET RUN. HOLD: (1) short report; (2) before APK is a beta (1.2.0-beta.4) — official x86_64 asset for that beta and first fixed release (1.2.0 stable? 1.2.1?) unverified; F-Droid lists 1.2.0 (vc6271-6273) and 1.2.1 (vc41021-41023) but whether 1.2.0 already contains the TZ fix is unknown — if it does, no buggy official APK pair exists; (3) "current time" journey needs fixed emulator clock + same-clock website run for determinism; (4) cleartext cited for later Waterfly versions (usesCleartextTraffic in 795 pack), not source-verified at beta tag. Cheapest unlock: check 1.2.0 release notes/date vs fix commit date.
