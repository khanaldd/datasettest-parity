# mealie-54 — Mealie Recipes Android meal-plan entry saves default servings, not selected
- Status: HOLD-A (not READY). NOT YET RUN. Screening only; nothing downloaded/run/proven.
- App: Walfrosch92/Mealie-Recipes-APP (first released 2025, Android APK on GitHub releases from 1.27.15), cap: Mealie client 0/3 in merged pool (Mealient/kitshn are different clients/servers), no dedupe hit.
- Issue #54 (200w verbatim, Android, server v3.31.0); fix in 1.27.16 release notes (quoted in bug-report.txt).
- Wrong server-saved field: meal-plan entry servings = 4 (recipe default) instead of selected 8. Exact API field name on GET /api/households/mealplans entry to pin at seed (expected `servings`, Mealie >=3.29); recipe's own recipeServings must stay 4 in all arms.
- Honest post-sign-in actions: 16 (floor 13 if servings stepper is a direct field / planner dialog pre-selects date+dinner; recount on device). Tier A if floor holds.
- Blockers: (1) feature-request label ruling; (2) website-correct unverified — Mealie web recipe page servings adjust + add-to-plan must be shown to carry 8 (release note implies parity intent, not proof); (3) x86_64 inside universal Flutter APK + signer continuity 1.27.15->1.27.16 unverified (no download); (4) exact mealplan servings API field + shopping-list add route in app dialog unverified; (5) cleartext: network_security_config cleartextTrafficPermitted=true at both tags (source-verified), dart:io http to 10.0.2.2 still to confirm at proof.

## Neutral goal
Plan the seeded "Parity Stew" (serves 4) for dinner on the seeded date for 8 servings so there are leftovers, add its ingredients to the "Parity Shopping" list, and leave the recipe itself serving 4.

## App steps (signed in, recipe seeded)
1. Tap Recipes tab
2. Tap "Parity Stew"
3. Tap servings + (4->5)
4. Tap servings + (5->6)
5. Tap servings + (6->7)
6. Tap servings + (7->8)
7. Tap overflow/menu
8. Tap "Add to meal plan"
9. Tap date field
10. Pick seeded date
11. Tap meal-type field
12. Tap Dinner
13. Tap Save/Confirm  <-- BUG STEP (entry saved with servings 4 on buggy)
14. Tap Meal plan tab
15. Tap the planned entry
16. Tap add-ingredients-to-shopping-list, choose "Parity Shopping", confirm (counted as one composite; split on device recount)

## Website steps
Open recipe, set servings 8, add to meal planner for seeded date/dinner, save, add ingredients to "Parity Shopping".

## Saved data
Buggy 1.27.15: mealplan entry servings=4. Fixed 1.27.16 + website (to verify): servings=8. Recipe recipeServings=4 all arms. Check GET /api/households/mealplans?start_date=<seeded>&end_date=<seeded> with seeded token from env only.
