# kitshn-352 — ignore_shopping foods preselected in add-to-shopping dialog, saved to list
> Status update (AU5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN); HOLD wording below is stale pack history.
- Status: HOLD-B (not READY, not proven). NOT-YET-RUN. Screening only; nothing downloaded/run.
- App: kitshn (kitshn-app/kitshn, Tandoor client). Issue #352 (107w, SHORT-CLEAR flagged), fix v2.0.9 release notes/commit (quoted in bug-report.txt). Buggy v2.0.8 (last before fix; issue filed 2026-03-16, v2.0.8 2026-03-27, fix v2.0.9 2026-04-03 — confirm bug present in 2.0.8 at proof).
- Wrong server-saved data: shopping-list entries created for foods with ignore_shopping=true (e.g. salt/water) that website/desktop leaves unselected. API-checkable: GET /api/shopping-list-entry/ food names.
- Website correct: report explicitly contrasts desktop/web (greyed out, not selected by default).
- Honest post-sign-in actions: 7 (tier B; no genuine 12+ route — deselecting each ignored item is the workaround, not the task, and repeats don't count).
- Blockers: (1) CAP RULING — merged records count kitshn 451+191+338=3/3, but 191 REJECT + 338 READY-B + 451 existing = 2/3 ready+existing; (2) short report 107w; (3) x86_64 inside android-release.apk + signer continuity unverified (no download); (4) network_security_config contents at both tags unfetched (manifest usesCleartextTraffic=true verified); (5) Tandoor server version unreported — pin 2.6.4 (kitshn 2.0.9 notes mark 2.6.1–2.6.4 mixed-compat; re-verify dialog behaviour on that server).

## Neutral goal
Add the ingredients of seeded "Parity Stew" to the shopping list for the seeded servings, accepting the dialog's default selection.

## App steps (signed in, recipe+foods seeded; salt & water ignore_shopping=true)
1. Tap Recipes
2. Tap "Parity Stew"
3. Tap overflow/menu
4. Tap add-to-shopping-list
5. Review dialog defaults (BUG: salt/water preselected on buggy)
6. Tap shopping-list selector, choose seeded list (if shown; else floor 6)
7. Tap Add/Confirm — BUG STEP: ignored foods saved as entries on buggy

## Website steps
Open recipe in Tandoor web, add ingredients to shopping list accepting defaults (ignored foods greyed/unselected), confirm.

## Saved data
Buggy 2.0.8: entries include salt+water. Fixed 2.0.9 + website: entries exclude ignore_shopping foods, include all others with seeded amounts/units. Check GET /api/shopping-list-entry/ (token from env only).
