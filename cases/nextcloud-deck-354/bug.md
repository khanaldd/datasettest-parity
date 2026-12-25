# nextcloud-deck-354 — Create new Card: DueDate not saved
- Verdict: **HOLD-B** (screening only, NOT PROVEN, nothing downloaded/run/posted/pushed/PC-written)
- Issue: https://github.com/stefan-niedermann/nextcloud-deck/issues/354 opened 2020-03-29, ~111 words.
- Fix: Fix commit/first fixed release UNKNOWN. No linked fix identified in screening.
- Before: Nextcloud Deck Android 0.5.2, versionCode 5002, app ID it.niedermann.nextcloud.deck.play (Play flavour reported). F-Droid archive pair/x86_64 UNVERIFIED. Files app versionCode 30100190 reported (SSO chain).
- After: First fixed Deck Android version UNKNOWN.
- Server: Nextcloud + Deck server versions not reported. Docker pins UNRESOLVED.
- Cleartext: Exact-tag cleartext + Files SSO cleartext chain UNVERIFIED for 0.5.2 era. Do not borrow later Deck evidence.
- Cap: Deck 2/3 in merged; this would be 3/3.
- Tier/actions: Tier B, 10 honest post-sign-in actions (draft recount; login/setup/seed/readback excluded). Tier B = 6-11, Tier A = 12+. No https/PR waiver applied.
- Port (draft, loopback only): 127.0.0.1:9549

## Blockers before READY
- fix/first-fixed unknown
- old APK pair/x86_64 unverified
- cleartext/SSO chain unverified
- server/Docker pins unresolved
- Full verbatim report body capture (see bug-report.txt note).

## App steps
1. Open seeded board
2. Tap add card in seeded list
3. Type seeded card title
4. Tap due date
5. Pick seeded date
6. Confirm date
7. Pick seeded time
8. Confirm time
9. Save card  <-- BUG STEP
10. Wait for sync indicator to clear

## Website steps (same task)
1. Create same card in Nextcloud Deck web UI
2. Set same due date/time
3. Save; read back card via Deck API

## Saved data
Buggy: card saved with due date absent/null after sync. Correct: seeded due date/time saved.

## Neutral goal (no failure hint)
Create a card with the given title and due date/time in the seeded list.
