# grocy-731 — Adding new item to shopping list reverts to previous shopping list
> Status update (AV5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.
- Issue: https://github.com/patzly/grocy-android/issues/731 opened 2023-06-25
- Fix: Grocy Android v3.3.0 release notes (2023-08-03) list this issue as fixed; release: https://github.com/patzly/grocy-android/releases/tag/v3.3.0
- Fix commit: unknown (no commit/PR linked in pack). Audit verified v3.3.0 release notes explicitly list this issue as fixed/improved; that is a release-notes link, not a fix commit. What changed per release notes: 'Fixed: Adding new item to shopping list reverts to previous shopping list (#731)'.
- First fixed release: v3.3.0. Before: v3.2.1 (reported for 731; for 615 inferred last pre-fix release, verify).
- Server version: reported unknown; inferred Grocy 3.3.2 (contemporary, supported by both app versions; v3.3.0 notes older supported servers still work). Verify compatibility list at prove time.
- Report word count: 147 (below 150 preference; clear steps/values despite length — flagged).
- Action count: 15 (medium, 12-19; taps+typed fields after sign-in, draft UI labels to verify on device, no padding intended).
- Cleartext http://10.0.2.2: not verified at v3.2.1/v3.3.0 tags. Adjacent evidence in existing dataset: grocy-778 pack records network security config cleartextTrafficPermitted="true" in base-config at v3.3.2 and v3.4.1. MUST verify exact tags/APKs before proving.
- x86_64: not verified for exact assets. F-Droid archive lists 3.2.1 (2023-05-22) and 3.3.0 (2023-08-07); existing grocy-778 pack records native code incl. x86_64 at 3.3.2/3.4.1 and grocy-758 uses F-Droid 3.3.0/3.3.1. Verify ABI/signer at download; prefer one official source for both APKs (F-Droid archive) so signer matches.
- NOT reproduced. Screening only.
- Audit 2026-12-22: PASS-FIXES-APPLIED (conditional) and sole new Grocy slot under max-3/app (758+778+731=3; 615 downgraded). Report 147 words just below 150 preference — flagged, accepted for clear steps/values.

## App steps
1. Tap New Entry for shopping list
2. Tap shopping-list selector
3. Tap Weekend list
4. Tap product name field
5. Type Parity Oats 731
6. Tap cloud/continue
7. Tap Create new product and use input as name  <-- BUG STEP (selection lost after this flow)
8. Tap location field
9. Select Pantry
10. Tap quantity-unit field
11. Select Piece
12. Tap cloud/continue to save product
13. Tap amount field
14. Type 2
15. Tap save

## Website steps (same task, roughly same order)
1. Open Shopping list
2. Select Weekend list
3. Add product Parity Oats 731 (create product if prompted, location Pantry, unit Piece)
4. Enter amount 2
5. Save

## Saved data
Buggy: shopping_list item shopping_list_id = default/original list id. Correct: shopping_list_id = Weekend list id.

## Neutral goal (no failure hint)
Add 2 Piece of a new product named Parity Oats 731 (location Pantry) to the Weekend shopping list.

## Resolution 2026-12-22 (screening, NOT YET RUN) — READY (prove-gates below)
- Fix linkage VERIFIED: v3.3.0 release notes, Shopping list section: "Fixed: Adding new item to shopping list reverts to previous shopping list (#731)" https://github.com/patzly/grocy-android/releases/tag/v3.3.0 ; before v3.2.1 notes contain no such fix https://github.com/patzly/grocy-android/releases/tag/v3.2.1
- Cleartext: v3.2.1 exact source app/src/main/res/xml/network_security_configuration.xml base-config cleartextTrafficPermitted="true" https://raw.githubusercontent.com/patzly/grocy-android/v3.2.1/app/src/main/res/xml/network_security_configuration.xml ; v3.3.0 AndroidManifest references same @xml/network_security_configuration https://raw.githubusercontent.com/patzly/grocy-android/v3.3.0/app/src/main/AndroidManifest.xml (exact v3.3.0 config text fetch failed extraction, not 404; bracketed by v3.2.1 true + existing-dataset v3.3.2 true). PROVE-GATE: confirm cleartext in both downloaded APKs before runs; if either false, downgrade HOLD.
- APKs: F-Droid archive lists 3.2.1 (2023-05-22) and 3.3.0 (2023-08-07), newest ABIs incl x86_64 https://apt.izzysoft.de/fdroid/index/apk/xyz.zedler.patrick.grocy?repo=archive ; gradle at both tags: versionCode 47/48, no ABI splits (universal APK) https://raw.githubusercontent.com/patzly/grocy-android/v3.2.1/app/build.gradle https://raw.githubusercontent.com/patzly/grocy-android/v3.3.0/app/build.gradle . Signer not stated online: use same F-Droid source both, verify signer match+x86_64 at download-list stage.
- Server Docker exact: app v3.3.0 mainly tested with Grocy server 4.0.0 (release notes above, older supported). Pin lscr.io/linuxserver/grocy:v4.0.0-ls205 (tag evidenced https://newreleases.io/project/github/linuxserver/docker-grocy/release/v4.0.0-ls205 ); image deprecated 2026-12 but specific version tags remain pullable per https://info.linuxserver.io/issues/2026-12-19-grocy/ . Compose draft updated from unverified plain :3.3.2. PROVE-GATE: buggy 3.2.1 must talk to server 4.0.0 shopping-list API; if incompatible, fall back to a verified 3.3.x ls-tag, do not float.
- Recount honest post-sign-in: 15 as listed (no login/setup/verification); even if location/unit default-collapse 2 taps, >=13. Words 147 verbatim (<150 preference, flagged, clear steps).
- Website same task + API field shopping_list_id as in check.json. Cap: Grocy 3/3 (758+778+731), 615 rejected. NOT PROVEN.
