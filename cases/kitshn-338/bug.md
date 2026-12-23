# kitshn (Tandoor client) #338 — 🐞 Tandoor Version 2.5.3 Support
> Status update (AU5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.

**Status: HOLD — NOT YET RUN (screening only, nothing proven)**

- Issue: https://github.com/kitshn-app/kitshn/issues/338
- Opened: 2026-02-19T21:57:07Z
- Fix: kitshn v2.0.5 release notes: 'Fixed parsing issues when creating shopping list items (#338)'; commit 'fix(commonMain/shopping): improved add method by creating food and unit directly without using ingredient-parser (resolved #338)' (releases page 2, screened 2026-12-22). First fixed version inferred v2.0.5 from release ordering (2.0.6 fixes #343 reported on 2.0.5; 2.0.7 dated 08 Mar) — confirm tag date at proof time.
- First fixed version: 2.0.5 (before: 2.0.4)
- Server version: v2.5.3 reported in issue
- Report word count: 65 (preferred 150+ — see blockers)
- Honest app action count: 14 (includes sign-in; bug-trigger step marked)
- Cap check: max 3/app incl. existing — kitshn existing #451, this would be #2; Untare has no existing dataset case known.

## Blockers
HOLD: (1) report ~55 words, below preferred 150+; (2) cleartext http://10.0.2.2 not yet source/manifest-verified for 2.0.4/2.0.5; (3) exact official APK asset URLs/sizes/signer for 2.0.4/2.0.5 pending (F-Droid lists x86_64 + 12 MiB + developer-signed only for recent 2.1.x); (4) first-fixed tag date to confirm.

## Neutral goal
Add the ingredient 'olive oil' (amount 2, unit tbsp) to the shopping list.

## App steps
1. Open app
2. Enter server http://10.0.2.2:12914
3. Tap connect/continue
4. Enter test username
5. Enter test password
6. Tap sign in
7. Open Shopping tab
8. Tap add/create shopping list entry
9. Type 'olive oil' in food/ingredient field
10. Select the 'olive oil' suggestion **<- BUG TRIGGER: name split, first part becomes unit, second part item**
11. Set amount 2
12. Set/select unit tbsp
13. Tap save/add
14. Open entry details to inspect saved food/unit

## Website steps
1. Sign in on Tandoor web
2. Open Shopping List
3. Add entry: food 'olive oil', amount 2, unit tbsp
4. Save; food name stays 'olive oil', unit stays 'tbsp'

## What gets saved
Buggy (expected, NOT YET RUN): shopping-list entry food name truncated to second word (e.g. 'oil') with unit overwritten by first word (e.g. 'olive'). Correct: food='olive oil', unit='tbsp', amount=2. Verify via Tandoor API shopping-list entry + food/unit objects (second table).

NOT YET RUN

## RESOLUTION g3 (2026-12-22) — HOLD, NOT READY, NOT YET RUN
- Verbatim re-checked: https://github.com/kitshn-app/kitshn/issues/338 — Android, app 2.0.4, server v2.5.3, single shopping-list ingredient name split (first part unit, second item).
- Honest post-sign-in recount: 7 (Shopping tab, add entry, type food, select suggestion [bug], amount, unit, save). Sign-in steps in pack do not count. Adding more ingredients is a repeat cycle; no genuine 12+ report task. 7 < 12.
- Cap: kitshn existing #451 + kitshn-191 + kitshn-338 = 3/3 (full, no breach, no fourth kitshn case).
- Other blockers remain: short report (61w), cleartext/APK pair for 2.0.4/2.0.5 unverified in pack (apk-*.txt empty), postgres image unpinned. => HOLD.
