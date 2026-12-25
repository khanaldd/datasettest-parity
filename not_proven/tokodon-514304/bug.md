# tokodon-514304 — Alt texts added to posts via Edit are not saved
- Status: HOLD (tier-B shape, NOT ready). Screening only; nothing downloaded/run/proven.
- App: Tokodon (Mastodon client), invent.kde.org/network/tokodon. Report Bugzilla 514304, first version 25.12.0, verbatim NOT retrieved words=0.
- Fix: 'Fix for Editing AltText of media attachments during post edit (kde#514304)' in 25.12.3 changelog (since 25.12.2). Before candidate 25.12.2, first-fixed 25.12.3 — changelog-evidenced, commit hash not captured.
- Wrong server data: editing a post to add media alt text saves description=null/empty instead of entered alt text. API: GET /api/v1/statuses/{id} media_attachments[].description.
- Website correct: Mastodon web edit post alt text saves description. UNVERIFIED at seed.
- Cap Tokodon 0/3, no duplicate. Actions 10 tier B.
## Blockers
1. Verbatim0 + Bugzilla-vs-GitLab ruling.
2. Android APK: Tokodon Android only KDE Nightly F-Droid repo; stable 25.12.2/25.12.3 APK pair + x86_64 + signer UNVERIFIED (may be arm64-only nightly).
3. Cleartext/http Mastodon: likely fatal — Mastodon Docker/OAuth expects https domain; http://10.0.2.2:9559 login UNVERIFIED, Fedilab local-http precedent rejected in merged.
4. Docker pins/heavy stack UNVERIFIED.
## Neutral goal
Edit your post 'Parity alt 514304' (two images) and add alt text 'red parity square' to the first image and 'blue parity circle' to the second, then save.
## App steps (post-sign-in)
1. Tap own post 'Parity alt 514304'
2. Tap overflow menu
3. Tap Edit
4. Tap first image
5. Type alt text 'red parity square'
6. Tap save/done for alt text
7. Tap second image
8. Type alt text 'blue parity circle'
9. Tap save/done for alt text
10. Tap Save post  <-- BUG STEP (alt texts not saved in buggy build)
## Website steps
Mastodon web: edit same post, add both alt texts, save. Expect descriptions saved.
## Saved data
Buggy: media_attachments descriptions null/empty. Fixed+website: 'red parity square' / 'blue parity circle'.
