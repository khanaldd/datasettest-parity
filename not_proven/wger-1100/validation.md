# Validation — NOT PROVEN (website oracle infeasible)

- Case: wger-1100
- App bug reproduced in explore: slot-entry kg, profile lb, pick lb in entry options, save -> {weight:100.00, weight_unit:kg} (run 51747821878).
- Website oracle fails under identical seed: web add-logs has no weight-unit selector on wger server 2.4 or 2.5; unit derives from slot-entry. Profile lb + slot kg -> website saves kg (runs 51746990543, 51756390426).
- Slot-entry lb seed: website saves lb (51749312853) but buggy app also saves lb (51749322165); kg->lb option-change sequence also ends lb (51754154332). No identical-seed shape yields buggy wrong + website right.
- Therefore no locked buggy3/fixed3/website/second verdict was run; not proven, oracle-infeasible. API-oracle substitution not used.
- Explore actions incl. login: 16 counted (custom server, server/user/password, login, routine, detail, Day 1, Start, next page, units switch, weight-unit selector + retry, lb, Save).
