# moememos-399 — READY-B, NOT YET RUN
- Issue: https://github.com/mudkipme/MoeMemosAndroid/issues/399 opened 2026-10-06T09:57:54Z, 356 words verbatim, four-test isolation table, web UI clean.
- App: Moe Memos (`me.mudkip.moememos`) version placeholder in report; fix PR #400 "fix: duplicate resource upload when saving memos" merged 2026-10-07, first release containing it 2.0.6 (2026-10-07, adds Memos 0.31.0 support); buggy candidate 2.0.5. Cap: moememos-362 hold already counts, this is 2/3.
- Server reported: Memos 0.31.0 behind Mortis 0.31.0 proxy; reporter could not test without Mortis.
- Journey: 14 honest actions including image pick from seeded gallery file.
## Bug
Posting a memo with an attached image while online uploads the image twice: one attached copy plus one orphan in "Unlinked uploads". Website post stores one copy.
## App steps (bug step marked)
1. Sign in to seeded Memos server http://10.0.2.2:9431. 2. Sync, confirm empty timeline. 3. Tap compose. 4. Type "Parity journal entry #parity". 5. Set visibility Private. 6. Tap attach/image. 7. Pick seeded parity-image.png from gallery. 8. Confirm thumbnail attached. 9. Add second line "with one image". 10. **BUG STEP: tap Post/Save while online.** 11. Wait for sync indicator to clear. 12. Open the memo. 13. Confirm one image shown. 14. Back to timeline.
## Website steps
Memos web: same text/visibility/image attached, post; one stored file, no unlinked upload.
## Saved data
- Right: attachment records for memo=1 and unlinked uploads=0 (files stored +1). Wrong: files stored +2, unlinked uploads=1 with same filename/size.
## Neutral goal
"Post a private memo saying 'Parity journal entry #parity' with the parity-image.png picture attached, then open it and confirm the picture is on the memo."
## Status / blockers
NOT YET RUN. HOLD: (1) Mortis intermediary - prove duplicate reproduces direct against Memos 0.31.0 with 2.0.6-fixed vs a buggy build that accepts 0.31.0, or pin Mortis exact image/tag in compose (not yet identified); 2.0.5 only supports Memos 0.30.0, so pair/server combo is unresolved; (2) image-picker determinism (seed gallery file, fixed tap script); (3) app version in report is a placeholder. Cleartext verified: network_security_config base-config cleartextTrafficPermitted=true at 2.0.5 (source read).

## Resolution G6 (2026-12-22, screening only)
- Verdict: **HOLD**. Words 356, honest actions 7 (pack 14 included sign-in/verification), port 9431.
- Cleartext at 2.0.6 re-verified raw (base-config cleartextTrafficPermitted=true), matching 2.0.5. Docker neosmemo/memos:0.31.0 exact tag verified Docker Hub 2026-12-22. Pair/server still unresolved: reporter behind Mortis 0.31.0 proxy, buggy 2.0.5 supports Memos 0.30.0 only, app version in report placeholder; Mortis image/tag not pinned. Cap MoeMemos 2/3 with 362. Below-12 blocks READY regardless.

## Resolution O2 (2026-12-22, screening only) — READY-B, NOT PROVEN
Pair-server combo resolved direct: neosmemo/memos:0.30.0 digest-pinned serves buggy 2.0.5 (supports 0.27-0.30) and fixed 2.0.6 (supports 0.27-0.31) on same API, no Mortis; PR #400 fix is generic SyncingRepository/MemoDao, no API-version branching at 2.0.5. Reported Mortis0.31+Memos0.31 is fallback only (Mortis GHCR image unverified O2, check timed out not retried). Cleartext both tags verified; x86_64 inspect at download; 356w, 7 actions tier B. Compose updated to 0.30.0. See ../RESOLUTION-O2.md.
