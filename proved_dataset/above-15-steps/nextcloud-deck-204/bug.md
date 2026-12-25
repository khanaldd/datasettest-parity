# deck-204 — Moving a card to another column resets its due time (PROVEN, 24 full-agent steps)

> PROVEN 2026-12-25, run https://github.com/khanaldd/datasettest-parity/actions/runs/51754853943: buggy 0.0.12 wrong 3/3 (09:30 -> 12:00 UTC server readback after move), fixed 0.0.15 right 3/3 (09:30 preserved), website right (09:30), second route wrong (12:00). See validation.md.

# deck-204 — Moving a card to another column resets its due time to 0:00 (READY-B, tier B)
> Status update (AV5): READY-B ready-to-prove per INDEX.md (237 pool, proven0, NOT PROVEN, NOT-YET-RUN); any HOLD wording below is stale pack history.

Status: **HOLD — screening only, NOT PROVEN.** Nothing downloaded, run, posted, pushed, or written to Samarg's PC.
Verdict reason: report, app fault, and APK pair dates are evidenced; cleartext, x86_64 ABI for 0.0.x, exact Docker server pinning, and website-correct evidence are not yet verified (see validation.md). Do not promote to READY until those close.

## Report
- Repo/issue: stefan-niedermann/nextcloud-deck #204, "Moving cards to another column sets the due time to 0:00"
- URL: https://github.com/stefan-niedermann/nextcloud-deck/issues/204
- Reporter: cddf (user), 2019-11-05; app version 0.0.12 (F-Droid), Android 8.
- Verbatim body captured via GitHub API 2026-12-22: 71 words. Full text in `bug-report.txt`.
- Maintainer response (2019-11-06): initially suspected server, then "i think it's kind of our fault. I am sending a wrong timestamp as it seems" — app-side fault admitted. Related #205 (timezone handling, +1h on edit) cross-referenced; #210 wrong reminder time.
- Closed 2019-12-06 with a referencing commit (timeline event). First F-Droid archive release after the close: 0.0.15 (2019-12-20). Commit→version mapping is date-inferred, not tag-verified — blocker.

## Wrong server data
Card `duedate` time component becomes 00:00 on the server after the app moves the card to another stack/column; date preserved, time lost. Readback: Deck REST API `GET /index.php/apps/deck/api/v1.0/boards/{boardId}/stacks/{stackId}/cards/{cardId}` → `duedate`. Website move (drag between stacks in Deck web UI) is expected to preserve the full datetime — evidence still needed.

## Journey (honest post-sign-in recount, tier B)
Seed: board with two stacks via API (setup, not counted). Sign-in excluded. Emulator timezone pinned to UTC to keep the check deterministic.
1. Open the seeded board
2. Tap + to create a card in stack A
3. Type card title
4. Save card (no due date yet — due-on-create was separately broken in this era, #274/#354, so it is set in edit to avoid confounding)
5. Tap the card to open it
6. Tap due-date field
7. Pick a date
8. Pick a time (e.g. 14:30)
9. Save
10. Move card to stack B (drag or move action)
11. Confirm/drop
Then API readback of `duedate`: buggy expects `T00:00`, fixed/website expect `T14:30` (UTC).
Count: 11 actions, tier B (8–11 preferred range). No padding: steps 2–9 build the state in-app; a seed-only shortcut would be ~4 actions and is not claimed.

## APK pair (official, F-Droid archive — not downloaded)
- Buggy: it.niedermann.nextcloud.deck 0.0.12 (2019-10-15), reporter's version. See `apk-before.txt`.
- Fixed: 0.0.15 (2019-12-20), first archive release after the 2019-12-06 fix close. See `apk-after.txt`.
- x86_64: archive lists no ABIs for 0.0.x (x86_64 listed from 1.19.5+); pure-Java universal is likely but unverified — blocker.
- Cleartext `http://10.0.2.2`: unverified for 0.0.12/0.0.15 — blocker. Note Deck Android sign-in goes through the Nextcloud Files app SSO (≥3.9.0), so the Files app pair/cleartext also matters.
- Cap: Deck ready 2/3 in merged (deck-1887, deck-1720); this would take the last slot if promoted. Cap-counting ambiguity flagged in INDEX.

## Server
Nextcloud 17-era + Deck server app ≥0.6.4 (client requirement). Exact pinned Docker tag + Deck app version pinning not yet verified — see docker/compose.yml (draft, loopback port 12904). Blocker.

## Resolution O2 (2026-12-22, screening only) — READY-B, NOT PROVEN
Cleartext verified both tags (base-config cleartextTrafficPermitted=true) and Files SSO era stable-3.9.2/3.10.1 same; first-fixed 0.0.15 tag-verified (11c5b2df containment both ways, DateUtil in-place mutation fix); no native code in either tree, universal APK, inspect at download; server nextcloud:17.0.10-apache + Deck server 0.6.4 (NC15-17) pinned in compose; website reorder() never writes duedate (v0.6.4 source). 71w short-flagged, 11 actions, Deck ready cap 3/3 if merged. See ../RESOLUTION-O2.md.
