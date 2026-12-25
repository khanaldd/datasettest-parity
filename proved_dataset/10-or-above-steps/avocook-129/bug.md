# avocook-129 — HOLD — NOT YET RUN

- Issue: https://github.com/Logarex/AvoCook/issues/129 (opened 2026-11-08, closed 2026-11-11)
- App: AvoCook (Nextcloud Cookbook other client; kitshn cap full is a different client, cap separate). Buggy 5.0.0 reported -> presumed first fixed 5.0.1 (2026-11-12; maintainer 2026-11-18: update available). Fix linkage by timing only — verify changelog/commit before proving.
- Server: Nextcloud sync enabled, version not reported ("pretty recent"). Docker library/nextcloud:31.0.4-apache placeholder exact tag (verified) + Cookbook server app to install/record; server pin is a blocker, not evidence.
- Report: 359 words, detailed steps. Inserting newline into a recipe step: after a few seconds recipe reloads, step truncated at newline, other unsaved edits (second ingredient) lost.
- Cap: AvoCook 0 existing -> 1/3.
- Actions: 16 honest app actions below.
- APK/cleartext: GitHub release AvoCook.apk 5.0.0 134,457,479 bytes / 5.0.1 134,792,572 bytes, single APK; x86_64 ABIs UNVERIFIED (Expo app, no ABI evidence in screening), cleartext http://10.0.2.2 UNVERIFIED from source (prior ledger noted explicit HTTP support in README; manifest not in repo).

## Blockers (why HOLD, not READY)
1. Determinism/timing: reload "after a few seconds", two variations reported (split vs lost) — must show deterministic truncation at proof or reject.
2. Fix release linkage (5.0.1) by timing only; x86_64 + cleartext unverified; server/Cookbook versions unreported.
3. Website equivalence unverified: Nextcloud Cookbook web edit of same step (newline handling) must be shown correct.

## Neutral goal
Edit a synced recipe: add a second ingredient and extend the first step with a second line, keeping both changes.

## App steps (bug step marked)
1. Open AvoCook, connect to http://10.0.2.2:9419 Nextcloud with made-up test account.
2. Open seeded recipe (1 ingredient, 1 step).
3. Tap edit.
4. Add second ingredient.
5. Type second ingredient name/amount.
6. Tap first step to edit.
7. Move cursor to end of step text.
8. Insert newline.
9. Type second line of step. **<- BUG STEP: recipe reloads, step truncated at newline, second ingredient lost**
10. Wait for reload to settle and read step text.
11. Read ingredient list.
12. Save recipe.
13. Reopen recipe.
14. Read steps again.
15. Read ingredients again.
16. Query Cookbook API (check.json) for recipe steps/ingredients.

## Website steps
Same seeded recipe in Nextcloud Cookbook web UI: add second ingredient, extend first step with second line (or second step if web model requires — record equivalence), save, read via API; expect both changes kept.

## Saved-data expectation
Right: step contains both lines (or equivalent two steps) and second ingredient present. Wrong (buggy): step truncated at newline and second ingredient missing server-side.

Status: NOT YET RUN

## Resolution G6 (2026-12-22, screening only)
- Verdict: **REJECT**. Words ~300, honest actions 10 (<12, no genuine report-task expansion; verification/reopen steps in pack are padding), port 9419.
- Determinism fails on report itself: reload 'after a few seconds', two variations (split vs lost edits) — timing-dependent, not deterministic 3/3 by construction. Fix linkage 5.0.0->5.0.1 still timing-only (tags v5.0.0/v5.0.1 exist; no changelog/commit linking #129 retrieved, GitHub API rate-limited), x86_64/cleartext unverified, server/Cookbook versions unreported, web equivalence unverified. Cap AvoCook 1/3 not the blocker.
