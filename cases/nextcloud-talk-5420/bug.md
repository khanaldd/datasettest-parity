# nextcloud-talk-5420 — removing space after mention drops the mention, plain name sent
- Status: TIER B READY-TO-PROVE (10 actions). Screening only, NOT reproduced, NOT proven. Confirmed READY-B at M merge audit 2026-12-22 (short-clear precedent).
- Issue: https://github.com/nextcloud/talk-android/issues/5420 opened 2025-09-30, app 22.0.0; ~55 substantive words, short flagged, steps unambiguous.
- Fix: PR #5446 merged 2025-10-13, commit 364d67d6fb8b 'fix mentions': mention chip span SPAN_INCLUSIVE_INCLUSIVE -> SPAN_EXCLUSIVE_EXCLUSIVE in MentionAutocompleteCallback, so deleting the trailing space no longer eats the mention. First fixed 25.1.0 (first tag containing merge; verify no 25.0.x backport at prove).
- Pair: buggy 25.0.1 (F-Droid archive listing, last pre-fix archive version; bug reported 22.0.0, present pre-fix) -> fixed 25.1.0 (F-Droid main / official releases; record exact asset at approved download). Universal APK, x86_64 libs verify at download (archive listings show x86_64 for Talk).
- Cleartext: network_security_config base-config cleartextTrafficPermitted=true at v25.0.1 and 25.1.0 tags (raw read 2026-12-22) => http://10.0.2.2:12900.
- Server: Nextcloud 32.0.0-apache Docker (tag verified Docker Hub 2026-12-22; contemporary, reporter server unstated) + Talk/spreed app installed at seed, record exact spreed version; gate app 25.0.1/25.1.0 vs spreed compat.
- Cap: Talk 3/3 incl. merged (nextcloud-talk-4248 READY + nextcloud-talk-2280 READY + this). Different cause (mention span).
- Visible-fault caveat: mention box visibly drops before send; hand/fixed-script proof deterministic, record agent self-correction at prove.

## App steps (post-sign-in; users alice + bob seeded)
1. Tap new conversation
2. Choose group conversation
3. Type name 'Mention Parity5420'
4. Add participant bob (search + select)
5. Tap create/open conversation
6. Type @ and tap bob in mention suggestions
7. Press backspace once to remove space after mention box <-- BUG STEP: buggy app drops mention
8. Type a space
9. Type 'please check the timetable'
10. Tap send

Action count: 10 honest post-sign-in. Tier B.

## Website steps
Create same conversation with bob in Talk web, mention @bob, delete space after mention, re-add space, type same text, send. Mention kept as mention.

## Saved data (Talk chat API GET messages for room; verify endpoint at seed)
- Buggy: message text contains plain 'bob' name, no mention parameter for bob
- Fixed + website: message contains mention markup/parameter resolving to bob

## Neutral goal
"Create a group conversation 'Mention Parity5420' with bob and send him a message mentioning him: '@bob please check the timetable', fixing the spacing after his name before sending."
