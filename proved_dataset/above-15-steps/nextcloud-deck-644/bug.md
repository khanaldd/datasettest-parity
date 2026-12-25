# nextcloud-deck-644 — Labels in cards are added with every save action
- Issue: https://github.com/stefan-niedermann/nextcloud-deck/issues/644
- Source: rejection/reserve mining of PC reference dataset/CANDIDATES.md (read-only): row deck-644, about 21 actions, Nextcloud 18.0.7 + Deck 1.0.5 (reported), nextcloud:18.0.7, app 1.9.3 / 1.9.7 (F-Droid), sign-in only through Files app 3.12.1 (second APK). It was 'built' there, not in the exclusion list given for wave2, and not a wave1 READY.
- Fix: first fixed release 1.9.7 per PC CANDIDATES row; fix commit/release-notes line NOT independently verified in this screening (search did not surface it) — verify before proving. Before: 1.9.3 (reported).
- Server: Nextcloud 18.0.7 + Deck server app 1.0.5 (reported).
- Report word count: ~246 including template (above 150 preference; substantive steps/versions clear).
- Action count: 21 (long, 20+; taps+typed fields after sign-in, draft UI labels to verify on device).
- Cleartext http://10.0.2.2: unknown — manifest at tag not verified; Files-app SSO sign-in is a second APK and its plain-http behaviour must be verified. MUST verify before proving.
- x86_64: unknown (likely universal Java APK); verify ABI/signer at download. No APK downloaded in screening.
- NOT reproduced. Screening only.
- Audit 2026-12-22: DOWNGRADE to HOLD. Reasons: first-fixed release 1.9.7 and fix commit/release-notes line unverified (archive shows 1.9.3 2020-07-29, 1.9.6 2020-08-10, 1.9.7 2020-08-11 — fix could be 1.9.6); cleartext/Files-SSO over http unknown; x86_64 for 1.9.3/1.9.7 unknown (archive shows ABIs only for newest); exact APK assets unknown + second Files APK required; PC reference marked it 'built' so duplicate-vs-existing-dataset check is unresolved (VM long-journeys has no deck case, but pilot-deck GUI journey exists). Report 246 words incl. template / 181 substantive; 21 steps plausible (~19-21 real actions).

## App steps
1. Tap Parity board
2. Tap To do stack add-card
3. Tap card title field
4. Type Parity Deck Card 644
5. Tap description field
6. Type First line for parity check
7. Tap Labels
8. Tap Parity label
9. Tap Urgent label
10. Tap back/done in label picker
11. Tap due date
12. Tap a future date in picker
13. Tap OK/confirm date
14. Tap Save  <-- first save, labels stored once
15. Tap Parity Deck Card 644 to reopen
16. Tap description field
17. Type second line: Updated after review
18. Tap Labels to review selection
19. Tap back/done in label picker
20. Tap Save  <-- BUG STEP (second save duplicates each label)
21. Tap back to board

## Website steps (same task, roughly same order)
1. Open Deck, Parity board, To do stack
2. Add card Parity Deck Card 644 with description First line for parity check
3. Add labels Parity and Urgent, set same due date, save
4. Reopen card, append Updated after review to description, save again

## Saved data
Buggy: card labels array contains Parity twice and Urgent twice (one extra copy per save). Correct: each label once.
Note: report says effect does not show for web-created cards saved from Android, so card must be app-created (as above).

## Neutral goal (no failure hint)
In the Parity board's To do list, create a card titled Parity Deck Card 644 with description 'First line for parity check', labels Parity and Urgent, and a due date. Then reopen it, add 'Updated after review' as a second description line, and save again.

## Resolution 2026-12-22 (screening, NOT YET RUN) — HOLD (fix linkage disproven for claimed pair)
- Claimed first-fixed 1.9.7 NOT supported: fastlane changelog 1.9.6 (1009006) lists only delete-workaround+language https://raw.githubusercontent.com/stefan-niedermann/nextcloud-deck/1.9.6/fastlane/metadata/android/en-US/changelogs/1009006.txt ; 1.9.7 (1009007) lists #492,#646,#639+language, no #644 https://raw.githubusercontent.com/stefan-niedermann/nextcloud-deck/1.9.7/fastlane/metadata/android/en-US/changelogs/1009007.txt ; 1.10.0 changelog also no #644. First fixed release/commit still unknown (>1.9.7 or unlisted); do NOT prove with 1.9.3->1.9.7 pair. Browser rate-limited before checking later changelogs.
- APKs: F-Droid archive lists 1.9.3 (2020-07-29), 1.9.6 (2020-08-10), 1.9.7 (2020-08-11); newest ABIs incl x86_64 https://apt.izzysoft.de/fdroid/index/apk/it.niedermann.nextcloud.deck?repo=archive ; gradle 1.9.3 versionCode 1009003, 1.9.6 1009006, no ABI splits, SSO lib com.github.nextcloud:Android-SingleSignOn:0.5.2 https://raw.githubusercontent.com/stefan-niedermann/nextcloud-deck/1.9.3/app/build.gradle . Signer not stated; same-source + verify at download.
- Cleartext: 1.9.3 manifest references @xml/network_security_config https://raw.githubusercontent.com/stefan-niedermann/nextcloud-deck/1.9.3/app/src/main/AndroidManifest.xml but exact config text fetch failed extraction; NOT verified true at exact tags. Files SSO: required (SSO lib above; README requires Nextcloud Android >=3.9.0); Files 3.12.1 exists in F-Droid archive https://apt.izzysoft.de/fdroid/index/apk/com.nextcloud.client?repo=archive ; its cleartext/http SSO behaviour unverified.
- Duplicate/cap: MASTER existing Deck READY 1720+1887; if 644 ever upgrades it is 3rd Deck case, cap still 3/3 total, no 4th. PC-reference 'built' duplicate vs existing dataset unresolved from VM (no PC files touched); coordinator must check existing dataset list before any upgrade — if already present, REJECT as duplicate.
- Recount: 18 honest post-sign-in (MASTER; 21 draft incl optional due-date/label-review). Server nextcloud:18.0.7 + Deck server 1.0.5 archive + mariadb:10.5 floating all unverified/unpinned. Website same task plausible (report: web-created not affected). NOT PROVEN.

## Resolution F4 (2026-12-22, screening only, nothing run/downloaded, PC reference read-only, nothing edited there)
- Duplicate check RESOLVED as marked-built-but-no-pack: PC reference `Downloads\parity-open-ended-20261219-175355\dataset\CANDIDATES.md` row `deck-644` state `built (2026-12-08)`, port 9233, Nextcloud 18.0.7+Deck 1.0.5, app 1.9.3/1.9.7, Files 3.12.1 second APK. BUT no deck-644/deck pack folder exists: PC dataset/ listing has 26 entries, no deck dir; recursive name search of whole reference (13,323 scanned) found 0 entries matching `deck` and 0 matching `644`. VM `parity-offline/repo/dataset` likewise: no deck-644 (long-journeys has no deck case; gui-journeys only Deck #986 candidate + pilot-deck solution). Merged packs: only 1720/1887/644.
- Interpretation: already selected/claimed built in reference CANDIDATES, so it is NOT a new case; but no built pack is present to duplicate. Coordinator decision needed if CANDIDATES-built alone = REJECT-duplicate; F4 keeps HOLD (cap slot) pending that + fix evidence, does not count it toward new-case progress.
- Fix refresh: 1.9.7 fastlane changelog re-fetched F4, lists only #492,#646,#639+language, no #644 — first-fixed still unknown >1.9.7/unlisted, 1.9.3->1.9.7 pair remains disproven. Manifest raw fetch F4 returned no extractable text (200, extraction fail, not repeated); cleartext exact-tag + Files SSO http behaviour remain UNVERIFIED from G-resolution evidence (SSO lib 0.5.2, Files >=3.9.0 required).
- Cap: Deck 3/3 (1720 READY, 1887 READY, 644 HOLD), no 4th.
- Verdict: HOLD (unchanged). NOT PROVEN.
## RESOLUTION-H2 (2026-12-22) — see ../RESOLUTION-H2.md
Verdict: REJECT. No linked fix/first-fixed after three waves (1.9.7 pair disproven), cleartext exact-tag unverified, PC CANDIDATES-built = not a new case (F4). Frees Deck slot (2/3). Screening only, NOT PROVEN, nothing downloaded/run.
