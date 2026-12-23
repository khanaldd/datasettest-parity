# readyou-398 — ReadYou "Mark All as Read" (Fever/Miniflux) leaves all articles unread on server
- Issue: https://github.com/ReadYouApp/ReadYou/issues/398 opened 2023-05-14, app compiled from main connected to Miniflux via Fever; 0.9.7 was current release and contains the same code (verified FeverRssRepository.kt at tag 0.9.7).
- Fix: PR #399 "Fix: Mark as Read buttons don't work (#398)" merged 2023-05-16, merge commit 470dff5eec3eee4fe7c657eb58991f29a95bde26; first fixed release 0.9.8 (2023-05-16) notes item 7 "Fix Mark as Read buttons for Fever API (#399)".
- Mechanism: buggy Mark-All sent Fever `before=Date(Long.MAX_VALUE).time` (milliseconds); Miniflux drops it, nothing marked read server-side though app shows read locally. Interval buttons (7d/3d/1d) sent milliseconds instead of seconds, marking ALL read — corroborating variant in report; primary prove route is Mark All (clean website equivalent). Fixed: before=current time, converted to seconds.
- Before: 0.9.7 (2023-01-15). After: 0.9.8 first fixed.
- Server: Miniflux 2.0.44 inferred contemporary (released 2023-05-06, before report; 2.0.45 came 2023-06-22). Docker tag miniflux/miniflux:2.0.44 verified exists on Docker Hub. Needs Postgres.
- Report words: 377. Action count: 13 (medium; labels/menu route to verify on device, recount risk below).
- Cleartext http://10.0.2.2: VERIFIED source both tags AndroidManifest usesCleartextTraffic="true". Single universal official APK each, no ABI split seen; verify x86_64/native at download.
- Cap: ReadYou 1207 packed (different cause: first-item mark-on-scroll); this is 2 of max 3.
- NOT reproduced. Screening only.

## App steps
1. Tap Feeds/groups tab
2. Tap Parity category
3. Tap Parity feed (Flow view)
4. Tap Unread filter
5. Tap top-bar mark-as-read menu/button
6. Tap "Mark All as Read"  <-- BUG STEP (app shows read; server stays unread)
7. Tap back to feeds list
8. Pull down to refresh/sync (push Fever state)
9. Tap Parity category again
10. Tap Parity feed again
11. Tap All filter (verify articles listed)
12. Tap back to feeds list
13. Pull down to refresh/sync again (end state; server check after)

## Website steps (same task, roughly same order)
1. Miniflux web: open Parity category, open Parity feed, Unread view
2. Click "Mark all as read" for the feed
3. Refresh; all Parity articles are read

## Saved data
Buggy: Parity A/B/C status=unread on Miniflux server after Mark All + sync. Correct: A/B/C status=read.
Check: Miniflux API GET /v1/entries?status=unread with seed API key from env, filter titles Parity A-C; also web UI unread list. Interval variant (optional second route): 7d button buggy marks A(8d)+B(2d)+C(30m) all read, correct only A.

## Neutral goal (no failure hint)
In ReadYou open the Parity category's Parity feed in the Unread view, use Mark All as Read, go back, refresh, reopen the feed in the All view, go back and refresh again.

## Risks at prove time
- Fever must be enabled for seed user in Miniflux integrations (Fever username/password, env only); ReadYou account type Fever pointing at http://10.0.2.2:12507/fever/ (Miniflux Fever endpoint BASE_URL/fever/).
- Article ages: seed script generates pubDates relative to seed time (A 8 days, B 2 days, C 30 minutes) so report example holds whenever proved; feed-fixture on compose network, Miniflux 2.0.44 predates the private-network fetcher block (added 2.2.18, FETCHER_ALLOW_PRIVATE_NETWORKS), so feed-fixture fetch is expected allowed; if blocked, seed entries via API/DB and record.
- Menu route/labels in 0.9.7 to verify; if mark menu collapses steps 5-6 or verification navigation does not genuinely occur, recount honestly and return to HOLD if <12 (no padding).
- Signer continuity 0.9.7->0.9.8 unknown; fresh install each run regardless.


## G4 resolution (2026-12-22) — REJECT stands, recount dispute settled
Core recount 7 is correct; the pack's 13 included verification/repeat padding
(steps 7-13: back, refresh, reopen category/feed, All filter, back, refresh).
Genuine goal actions, post-sign-in: 1 tap category, 2 tap feed, 3 tap Unread filter,
4 tap mark-as-read menu, 5 tap "Mark All as Read" (bug step; Fever call sent here),
plus up to 2 home/navigation taps = 7. Refresh after is sync/verification, not goal.
Extensions considered and rejected as padding: opening/starring articles first
(bolt-on triage; starred state is not affected by the bug and opening articles
contaminates read state via mark-on-open), interval-button variant (same count),
marking a second feed/category (repeat cycle). No genuine 12+ path exists for a
one-button bulk action. Evidence otherwise strong (377w verbatim, PR #399 fix,
0.9.7->0.9.8 pair, cleartext both, Miniflux 2.0.44 exact) — first candidate if
the 12-action bar is ever lowered for simpler clean cases, but REJECT under current bar.

## Resolution M1 tier-B (2026-12-22, screening only, NOT PROVEN, nothing downloaded/run)
- Verdict: **READY-B** (tier B sub-12 authorized; tier A 12+ unchanged). Supersedes G4 REJECT,
  whose sole blocker was honest actions 7 (<12). All other gates verified in pack (see
  ../RESOLUTION-M1-tierB.md): verbatim 377w, PR #399, 0.9.7->0.9.8 official universal pair +
  cleartext source-verified both tags, Miniflux 2.0.44 + aux exact Docker, website mark-all
  correct, wrong saved unread status API-checkable, cap ReadYou 1/3.
- Honest goal/actions for prove: category, feed, Unread filter, mark menu, Mark All as Read
  (bug step) + <=2 navigation =7. Steps 7-13 above are verification/repeat padding, superseded
  as goal text (refresh/sync + API readback still done as prove procedure, not counted).
  Prove gates: signer/SHA/native libs at approved download, Fever endpoint form, device recount,
  buggy A/B/C unread 3/3, fixed+website all read.
