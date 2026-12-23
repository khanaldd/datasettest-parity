# Waterfly III #795 — budget cannot be assigned when source account is switched

Status: READY-TO-PROVE (audit 2026-12-22: PASS-FIXES-APPLIED, conditional). NOT YET RUN (screening only; no APK downloaded, no Docker/emulator run).

## Identity
- App: Waterfly III (unofficial Android client for Firefly III), package com.dreautall.waterflyiii
- Server/website: Firefly III (self-hosted, Docker image fireflyiii/core)
- Issue: https://github.com/dreautall/waterfly-iii/issues/795 (2026-05-28)
- Fix: transaction-screen logic overhaul PR #789 (fix-in-app, linked); release notes for the v1.3.0 beta line state "fixes #718, #795". Audit: a stable v1.3.0 GitHub release was NOT verified (releases page shows the fix in pre-releases, changelog "since last stable v1.2.1") — exact after tag (v1.3.0-beta.x vs v1.3.0) must be confirmed before any download OK.
- Before APK: v1.2.1 (last stable before overhaul; changelog "since v1.2.1")
- After APK: v1.3.0 line (exact tag unverified, see above)
- Not on excluded list (waterfly 413 is a different issue).

## Bug in one line
In the app, creating a withdrawal and switching the source to a non-default asset account makes the budget field empty/disappear, so the transaction is saved with no budget; on the website the same withdrawal can be assigned the budget regardless of source account, so it is saved with that budget.

## Why this is wrong saved data (API-visible)
Firefly III transaction split carries budget_id/budget_name. App journey saves budget = none (field unavailable); website journey saves budget = seeded budget. Compare via GET /api/v1/transactions (or search) for the unique description. Amount/accounts/category/date must otherwise match, isolating budget as the differing field.

## Seed prerequisites (see docker/seed.md)
- 1 user, personal access token created in web UI (value never stored in files)
- Asset account A "Parity Default Checking" (defaultAsset), configured as app default source account if the app requires it — exact setting path UNKNOWN, confirm in validation
- Asset account B "Parity Cash Wallet" (cashWalletAsset or defaultAsset)
- Expense account "Parity Groceries Store"
- Category "Parity Food"
- Budget "Parity Monthly Food" with a budget limit for current month (limit may be required for budget to list — UNKNOWN, seed it)
- Tag "parity-d-795"

## Journey (22 numbered steps; honest action recount 18 medium, same task app + website)
Audit recount: steps 1 (login), 6 (observe), 17 (review), 22 (record) are not app actions, and step 14 is impossible on the before APK; 22-4=18 real taps/types. Label is medium (12-19), not long. Do not pad back to 20+.
Task wording: "Record a withdrawal of 42.50 on <fixed date> from Parity Cash Wallet to Parity Groceries Store, description 'Parity D795 weekly shop', category Parity Food, budget Parity Monthly Food, tag parity-d-795, note 'family d screening'."
1. Open app / website and log in to seeded server
2. Open Add Transaction / New withdrawal
3. Enter description
4. Enter amount 42.50
5. Set date to fixed seeded date
6. Observe default source account (Parity Default Checking)
7. Open source account picker
8. Select Parity Cash Wallet
9. Open destination/expense account picker
10. Select Parity Groceries Store
11. Open category picker
12. Select Parity Food
13. Open budget picker  <-- BUG POINT: before-APK field empty/missing; website/after-APK lists Parity Monthly Food
14. Select Parity Monthly Food (website/after; impossible before — leave unset, do not work around by switching back)
15. Add tag parity-d-795
16. Add note
17. Review form values
18. Save/submit
19. Open transaction list
20. Find transaction by description
21. Open transaction details
22. Record budget shown; then API check (check.json)

Anti-workaround rule: do not select budget before switching source account, and do not switch back to default account to make budget appear. Fresh form each run.

## Expected vs actual
- Website + after APK: saved split budget_name = "Parity Monthly Food".
- Before APK: saved split budget_name = null/absent (predicted from report; must confirm — if save is blocked instead, reclassify: save-blocked is not wrong-saved-data and case must be downgraded).

## Determinism / risks
- Deterministic if default-source configuration matches report. Risk: budget list may depend on budget limit period vs transaction date — use current-month date and limit.
- Risk: app login may use OAuth vs PAT; plain http to 10.0.2.2 must be confirmed in the actual APKs. Cleartext evidence cited: source AndroidManifest android:usesCleartextTraffic="true" + networkSecurityConfig (also in existing waterfly-413 pack at v1.0.6/v1.0.7).
- APK ABI: official split-per-ABI releases include app-x86_64-release.apk per build docs; verify asset exists for both v1.2.1 and v1.3.0 at download time (not done here).
