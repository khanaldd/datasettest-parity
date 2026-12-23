# k9-954 — editing externally-created draft loses attachment on save (READY-B, screening only, NOT PROVEN)
- Issue: https://github.com/thunderbird/thunderbird-android/issues/954 (2015-12-15, 161w verbatim, genuine user); duplicate #8817 corroborates.
- Wrong server data: IMAP Drafts message after save lacks attachment part (~168774B -> 1072B in PR measurement); fixed/website retain attachment.
- Fix: PR #11558 fetch complete message when editing draft, Fixes #954; first fixed 25.0 notes. Cause: default Fetch-up-to 128KiB, whole message >131072B, partial local copy, composer skips not-downloaded attachment.
- Pair official GitHub com.fsck.k9: 24.0 k9mail-24.0.apk 10895261B sha256:6b80ec681f0c882ca334f4d533778e6e50e814ee214db798d9e129a369a85af4 -> 25.0 k9mail-25.0.apk 11252576B sha256:b585b59b6b1f53f23cef5eab33ef80d1d5bd3581fa8e78acc064c33a23ec8df9. x86_64/signer at download.
- Cleartext: IMAP/SMTP Security=None raw sockets plain 143/1025 to 10.0.2.2 (k9-1250 precedent), no HTTP.
- Server/website: Dovecot+Mailpit+Roundcube digest pins reused k9-1250, ports 12917/12918/12919. Roundcube edit same seeded draft retains attachment.
- Seed: externally APPENDed draft whole >131072B (~120KB attachment), fresh sync default fetch limit, identical reset per arm. Visible absence caveat: record self-correction at prove (talk-5420 precedent).
- Cap K-9 tracked 3/3 (1250 READY-B, 3199 HOLD-B, 954 READY-B), ready 2/3.
- Honest actions floor6/ceiling8 tier B: open Drafts, open draft, edit subject, edit body, save menu, Save as draft (+To/Cc ceiling).
## Neutral goal
Open the seeded draft, change its subject and body to the given text, and save it as a draft.
## Saved data
Buggy: attachment absent, size collapses. Correct: attachment retained.
NOT reproduced/proven. Screening only.
