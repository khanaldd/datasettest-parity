# k9-1250 — reply does not set \Answered flag on original IMAP message (READY-B, screening only, NOT PROVEN)
- Issue: https://github.com/thunderbird/thunderbird-android/issues/1250 (2016-04-02, 87w verbatim incl template, short-flag noted; reporter verified flag absent via web/Thunderbird, regression since 5.108, steps+version+IMAP stated; cf deck-204 71w READY-B precedent, parent audit may overturn)
- Wrong server data: after reply+send, original message in INBOX lacks \Answered on IMAP server. Correct: \Answered set.
- Fix (app): commit 51b310c6e7 'Backport updating message reference flags - fixes #1250' (PR #1262) adds updateReferencedMessage() setFlag on send. Ancestry X3: in 5.109, NOT in 5.108. First fixed 5.109 (2016-05-21), buggy reported 5.108 (2016-03-23).
- APK official GitHub same prerelease channel: k9-5.108-release.apk 4,030,110B -> k9-5.109-release.apk 4,389,063B, single universal APK, no .so in either tree, x86_64/signer inspect at download. Nothing downloaded.
- Cleartext exact: targetSdk 22 both tags (pre-cleartext-policy), IMAP security=None + SMTP security=None plain sockets to 10.0.2.2; no HTTP involved.
- Mail server/website equivalence REAL: Dovecot IMAP + Mailpit SMTP sink + Roundcube webmail, same made-up account/mailbox both arms. Roundcube reply+send sets \Answered on original (standard Roundcube behaviour); seed original via IMAP APPEND identical both arms, reset flags between arms.
- Determinism: fixed seed message, default settings, no timing dependence (flag check after send completes + sync).
- Cap/dedupe: K-9 X3 packs 1250+3199 = 2/3 if merged (4872 REJECT frees slot). Distinct from 4872/3199.
- Honest actions ~6 tier B (floor 5/ceil 7):
## App steps (post-sign-in; account setup excluded)
1. Open INBOX
2. Open seeded message
3. Tap reply
4. Type reply body
5. Tap send
6. Refresh INBOX only if manual
## Website steps
Roundcube: open same seeded message, reply, type same body, send.
## Saved data
Buggy: original FLAGS without \Answered. Correct: FLAGS contains \Answered. Check IMAP FETCH FLAGS; sent copy in Mailpit/Sent as sanity.
## Neutral goal (no failure hint)
Reply to the given message in your inbox with the given text and send it.
