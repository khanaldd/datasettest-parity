# Validation — NOT_PROVEN

- Case: waterfly-795
- Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51618346031
- Date (UTC): 2026-12-24
- Counts: buggy_wrong 0/3, fixed_right 3/3, website_right true, second-route saved right
- Buggy APK: Waterfly III v1.2.1 app-x86_64-release.apk (pinned in case.json)
- Fixed APK: Waterfly III v1.3.0 app-x86_64-release.apk (pinned in case.json)
- Server: fireflyiii/core:version-6.7.3 (docker/compose.yml), made-up accounts only

## Result

Every arm saved the RIGHT server data via API readback
(`GET /api/v1/transactions`, split description "Parity D795 weekly shop"):

| run | after (API) |
|---|---|
| buggy-1/2/3 | budget_name "Parity Monthly Food", amount "42.50", source "Parity Cash Wallet", destination "Parity Groceries Store", category "Parity Food" |
| fixed-1/2/3 | same right data |
| second-route (budget selected on default source, source switched last) | same right data |
| website | same right data |

Predicted wrong data was budget_name null with all other fields equal.
Buggy saved budget_name "Parity Monthly Food" 3/3, so buggy_wrong = 0/3.
Strict verdict: NOT_PROVEN. Not counted as proved; no proved_dataset,
main_dataset or 10-or-above-steps copy.

## Route variants tried before the locked full run

- Account-detail entry, switch source before destination/category:
  buggy explore 51561805876 saved budget right (7 form fields throughout).
- Dashboard Add Transaction, switch before destination/category:
  buggy explore 51612842048 saved budget right. No default-account
  setting exists in v1.2.1 Settings (dumped in that run); source starts
  empty, budget field absent (6 fields) until an asset source is
  selected (7 fields), and switching to Parity Cash Wallet kept the
  budget field and dropdown ("Parity Monthly Food" listed).
- Dashboard Add Transaction, destination/category before switch
  (locked route): buggy explore 51615848961 and fixed explore
  51615853245 both saved budget right, identical form state
  (POST-SWITCH 7 fields, budget dropdown lists the budget).

Conclusion: the reported budget-empty/disappears behaviour does not
reproduce in the pinned buggy v1.2.1 against this seed/server. The bug
may postdate v1.2.1 (issue reported 2026-05-28, fix in the v1.3.0
transaction-overhaul line) or need conditions not in this pack; either
way it is not proven with the pinned before/after pair.

## Honest steps (locked journey)

Labelled 18; strict recount 15 assumed a prefilled default source.
Locked journey actually executed (source not prefilled, API readback):

1. Tap Add Transaction (dashboard)
2. Enter description "Parity D795 weekly shop"
3. Enter amount 42.50
4. Open source picker
5. Select Parity Default Checking
6. Open destination picker
7. Select Parity Groceries Store
8. Open category picker
9. Select Parity Food
10. Open source picker (switch)
11. Select Parity Cash Wallet
12. Open budget picker
13. Select Parity Monthly Food
14. Save
15. API readback of saved split

Verified steps: 15 (14 task actions + API readback; login/setup/seed
excluded). No date/tag/note steps in the locked harness journey.

Evidence: verdict.json in this folder; screenshots in
evidence/screenshots/; full UI dumps in the workflow artifact
evidence-waterfly-795-full-51618346031 linked from the run.
