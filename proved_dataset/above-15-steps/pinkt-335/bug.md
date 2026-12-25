# pinkt-335 — Linkding "Remove from Read Later" does not clear unread
> Status update (AV5): READY-A ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.
- Issue: https://github.com/fibelatti/pinboard-kotlin/issues/335 opened 2024-10-04, app 3.1.1, linkding server 1.36.0
- Fix: Pinkt v3.2 (version 3.2.0, 2024-10-07) release notes: "Linkding — Fixed \"mark as read\" not working (#335)"; https://github.com/fibelatti/pinboard-kotlin/releases/tag/v3.2
- Maintainer diagnosis on issue: adding to read later works, removing does not; network logs show the `unread` field is not being sent (app serialization bug, linkding REST API working as expected); fixed in 3.2.0.
- Before: 3.1.1 (reported). After: 3.2.0 / tag v3.2 (first fixed release).
- Server: linkding 1.36.0 exactly (bug triggered against 1.36.0; reporter: 1.35.0-plus had no problem, so do NOT prove on 1.35).
- Report words: body 79 (below 150 preference, flagged) + reporter clarification 221 = 300 verbatim reporter words.
- Action count: 15 (medium; taps+typed fields after sign-in, UI labels to verify on device).
- Cleartext http://10.0.2.2: VERIFIED from source at both tags — AndroidManifest `android:usesCleartextTraffic="true"` + network_security_config base-config `cleartextTrafficPermitted="true"` ("Linkding instance might be local, so cleartext is needed").
- x86_64: single universal official APK asset per release, no ABI splits/native config in app/build.gradle.kts at v3.2; verify native libs/ABI at download (no download in screening).
- Cap: no existing Pinkt/linkding case in dataset INDEX/long-journeys; 1 of max 3.
- NOT reproduced. Screening only.

## App steps
1. Tap add bookmark
2. Tap URL field
3. Type https://example.com/parity-pinkt-335
4. Tap title field
5. Type Parity Pinkt 335
6. Tap description field
7. Type Read later removal check
8. Tap tags field
9. Type parity
10. Tap add tag / confirm tag
11. Type readlater
12. Toggle Read later / unread on
13. Tap save bookmark
14. Long-press Parity Pinkt 335 in list
15. Tap "Remove from Read Later"  <-- BUG STEP (unread stays true on server)

## Website steps (same task, roughly same order)
1. Add bookmark with same URL, title, description, tags parity + readlater, mark unread/read-later, save
2. Open bookmark actions / edit, remove read-later (unread off), save

## Saved data
Buggy: bookmark `unread = true` remains after removal. Correct: `unread = false`, other fields unchanged.
Check via linkding API: GET /api/bookmarks/ (Authorization: Token <token from seed account settings>), filter by URL/title.

## Neutral goal (no failure hint)
Save bookmark https://example.com/parity-pinkt-335 titled "Parity Pinkt 335" (description "Read later removal check", tags parity and readlater) marked as read later, then remove it from read later.

## Risks at prove time
- Bookmark URL metadata fetch: linkding/Pinkt may try to fetch example.com; seed sets LD_DISABLE_URL_VALIDATION=True, and title/description are typed manually. If autofill overwrites typed fields, disable autofill in app settings before the run and record it; do not change the goal.
- If "Remove from Read Later" label differs in 3.1.1, use the equivalent long-press action the reporter named; record actual label.
